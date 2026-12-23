"""FastAPI application for quiz-engine runtime."""

from __future__ import annotations

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from starlette.templating import Jinja2Templates

from auth.deps import get_current_user
from auth.settings import AuthSettings
from quiz_engine.db.session import get_session
from quiz_engine.i18n import get_catalog, get_translator, select_locale
from quiz_engine.middleware.session import SessionCookieMiddleware
from quiz_engine.plugins.registry import build_default_registry
from quiz_engine.preparation.account_maintenance import maintain_local_accounts
from quiz_engine.preparation.database import (
    DatabaseSettings,
    database_url_from_environment,
    preparation_engine,
)
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.service import synchronize_catalog
from quiz_engine.routers.admin import router as admin_router
from quiz_engine.routers.auth import router as auth_router
from quiz_engine.routers.host import router as host_router
from quiz_engine.routers.join import router as join_router
from quiz_engine.routers.preparation_api import router as preparation_router
from quiz_engine.routers.quiz_preview import router as quiz_preview_router
from quiz_engine.routers.quizzes import router as quizzes_router
from quiz_engine.routers.ws import router as ws_router
from quiz_engine.services.auth_service import list_user_roles_for_subject
from quiz_engine.services.session_live_service import SessionLiveService

logger = logging.getLogger(__name__)


def _maintain_accounts(engine) -> None:
    with Session(engine) as session, session.begin():
        maintain_local_accounts(session)


async def _maintenance_loop(engine, stop: asyncio.Event) -> None:
    while True:
        try:
            await asyncio.wait_for(stop.wait(), timeout=3600)
            return
        except TimeoutError:
            try:
                await asyncio.to_thread(_maintain_accounts, engine)
            except Exception:
                logger.exception("Local account maintenance failed")


def _template_auth_context(request: Request) -> dict[str, Any]:
    current_user = get_current_user(request)
    if current_user is None:
        return {"auth_roles": []}
    with get_session() as session:
        roles = list_user_roles_for_subject(session, subject=current_user.subject)
    return {"auth_roles": sorted(roles)}


def _template_i18n_context(request: Request) -> dict[str, Any]:
    locale = select_locale(request.headers.get("accept-language"))
    translator = get_translator(locale)
    return {
        "locale": locale,
        "_": translator.gettext,
        "translations": get_catalog(locale),
    }


@asynccontextmanager
async def _lifespan(app: FastAPI):
    if not (
        os.environ.get("DB_PASSWORD_FILE") or os.environ.get("DB_PASSWORD_FILE_HOST")
    ):
        yield
        return
    database_settings = DatabaseSettings.load()
    engine = preparation_engine(database_url_from_environment(), database_settings)
    task = None
    stop = asyncio.Event()
    try:
        with Session(engine) as session, session.begin():
            synchronize_catalog(session, app.state.preparation_registry)
        app.state.preparation_engine = engine
        app.state.preparation_database_settings = database_settings
        if database_settings.users == "local":
            await asyncio.to_thread(_maintain_accounts, engine)
            task = asyncio.create_task(_maintenance_loop(engine, stop))
        yield
    finally:
        if task is not None:
            stop.set()
            await task
        engine.dispose()


def create_app() -> FastAPI:
    settings = AuthSettings.from_env()
    app = FastAPI(lifespan=_lifespan)
    app.add_middleware(
        SessionCookieMiddleware,
        secret_key=settings.session_secret_key,
        cookie_name="qe_session",
    )

    templates_dir = Path(__file__).resolve().parent / "templates"
    static_dir = Path(__file__).resolve().parent / "static"
    templates = Jinja2Templates(
        directory=str(templates_dir),
        context_processors=[_template_auth_context, _template_i18n_context],
    )
    app.state.templates = templates
    app.state.plugin_registry = build_default_registry()
    app.state.preparation_registry = PreparationRegistry.discover()
    app.state.session_live_service = SessionLiveService()
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    @app.get("/", response_class=HTMLResponse)
    async def home(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request,
            "home.html",
            {
                "is_dev": settings.mode == "dev",
                "current_user": get_current_user(request),
            },
        )

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/preparation", response_class=HTMLResponse)
    @app.get("/preparation/moderation", response_class=HTMLResponse)
    async def preparation_page() -> FileResponse:
        return FileResponse(templates_dir / "preparation" / "index.html")

    app.include_router(preparation_router)
    app.include_router(auth_router)
    app.include_router(quizzes_router)
    app.include_router(admin_router)
    app.include_router(quiz_preview_router)
    app.include_router(host_router)
    app.include_router(join_router)
    app.include_router(ws_router)

    return app


app = create_app()
