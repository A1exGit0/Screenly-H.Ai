"""Bounded local request history. Never retain client-supplied paths or headers."""
from collections import deque
from datetime import datetime, timezone
from time import perf_counter
from uuid import uuid4

from starlette.responses import JSONResponse

STATS = "/api/v1/traffic"
METHODS = {"GET", "HEAD", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"}


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class Traffic:
    def __init__(self, limit=2000):
        self.events = deque(maxlen=limit)
        # Keep dashboard polling from displacing business requests.
        self.polls = deque(maxlen=100)
        self.started = timestamp()
        self.total = 0

    def snapshot(self):
        return dict(now=timestamp(), started=self.started, total=self.total,
                    events=list(self.events), polls=list(self.polls))


class RequestHistory:
    def __init__(self, app, history):
        self.app = app
        self.history = history

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        start = perf_counter()
        stamp, identifier = timestamp(), str(uuid4())
        method = scope["method"] if scope["method"] in METHODS else "OTHER"
        status = None
        failed = False

        async def respond(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                message["headers"] = [*message.get("headers", []),
                                      (b"x-request-id", identifier.encode()),
                                      (b"x-request-time", stamp.encode())]
            await send(message)

        try:
            await self.app(scope, receive, respond)
        except Exception:
            failed = True
            if status is not None:
                raise
            response = JSONResponse({"error": {"code": "internal_error",
                "message": "Interner Fehler. Bitte Anfrage-ID prüfen."}},
                status_code=500, headers={"Cache-Control": "no-store"})
            await response(scope, receive, respond)
        finally:
            # Only use known route templates, never concrete object identifiers.
            route = getattr(scope.get("route"), "path", None)
            if not route:
                route = "/" if scope["path"] == "/" else (
                    "Statische Datei" if status in (200, 304) else "Nicht zugeordnet")
            event = dict(id=identifier, time=stamp, method=method, route=route,
                         status=status or 500, failed=failed or status is None,
                         ms=round((perf_counter() - start) * 1000, 2))
            if route == STATS:
                self.history.polls.appendleft(event)
            else:
                self.history.total += 1
                self.history.events.appendleft(event)
