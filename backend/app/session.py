import secrets
import threading
import time


class LocalSessions:
    """Browser-session boundary for the single-user local prototype, not user authentication."""

    def __init__(self, lifetime_seconds: int = 8 * 60 * 60):
        self.lifetime_seconds = lifetime_seconds
        self._sessions: dict[str, tuple[str, float, str]] = {}
        self._lock = threading.Lock()

    def issue(self, existing: str | None, *, role: str = "test") -> tuple[str, str] | None:
        with self._lock:
            now = time.monotonic()
            self._sessions = {key: value for key, value in self._sessions.items() if value[1] > now}
            if existing and existing in self._sessions:
                return existing, self._sessions[existing][0]
            if len(self._sessions) >= 64:
                return None
            key, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
            self._sessions[key] = (csrf, now + self.lifetime_seconds, role)
            return key, csrf

    def valid(self, key: str | None, csrf: str | None = None, *, write: bool = False) -> bool:
        with self._lock:
            entry = self._sessions.get(key) if key else None
            return bool(entry and entry[1] > time.monotonic() and (
                not write or (csrf is not None and csrf.isascii() and secrets.compare_digest(entry[0], csrf))
            ))

    def role(self, key):
        with self._lock:
            entry = self._sessions.get(key)
            return entry[2] if entry and entry[1] > time.monotonic() else None

    def revoke(self, key):
        with self._lock:
            self._sessions.pop(key, None)
