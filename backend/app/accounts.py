"""Local account setup is only available to the OS user running Screenly."""
import argparse
import getpass
import hashlib
import hmac
import re
import secrets
import sqlite3
import threading
import time
from collections import deque
from contextlib import closing
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / ".app-data"


ACCOUNT_SCHEMA = """CREATE TABLE IF NOT EXISTS accounts (
                name TEXT PRIMARY KEY, role TEXT CHECK(role IN ('owner','user','tester')),
                salt BLOB NOT NULL, digest BLOB NOT NULL)"""


def derive(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**17, r=8, p=1,
                          maxmem=256 * 1024**2, dklen=32)


class Accounts:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.failures = deque()
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.touch(mode=0o600, exist_ok=True)
        with closing(sqlite3.connect(path)) as db:
            db.execute(ACCOUNT_SCHEMA)

    def add(self, name, role, password):
        if not re.fullmatch(r'[a-zA-Z0-9._-]{1,48}', name) or not 15 <= len(password) <= 128:
            raise ValueError("Name: 1–48 Zeichen (A–Z, a–z, 0–9, ._-); Passwort: 15–128 Zeichen.")
        salt = secrets.token_bytes(16)
        with closing(sqlite3.connect(self.path)) as db, db:
            # Upgrade only on explicit tester creation. Preserve existing account hashes.
            db.execute("BEGIN IMMEDIATE")
            schema = db.execute("SELECT sql FROM sqlite_master WHERE name='accounts'").fetchone()[0]
            if role == "tester" and "'tester'" not in schema:
                db.execute("ALTER TABLE accounts RENAME TO accounts_previous")
                db.execute(ACCOUNT_SCHEMA)
                db.execute("INSERT INTO accounts SELECT name,role,salt,digest FROM accounts_previous")
                db.execute("DROP TABLE accounts_previous")
            db.execute("INSERT INTO accounts VALUES (?,?,?,?)",
                       (name, role, salt, derive(password, salt)))

    def verify(self, name, password):
        with self.lock:
            while self.failures and self.failures[0] < time.monotonic() - 60:
                self.failures.popleft()
            if len(self.failures) >= 8:
                return None
            with closing(sqlite3.connect(self.path)) as db:
                row = db.execute("SELECT role,salt,digest FROM accounts WHERE name=?", (name,)).fetchone()
            digest = derive(password, row[1] if row else bytes(16))
            if row and hmac.compare_digest(digest, row[2]):
                return row[0]
            self.failures.append(time.monotonic())
            return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("role", choices=["owner", "user", "tester"])
    parser.add_argument("name")
    args = parser.parse_args()
    secret = getpass.getpass("Neues Passwort (15–128 Zeichen): ")
    if secret != getpass.getpass("Wiederholen: "):
        parser.error("Passwörter stimmen nicht überein.")
    try:
        Accounts(DATA / "accounts.sqlite3").add(args.name, args.role, secret)
    except ValueError as exc:
        parser.error(str(exc))
    except sqlite3.IntegrityError:
        parser.error("Kontoname bereits vergeben.")
    print("Lokales Konto angelegt.")
