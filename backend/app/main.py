import os
from app.portal import SUBMIT
from app.imports import routes, PDF_ROUTE
from dataclasses import asdict
from pathlib import Path
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.infrastructure.profiles_sqlite import SQLiteProfiles
from app.modules.recruiting.domain import InvalidInput, InvalidTransition, ProfileNotFound, RequirementNotFound
from app.modules.recruiting.service import JobProfiles
from app.session import LocalSessions
from app.accounts import Accounts
from app.modules.recruiting.demo import demo, vacancies
from app.traffic import RequestHistory, Traffic, STATS

ROOT = Path(__file__).resolve().parents[2]
COOKIE = "screenly_session"
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120, strict=True)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500, strict=True)]


class Payload(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Payload):
    name: str = Field(min_length=1, max_length=48)
    password: str = Field(min_length=1, max_length=128)


class CreateProfile(Payload):
    title: Title
    requirements: list[Description] = Field(min_length=1, max_length=30)


class RenameProfile(Payload):
    title: Title


class EditRequirement(Payload):
    description: Description


def error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


def create_app(database: Path | None = None, *, port: int = 8000, development: bool = False) -> FastAPI:
    repository = SQLiteProfiles(database or ROOT / ".app-data" / "screenly.sqlite3")
    profiles = JobProfiles(repository)
    accounts = Accounts(repository.path.with_name("accounts.sqlite3"))
    sessions = LocalSessions()
    origins = {f"http://127.0.0.1:{port}"}
    if development:
        origins.add("http://127.0.0.1:5173")

    app = FastAPI(title="Screenly-H.Ai", docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware("http")
    async def local_boundary(request: Request, call_next):
        origin = request.headers.get("origin")
        if request.headers.get("host") != f"127.0.0.1:{port}":
            return error(403, "host_denied", "Nur der konfigurierte lokale Host ist erlaubt.")
        if origin is not None and origin not in origins:
            return error(403, "origin_denied", "Diese Herkunft ist nicht freigegeben.")
        if request.method not in {"GET", "HEAD", "OPTIONS"} and origin not in origins:
            return error(403, "origin_required", "Eine freigegebene Herkunft ist erforderlich.")
        if request.headers.get("sec-fetch-site") == "cross-site":
            return error(403, "cross_site_denied", "Die Anfrage stammt von einer anderen Website.")
        if request.url.path.startswith("/api/") and request.method in {"POST", "PATCH", "PUT"}:
            # Only accept length-delimited JSON for these small prototype operations.
            content_length = request.headers.get("content-length")
            if request.headers.get("transfer-encoding"):
                return error(411, "length_required", "Streaming-Anfragen werden hier nicht unterstützt.")
            if not content_length or not content_length.isascii() or not content_length.isdecimal():
                return error(411, "length_required", "Die Länge der Anfrage ist erforderlich.")
            limit = {PDF_ROUTE: 5_000_000, SUBMIT: 6_700_000, "/api/v1/portal/trial": 6_700_000}.get(request.url.path, 100_000)
            if len(content_length) > 8 or int(content_length) > limit:
                return error(413, "body_too_large", "Die Anfrage ist zu groß.")
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_payload(request, exc):
        return error(422, "invalid_input", "Bitte prüfe die Eingaben und zulässigen Feldlängen.")

    @app.exception_handler(InvalidInput)
    async def invalid_domain_input(request, exc):
        return error(422, "invalid_input", str(exc))

    @app.exception_handler(InvalidTransition)
    async def invalid_transition(request, exc):
        return error(409, "invalid_transition", str(exc))

    @app.exception_handler(ProfileNotFound)
    @app.exception_handler(RequirementNotFound)
    async def not_found(request, exc):
        return error(404, "not_found", "Das angeforderte Objekt wurde nicht gefunden.")

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return error(exc.status_code, "request_denied", str(exc.detail))

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/v1/session")
    def session(request: Request, response: Response):
        if request.headers.get("X-Screenly-Client") != "1":
            raise HTTPException(403, "Die Client-Kennung für den Sitzungsstart fehlt.")
        result = sessions.issue(request.cookies.get(COOKIE))
        if not result:
            raise HTTPException(503, "Die lokale Sitzungskapazität ist erreicht.")
        key, csrf = result
        response.set_cookie(COOKIE, key, httponly=True, samesite="strict", path="/api/v1", max_age=sessions.lifetime_seconds)
        return {"csrf_token": csrf, "role": sessions.role(key)}

    def require_session(request: Request):
        key = request.cookies.get(COOKIE)
        if not sessions.valid(key):
            raise HTTPException(401, "Starte die lokale Sitzung erneut.")
        if request.method not in {"GET", "HEAD"} and not sessions.valid(key, request.headers.get("X-Screenly-CSRF"), write=True):
            raise HTTPException(403, "Die Sitzungsfreigabe für diese Änderung fehlt.")

        return sessions.role(key)

    def require_profiles(role=Depends(require_session)):
        if role not in ("owner", "user"):
            raise HTTPException(403, "Stellenprofile benötigen eine Anmeldung.")

    def require_owner(role=Depends(require_session)):
        if role != "owner":
            raise HTTPException(403, "Nur für lokale Owner.")

    def require_test_access(role=Depends(require_session)):
        if role not in ("tester", "owner"):
            raise HTTPException(403, "Nur für Testkonten und Owner.")

    @app.get("/api/v1/demo/jobs", dependencies=[Depends(require_test_access)])
    def jobs():
        return vacancies()

    @app.get("/api/v1/demo", dependencies=[Depends(require_test_access)])
    def examples():
        return demo()

    @app.post("/api/v1/login", dependencies=[Depends(require_session)])
    def login(payload: Login, request: Request, response: Response):
        role = accounts.verify(payload.name, payload.password)
        if not role:
            raise HTTPException(403, "Anmeldung nicht möglich. Prüfe deine Daten oder warte eine Minute.")
        sessions.revoke(request.cookies.get(COOKIE))
        result = sessions.issue(None, role=role)
        if not result:
            raise HTTPException(503, "Sitzungskapazität erreicht.")
        key, csrf = result
        response.set_cookie(COOKIE, key, httponly=True, samesite="strict", path="/api/v1", max_age=sessions.lifetime_seconds)
        return {"role": role, "csrf_token": csrf}

    @app.post("/api/v1/logout", dependencies=[Depends(require_session)])
    def logout(request: Request, response: Response):
        sessions.revoke(request.cookies.get(COOKIE))
        response.delete_cookie(COOKIE, path="/api/v1")
        return {"status": "ok"}

    router = APIRouter(prefix="/api/v1/job-profiles", dependencies=[Depends(require_profiles)])

    @router.get("")
    def list_profiles():
        return [asdict(profile) for profile in profiles.list()]

    @router.post("", status_code=201)
    def create_profile(payload: CreateProfile):
        return asdict(profiles.create(payload.title, payload.requirements))

    @router.get("/{profile_id}")
    def get_profile(profile_id: UUID):
        return asdict(profiles.get(str(profile_id)))

    @router.patch("/{profile_id}")
    def rename_profile(profile_id: UUID, payload: RenameProfile):
        return asdict(profiles.rename(str(profile_id), payload.title))

    @router.patch("/{profile_id}/requirements/{requirement_id}")
    def edit_requirement(profile_id: UUID, requirement_id: UUID, payload: EditRequirement):
        return asdict(profiles.edit_requirement(str(profile_id), str(requirement_id), payload.description))

    @router.post("/{profile_id}/requirements/{requirement_id}/confirm")
    def confirm_requirement(profile_id: UUID, requirement_id: UUID):
        return asdict(profiles.confirm_requirement(str(profile_id), str(requirement_id)))

    @router.post("/{profile_id}/confirm")
    def confirm_profile(profile_id: UUID):
        return asdict(profiles.confirm(str(profile_id)))

    history = Traffic()
    app.add_middleware(RequestHistory, history=history)

    @app.get(STATS, dependencies=[Depends(require_owner)])
    async def traffic():
        return history.snapshot()

    app.include_router(routes(repository.path, ROOT / ".app-data/read-pdf", require_profiles, require_owner, require_session))
    app.include_router(router)
    dist = ROOT / "frontend" / "dist"
    if (dist / "index.html").is_file():
        app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")
    else:
        @app.get("/", response_class=PlainTextResponse)
        def frontend_not_built():
            return "Screenly-H.Ai: Lokale API aktiv. Die React-Oberfläche muss noch gebaut werden."

    return app


def create_default_app() -> FastAPI:
    return create_app(port=int(os.getenv("SCREENLY_PORT", "8000")), development=os.getenv("SCREENLY_DEV") == "1")
