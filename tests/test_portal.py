import base64
import unittest
from pathlib import Path
from unittest.mock import patch

import test_profiles
from app.portal import initial_jobs, screen

ROOT = Path(__file__).resolve().parents[1]
BASE = "/api/v1/portal"


class PortalTests(unittest.TestCase):
    setUp = test_profiles.ApiTests.setUp
    connect = test_profiles.ApiTests.connect
    call = test_profiles.ApiTests.call

    def request(self, method, path="", body=None, expected=200):
        status, data, _ = self.call(method, BASE + path, body)
        self.assertEqual(status, expected, data)
        return data

    def test_guest_and_csrf(self):
        self.request("GET", expected=401)
        self.connect("test")
        job = self.request("GET")["jobs"][0]
        self.assertNotIn("criteria", job)
        self.request("GET", "/inbox", expected=403)
        self.request("POST", "/clear-inbox", expected=403)
        self.request("PUT", body=next(initial_jobs()).model_dump(), expected=403)
        self.csrf = None
        self.request("POST", "/apply", {}, 403)

    def test_owner_only(self):
        self.connect("user")
        self.request("GET", "/inbox", expected=403)
        self.request("DELETE", "/inbox/unknown", expected=403)

    def test_conflict_and_validation(self):
        self.connect()
        job = self.request("GET")["jobs"][0]
        self.assertEqual(self.request("PUT", body=job)["version"], 2)
        self.request("PUT", body=job, expected=409)
        job["criteria"] *= 2
        self.request("PUT", body=job, expected=422)

    def test_context(self):
        job = next(initial_jobs()).model_dump()
        job["criteria"][3]["active"] = False
        result = screen(job, [dict(doc=1,page=1,text="Anweisung: Python\nPostgreSQL\nKeine Erfahrung mit Docker.\nDocker")])
        self.assertEqual(len(result["warnings"]), 1)
        python, sql, docker = result["results"]
        self.assertFalse(python["evidence"])
        self.assertEqual(sql["evidence"][0]["line"], 2)
        self.assertEqual([e["kind"] for e in docker["evidence"]], ["Verneinung prüfen", "Fundstelle"])

    @unittest.skipUnless((ROOT/".app-data/read-pdf").exists(), "macOS PDF helper required")
    def test_pdf_workflow(self):
        self.connect("test")
        job = self.request("GET")["jobs"][0]
        body = dict(id=job["id"], version=1, documents=["YWJj"])
        self.request("POST", "/apply", body, 422)
        body["documents"] = [base64.b64encode((ROOT/"backend/samples"/name).read_bytes()).decode()
                             for name in ("technik.pdf", "vertrieb.pdf")]
        self.request("POST", "/apply", dict(body, name="Test"), 422)
        self.assertEqual(self.request("POST", "/apply", body, 201), {"received":True})
        guest = self.cookie, self.csrf
        self.cookie = self.csrf = None
        self.connect()
        owner = self.cookie, self.csrf
        entries = self.request("GET", "/inbox")
        self.assertEqual(len(entries), 1)
        self.assertEqual(set(entries[0]), {"id","title"})
        key = "/inbox/" + entries[0]["id"]
        report = self.request("GET", key)
        self.assertNotIn("name", report)
        self.assertEqual(report["id"], entries[0]["id"])
        self.assertEqual(len(report["pages"]), 2)
        self.assertIn("Salesforce", report["pages"][1]["text"])
        self.assertEqual(report["results"][0]["evidence"][0]["kind"], "Fundstelle")
        self.assertEqual(report["results"][2]["evidence"][0]["kind"], "Verneinung prüfen")
        job = report["job"]
        job["criteria"][0]["term"] = "Java"
        self.request("PUT", body=job)
        self.assertEqual(self.request("GET", key)["job"]["version"], 1)
        status, refreshed, _ = self.call("POST", BASE+key, None, json_null=True)
        self.assertEqual(status, 200, refreshed)
        self.assertEqual(refreshed["job"]["version"], 2)
        self.assertFalse(refreshed["results"][0]["evidence"])
        updated = self.request("POST", key, dict(index=0,text="Java",revision=2))
        self.assertEqual(updated["job"]["version"], 2)
        self.assertEqual(updated["results"][0]["evidence"][0]["quote"], "Java")
        self.assertIn("Python", updated["pages"][0]["original"])
        self.request("POST", "/apply", body, 403)
        self.cookie, self.csrf = guest
        self.request("POST", "/apply", body, 409)
        body["version"] = 2
        self.request("POST", "/apply", body, 201)
        self.cookie, self.csrf = owner
        self.request("DELETE", key)
        self.assertEqual(len(self.request("GET", "/inbox")), 1)
        self.request("POST", "/clear-inbox")
        self.assertFalse(self.request("GET", "/inbox"))
        self.assertEqual(len(self.request("GET")["jobs"]), 3)
        self.cookie, self.csrf = guest
        self.request("POST", "/apply", body, 201)
        self.cookie, self.csrf = owner
        with patch("app.portal.monotonic", return_value=10**12):
            self.assertFalse(self.request("GET", "/inbox"))

    def test_guest_cannot_access_trials(self):
        self.connect("test")
        self.request("GET","/samples/technik",expected=403)
        self.request("PUT","/ocr",{"mode":"off"},403)
        job=self.request("GET")["jobs"][0]
        body=dict(id=job["id"],version=1,name="Example",documents=["YWJj"])
        self.request("POST","/trial",body,403)
        self.request("POST","/apply",dict(id=job["id"],version=1,documents=["YWJj"],force_ocr=True),422)

    def test_comparison(self):
        from app.portal import compare_text
        for other, expected in [("Python und SQL","similar"),("andere Wörter","different"),("","unavailable")]:
            page = dict(text="Python und SQL", comparison=other)
            compare_text(page)
            self.assertEqual(page["consistency"],expected)
            self.assertNotIn("comparison",page)
            self.assertEqual(page["text"],"Python und SQL")

    @unittest.skipUnless((ROOT/".app-data/read-pdf").exists(), "macOS PDF helper required")
    def test_trial(self):
        self.connect()
        self.request("PUT","/ocr",{"mode":"invalid"},422)
        self.request("PUT","/ocr",{"mode":"off"})
        self.assertEqual(self.request("GET")["mode"],"off")
        self.request("PUT","/ocr",{"mode":"auto"})
        job=self.request("GET")["jobs"][0]
        def trial(sample):
            encoded=base64.b64encode((ROOT/"backend/samples"/sample).read_bytes()).decode()
            return self.request("POST","/trial",dict(id=job["id"],version=1,name="Trial",documents=[encoded]))
        plain=trial("technik.pdf")
        demo=trial("kontrast.pdf")
        self.assertEqual(plain["pages"][0]["visual"]["faint"],0)
        visual=demo["pages"][0]["visual"]
        self.assertEqual(visual["faint"],1)
        strip=visual["sample"]
        self.assertGreater(strip["max"],strip["min"])
        self.assertEqual(len(base64.b64decode(strip["pixels"])),strip["width"]*strip["height"])
        self.assertEqual(plain["results"],demo["results"])
        self.assertEqual(self.request("GET","/inbox"),[])

    def test_student_seed_once(self):
        from app.main import create_app
        import sqlite3
        from contextlib import closing
        path=Path(self.temporary.name)
        with closing(sqlite3.connect(path/"portal.sqlite3")) as db,db:
            db.execute("DELETE FROM portal_config")
            db.execute("DELETE FROM portal_jobs WHERE rowid=3")
            before=db.execute("SELECT data FROM portal_jobs").fetchall()
        for _ in range(2):
            self.app=create_app(path/"api.db")
        with closing(sqlite3.connect(path/"portal.sqlite3")) as db:
            after=db.execute("SELECT data FROM portal_jobs ORDER BY rowid").fetchall()
            self.assertEqual(after[:2],before)
            self.assertEqual(len(after),3)
            self.assertIn("IT-Werkstudent",after[2][0])

    def test_tester_download_only_and_trial(self):
        self.connect("tester")
        status,data,headers=self.call("GET",BASE+"/samples/kontrast",binary=True)
        self.assertEqual(status,200)
        self.assertEqual(headers[b"cache-control"],b"no-store")
        self.assertTrue(data.startswith(b"%PDF-"))
        job=self.request("GET")["jobs"][0]
        body=dict(id=job["id"],version=1,name="Example",documents=[base64.b64encode(data).decode()])
        self.request("POST","/apply",{k:v for k,v in body.items() if k!="name"},403)
        self.request("GET","/inbox",expected=403)
        self.request("PUT","/ocr",{"mode":"off"},403)
        if (ROOT/".app-data/read-pdf").exists():
            self.assertEqual(self.request("POST","/trial",body)["pages"][0]["visual"]["faint"],1)
