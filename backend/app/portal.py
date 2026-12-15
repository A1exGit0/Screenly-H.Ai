"""Local test portal. Only vacancy revisions persist across server restarts."""
import base64
import json
import re
import sqlite3
from contextlib import closing
from threading import RLock
from time import monotonic
from typing import Annotated, Literal
from pathlib import Path
from fastapi.responses import FileResponse
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.modules.recruiting.extraction import INSTRUCTION, NEGATIVE, normalized

Short = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40000)]
SUBMIT = "/api/v1/portal/apply"


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Criterion(Input):
    term: Short
    aliases: list[Short] = Field(max_length=5)
    required: bool
    active: bool


class Vacancy(Input):
    title: Short
    city: Short
    description: Text
    criteria: list[Criterion] = Field(min_length=1, max_length=30)
    version: int = Field(ge=0)
    id: str = Field(pattern=r"^[a-f0-9]{32}$")

    @model_validator(mode="after")
    def check_terms(self):
        seen = set()
        for rule in self.criteria:
            for word in [rule.term, *rule.aliases]:
                key = normalized(word).casefold()
                if not word.isprintable() or not any(c.isalnum() for c in key) or key in seen:
                    raise ValueError("Invalid or duplicate term")
                seen.add(key)
        if not any(r.active for r in self.criteria):
            raise ValueError("No active criteria")
        return self


class Application(Input):
    id: str
    version: int
    documents: list[str] = Field(min_length=1, max_length=3)


class Trial(Application):
    name: Short


class OcrSettings(Input):
    mode: Literal["auto", "off", "ocr"]


class Correction(Input):
    index: int = Field(ge=0)
    text: Text
    revision: int


def initial_jobs():
    for title, city, description, terms in [
        ("Backend Developer (m/w/d)", "München · Vollzeit",
         "Du entwickelst mit unserem Produktteam REST APIs für die Auftragsverwaltung. "
         "Du optimierst Datenbankabfragen und begleitest Releases vom Test bis zum Betrieb.\n\n"
         "Dein Profil\nDu bringst Erfahrung mit Python und SQL mit. Docker und FastAPI sind willkommen. "
         "Beschreibe uns ein Projekt, an dem du mitgearbeitet hast.",
         [("Python", []), ("SQL", ["PostgreSQL"]), ("Docker", []), ("FastAPI", [])]),
        ("B2B Sales Manager (m/w/d)", "Hamburg · Vollzeit",
         "Du begleitest Firmenkunden vom ersten Gespräch bis zum Vertragsabschluss. "
         "Du erstellst Angebote und stimmst die Übergabe mit dem Projektteam ab.\n\n"
         "Dein Profil\nDu kennst den B2B-Vertrieb und dokumentierst Kontakte im CRM. "
         "Erfahrung in der Neukundenakquise und mit Excel ist willkommen.",
         [("B2B", ["Geschäftskunden"]), ("CRM", ["Salesforce"]), ("Neukundenakquise", ["Kaltakquise"]), ("Excel", [])]),
        ("IT-Werkstudent (m/w/d)", "München · 15–20 Stunden pro Woche",
          "Du möchtest das Wissen aus deinen Vorlesungen endlich praktisch einsetzen? Bei uns arbeitest du an internen IT-Projekten und übernimmst Schritt für Schritt Verantwortung für eigene Lösungen.\n\n"
          "Deine Aufgaben\nDu sprichst mit Fachabteilungen, testest Anwendungen und dokumentierst Abläufe. Gemeinsam mit deinem Team automatisierst du wiederkehrende Aufgaben. Später betreust du ein eigenes Teilprojekt.\n\n"
          "Dein Profil\nDu studierst Wirtschaftsinformatik, Informatik oder ein vergleichbares Fach. Du packst gerne mit an und möchtest dazulernen. Erste Erfahrungen mit Python oder SQL sind willkommen. Erzähl uns von einem Projekt aus dem Studium oder deiner Freizeit.",
          [("Studium", ["studieren", "studiere", "Student", "Studentin"]), ("Wirtschaftsinformatik", ["Informatik"]), ("Python", []), ("SQL", [])])
    ]:
        yield Vacancy(id=uuid4().hex, version=1, title=title, city=city, description=description,
                      criteria=[Criterion(term=t, aliases=a, active=True, required=i < 2)
                                for i, (t, a) in enumerate(terms)])


