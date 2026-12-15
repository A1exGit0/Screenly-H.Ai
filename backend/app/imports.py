import json
from app.portal import portal
import sqlite3
import subprocess
from contextlib import closing
from threading import BoundedSemaphore
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from starlette.concurrency import run_in_threadpool

from app.modules.recruiting.extraction import DEFAULTS, normalized, propose, from_requirements

Term = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=70)]
PDF_ROUTE = "/api/v1/extract/pdf"


class Rules(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    enabled: bool
    normal: list[Term] = Field(max_length=30)
    focus: list[Term] = Field(max_length=30)

    @model_validator(mode="after")
    def validate_terms(self):
        terms = self.normal + self.focus
        if not 1 <= len(terms) <= 30 or len({normalized(t).casefold() for t in terms}) != len(terms):
            raise ValueError("1–30 eindeutige Begriffe erforderlich")
        if any(not t.isprintable() or not any(c.isalnum() for c in t) for t in terms):
            raise ValueError("Ungültiger Fachbegriff")
        return self


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=40000)


def routes(path, helper, member, owner, session):
    router = APIRouter()
    slot = BoundedSemaphore(1)
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS extraction_settings (id INTEGER PRIMARY KEY CHECK(id=1), rules TEXT NOT NULL)")

    @router.get("/api/v1/extraction-rules", dependencies=[Depends(member)])
    def settings():
        with closing(sqlite3.connect(path)) as db:
            row = db.execute("SELECT rules FROM extraction_settings WHERE id=1").fetchone()
        return dict(json.loads(row[0]) if row else DEFAULTS, pdf=helper.is_file())

    @router.put("/api/v1/extraction-rules", dependencies=[Depends(owner)])
    def save(body: Rules):
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("INSERT OR REPLACE INTO extraction_settings VALUES(1,?)", (body.model_dump_json(),))
        return settings()

    def active():
        rules = settings()
        if not rules["enabled"]:
            raise HTTPException(403, "Extraktion ist deaktiviert.")
        return rules

    @router.post("/api/v1/extract/text", dependencies=[Depends(member)])
    def extract(body: Source, sections: bool = False):
        rules = active()
        pages = [{"text":body.text, "ocr":False}]
        return from_requirements(pages) if sections else propose(pages, rules)

    def read_pdf(raw, mode):
        if not helper.is_file():
            raise HTTPException(503, "PDF-Modul nicht installiert. Bitte Text einfügen.")
        if not slot.acquire(blocking=False):
            raise HTTPException(429, "Ein Import läuft bereits.")
        try:
            if len(raw)>5000000 or not raw.startswith(b"%PDF-") or b"%%EOF" not in raw[-2048:]:
                raise HTTPException(422, "Ungültige PDF-Datei.")
            result = subprocess.run([str(helper), mode],
                input=raw, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                timeout=45, check=True, env={"PATH":"/usr/bin:/bin"})
            pages = json.loads(result.stdout)
            if not isinstance(pages, list) or not 1 <= len(pages) <= 12 or any(
                not isinstance(p, dict) or not isinstance(p.get("text"), str) or not p["text"].strip()
                or type(p.get("ocr")) is not bool for p in pages
            ) or sum(len(p["text"]) for p in pages) > 40000:
                raise ValueError()
            return pages
        except (OSError, ValueError, subprocess.SubprocessError):
            raise HTTPException(422, "Import unvollständig. PDF und OCR prüfen (max. 12 Seiten, unverschlüsselt, 40.000 Zeichen).")
        finally:
            slot.release()

    @router.post(PDF_ROUTE, dependencies=[Depends(member)])
    async def pdf(request: Request, force_ocr: bool = False, sections: bool = False):
        rules = active()
        if request.headers.get("content-type") != "application/pdf":
            raise HTTPException(415, "Bitte eine PDF auswählen.")
        pages = await run_in_threadpool(read_pdf, await request.body(), "ocr" if force_ocr else "auto")
        for page in pages:
            page.pop("comparison", None)
            page.pop("visual", None)
        if sections:
            return await run_in_threadpool(from_requirements, pages)
        return await run_in_threadpool(propose, pages, rules)

    router.include_router(portal(path.with_name("portal.sqlite3"), session, owner, read_pdf, helper))
    return router
