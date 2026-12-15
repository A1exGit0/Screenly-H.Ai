import sqlite3
from collections.abc import Callable
from contextlib import contextmanager
from pathlib import Path

from app.modules.recruiting.domain import JobProfile, ProfileNotFound, Requirement


class SQLiteProfiles:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        # Create new local databases without making them available to other OS users.
        if not path.exists():
            path.touch(mode=0o600, exist_ok=True)
        with self._connection() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS job_profiles (
                    id TEXT PRIMARY KEY, title TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('draft', 'confirmed')),
                    version INTEGER NOT NULL CHECK(version >= 1)
                );
                CREATE TABLE IF NOT EXISTS requirements (
                    id TEXT PRIMARY KEY,
                    profile_id TEXT NOT NULL REFERENCES job_profiles(id) ON DELETE CASCADE,
                    position INTEGER NOT NULL, description TEXT NOT NULL,
                    confirmed INTEGER NOT NULL CHECK(confirmed IN (0, 1)),
                    UNIQUE(profile_id, position)
                );
            """)

    @contextmanager
    def _connection(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def _read(self, db: sqlite3.Connection, profile_id: str) -> JobProfile:
        row = db.execute("SELECT * FROM job_profiles WHERE id = ?", (profile_id,)).fetchone()
        if row is None:
            raise ProfileNotFound()
        requirements = db.execute(
            "SELECT * FROM requirements WHERE profile_id = ? ORDER BY position", (profile_id,)
        )
        return JobProfile(row["id"], row["title"], tuple(
            Requirement(item["id"], item["description"], bool(item["confirmed"]))
            for item in requirements
        ), row["status"], row["version"])

    def _save(self, db: sqlite3.Connection, profile: JobProfile) -> None:
        db.execute("""
            INSERT INTO job_profiles(id, title, status, version) VALUES (?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET title=excluded.title, status=excluded.status, version=excluded.version
        """, (profile.id, profile.title, profile.status, profile.version))
        for position, item in enumerate(profile.requirements):
            db.execute("""
                INSERT INTO requirements(id, profile_id, position, description, confirmed) VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET description=excluded.description, confirmed=excluded.confirmed
            """, (item.id, profile.id, position, item.description, int(item.confirmed)))

    def add(self, profile: JobProfile) -> JobProfile:
        with self._connection() as db:
            self._save(db, profile)
        return profile

    def get(self, profile_id: str) -> JobProfile:
        with self._connection() as db:
            db.execute("BEGIN")
            return self._read(db, profile_id)

    def list(self) -> list[JobProfile]:
        with self._connection() as db:
            db.execute("BEGIN")
            ids = db.execute("SELECT id FROM job_profiles ORDER BY rowid DESC").fetchall()
            return [self._read(db, row["id"]) for row in ids]

    def change(self, profile_id: str, transition: Callable[[JobProfile], JobProfile]) -> JobProfile:
        with self._connection() as db:
            # Serialize read/validate/write so simultaneous edits cannot lose confirmations.
            db.execute("BEGIN IMMEDIATE")
            profile = transition(self._read(db, profile_id))
            self._save(db, profile)
            return profile