def compare_text(page):
    # Secondary OCR is diagnostic only and never contributes terms to screening.
    if "comparison" not in page:
        return
    other = page.pop("comparison")
    def words(text):
        return set(re.findall(r"\w{3,}", normalized(text).casefold()))
    native, visual = words(page["text"]), words(other)
    if not visual or not native:
        page["consistency"] = "unavailable"
    else:
        page["consistency"] = "different" if len(native & visual) / len(native | visual) < 0.7 else "similar"


def screen(job, pages):
    results = []
    lines = []
    warnings = []
    for index, page in enumerate(pages):
        for number, line in enumerate(page["text"].splitlines(), 1):
            text = normalized(line)
            if INSTRUCTION.search(text):
                if len(warnings) < 10:
                    warnings.append(f'Dokument {page["doc"]}, Seite {page["page"]}, Zeile {number} – mögliche Fremdanweisung übersprungen')
            elif text.strip():
                lines.append((index, number, text))
    for rule in job["criteria"]:
        if not rule["active"]:
            continue
        pattern = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(normalized(t)) for t in
                             [rule["term"], *rule["aliases"]]) + r")(?!\w)", re.I)
        evidence = {}
        for index, number, text in lines:
            hit = pattern.search(text)
            if hit:
                kind = "Verneinung prüfen" if NEGATIVE.search(text) else "Fundstelle"
                if kind not in evidence:
                    evidence[kind] = dict(index=index, line=number, kind=kind,
                                          quote=text[max(0, hit.start()-90):hit.end()+90])
                if len(evidence) == 2:
                    break
        results.append(dict(**rule, evidence=list(evidence.values())))
    return dict(job=job, results=results, warnings=warnings)


def portal(path, session, owner, read_pdf, helper):
    router = APIRouter(prefix="/api/v1/portal", dependencies=[Depends(session)])
    private = [Depends(owner)]
    lock = RLock()
    inbox = {}
    if not path.exists():
        path.touch(mode=0o600, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS portal_jobs (id TEXT, version INTEGER, data TEXT, PRIMARY KEY(id, version))")
        db.execute("CREATE TABLE IF NOT EXISTS portal_config (name TEXT PRIMARY KEY, value TEXT NOT NULL)")
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM portal_config WHERE name='student_seed'").fetchone():
            seeds = list(initial_jobs())
            if db.execute("SELECT 1 FROM portal_jobs").fetchone():
                seeds = seeds[-1:]
                if db.execute("SELECT 1 FROM portal_jobs WHERE json_extract(data,'$.title')=?", (seeds[0].title,)).fetchone():
                    seeds = []
            db.executemany("INSERT INTO portal_jobs VALUES (?,?,?)",
                           [(j.id, j.version, j.model_dump_json()) for j in seeds])
            db.execute("INSERT INTO portal_config VALUES ('student_seed','1')")

    def mode():
        with closing(sqlite3.connect(path)) as db:
            row = db.execute("SELECT value FROM portal_config WHERE name='ocr'").fetchone()
            return row[0] if row else "auto"

    @router.put("/ocr", dependencies=private)
    def configure(body: OcrSettings):
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("INSERT OR REPLACE INTO portal_config VALUES ('ocr',?)", (body.mode,))
        return body

    def testing(role=Depends(session)):
        if role not in ("owner", "tester"):
            raise HTTPException(403, "Nur in der Testumgebung verfügbar.")

    @router.get("/samples/{sample}", dependencies=[Depends(testing)])
    def sample_pdf(sample: Literal["technik", "vertrieb", "kontrast"]):
        return FileResponse(Path(__file__).resolve().parents[1] / "samples" / (sample+".pdf"),
                            filename=sample+".pdf", media_type="application/pdf")

    def jobs():
        with closing(sqlite3.connect(path)) as db:
            return [json.loads(row[0]) for row in db.execute(
                "SELECT data FROM portal_jobs j WHERE version=(SELECT MAX(version) FROM portal_jobs WHERE id=j.id) ORDER BY rowid")]

    def current(key):
        for job in jobs():
            if job["id"] == key:
                return job
        raise HTTPException(404, "Stelle nicht gefunden.")

    def purge():
        for key in list(inbox):
            if inbox[key]["expires"] <= monotonic():
                del inbox[key]

    @router.get("")
    def overview(role=Depends(session)):
        data = jobs()
        if role != "owner":
            for job in data:
                del job["criteria"]
        return dict(jobs=data, pdf=helper.is_file(), mode=mode() if role=="owner" else None)

    @router.put("", dependencies=private)
    def save(job: Vacancy):
        with lock, closing(sqlite3.connect(path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            version = db.execute("SELECT MAX(version) FROM portal_jobs WHERE id=?", (job.id,)).fetchone()[0]
            if (version or 0) != job.version:
                raise HTTPException(409, "Stelle wurde geändert. Bitte neu laden.")
            job.version += 1
            db.execute("INSERT INTO portal_jobs VALUES (?,?,?)", (job.id, job.version, job.model_dump_json()))
            return job

    def process(body: Application):
        setting = mode()
        job = current(body.id)
        if job["version"] != body.version:
            raise HTTPException(409, "Stelle wurde aktualisiert. Bitte neu laden.")
        pages = []
        size = 0
        for doc, encoded in enumerate(body.documents, 1):
            try:
                raw = base64.b64decode(encoded, validate=True)
            except ValueError:
                raise HTTPException(422, "Datei nicht lesbar.")
            size += len(raw)
            if size > 5_000_000:
                raise HTTPException(413, "Maximal 5 MB insgesamt.")
            for number, page in enumerate(read_pdf(raw, setting), 1):
                compare_text(page)
                pages.append(dict(**page, doc=doc, page=number, original=page["text"]))
        return dict(pages=pages, revision=1, **screen(job, pages))

    @router.post("/trial", dependencies=[Depends(testing)])
    def trial(body: Trial):
        return dict(name=body.name, **process(body))

    @router.post("/apply", status_code=201)
    def apply(body: Application, role=Depends(session)):
        if role != "test":
            raise HTTPException(403, "Bewerbungen sind nur im Gastzugang möglich.")
        analysis = process(body)
        with lock:
            purge()
            if len(inbox) >= 30:
                raise HTTPException(409, "Postfach voll. Bitte HR informieren.")
            inbox[uuid4().hex] = dict(expires=monotonic()+86400, **analysis)
        return {"received": True}

    @router.get("/inbox", dependencies=private)
    def list_entries():
        with lock:
            purge()
            return [dict(id=k, title=v["job"]["title"]) for k,v in reversed(inbox.items())]

    def entry(key):
        purge()
        if key not in inbox:
            raise HTTPException(404, "Bewerbung nicht mehr verfügbar.")
        return inbox[key]

    @router.get("/inbox/{key}", dependencies=private)
    def detail(key: str):
        with lock:
            return dict(entry(key), id=key)

    @router.post("/inbox/{key}", dependencies=private)
    def rescreen(key: str, correction: Correction | None = None):
        with lock:
            item = entry(key)
            pages = item["pages"].copy()
            if correction:
                if correction.index >= len(pages) or correction.revision != item["revision"]:
                    raise HTTPException(409, "Bitte Bewerbung neu öffnen.")
                pages[correction.index] = dict(pages[correction.index], text=correction.text)
                if sum(len(p["text"]) for p in pages) > 120000:
                    raise HTTPException(422, "Zu viel Text.")
            item.update(screen(current(item["job"]["id"]), pages), pages=pages, revision=item["revision"]+1)
            return dict(item, id=key)

    @router.post("/clear-inbox", dependencies=private)
    def reset():
        with lock:
            inbox.clear()
        return {"ok": True}

    @router.delete("/inbox/{key}", dependencies=private)
    def remove(key: str):
        with lock:
            inbox.pop(key, None)
        return {"ok": True}

    return router
