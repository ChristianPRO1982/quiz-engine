"""Point d’entrée du moteur quiz-engine."""

import asyncio
import gettext
import json
import logging
import os
from configparser import ConfigParser
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import TemplateError
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from starlette.templating import Jinja2Templates

from quiz_engine.config import PrivacySettings
from quiz_engine.preparation.account_maintenance import maintain_local_accounts
from quiz_engine.preparation.api import COOKIE, current_account, is_moderator
from quiz_engine.preparation.api import router as preparation_router
from quiz_engine.preparation.database import (
    DatabaseSettings,
    database_url_from_environment,
    preparation_engine,
)
from quiz_engine.preparation.messages import PREPARATION_MESSAGES
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.service import synchronize_catalog
from quiz_engine.privacy import render_policy

PACKAGE = Path(__file__).resolve().parent
SITE_LOCALES = ("fr", "en")
SITE_THEMES = ("normal", "scout", "taize", "me†al")
LANGUAGE_COOKIE = "qe_language"
WIKI_URL = "https://github.com/ChristianPRO1982/quiz-engine/wiki"
logger = logging.getLogger(__name__)


def _maintain_accounts(
    engine: Engine, settings: DatabaseSettings, blocked_retention_days: int
) -> None:
    with Session(engine) as session, session.begin():
        maintain_local_accounts(
            session, settings=settings, blocked_retention_days=blocked_retention_days
        )


async def _maintenance_loop(
    engine: Engine,
    stop: asyncio.Event,
    settings: DatabaseSettings,
    blocked_retention_days: int,
) -> None:
    while not stop.is_set():
        try:
            await asyncio.wait_for(stop.wait(), timeout=3600)
        except TimeoutError:
            try:
                await asyncio.to_thread(
                    _maintain_accounts, engine, settings, blocked_retention_days
                )
            except Exception:
                logger.exception("Local account maintenance failed")


@asynccontextmanager
async def _lifespan(app: FastAPI):
    if not (os.getenv("DB_PASSWORD_FILE") or os.getenv("DB_PASSWORD_FILE_HOST")):
        yield
        return

    settings = DatabaseSettings.load()
    if settings.users != "local" or settings.groups != "local":
        raise RuntimeError("The preparation interface requires standalone mode.")
    engine = preparation_engine(database_url_from_environment(), settings)
    app.state.preparation_engine = engine
    stop = asyncio.Event()
    task = None
    try:
        if not os.getenv("QUIZ_ENGINE_STARTUP_MANIFEST"):
            with Session(engine) as session, session.begin():
                synchronize_catalog(session, app.state.preparation_registry)
        if settings.users == "local":
            days = app.state.blocked_retention_days
            await asyncio.to_thread(_maintain_accounts, engine, settings, days)
            task = asyncio.create_task(_maintenance_loop(engine, stop, settings, days))
        yield
    finally:
        if task is not None:
            stop.set()
            await task
        app.state.preparation_engine = None
        engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="Quiz Engine", lifespan=_lifespan)
    config = ConfigParser(interpolation=None)
    config.read("config.ini", encoding="utf-8")
    app.state.blocked_retention_days = config.getint(
        "accounts", "blocked_retention_days", fallback=62
    )
    if not 1 <= app.state.blocked_retention_days <= 36500:
        raise ValueError("The blocked-account retention must be 1 to 36500 days.")
    app.state.app_name = (
        config.get("site", "name", fallback="Quiz Engine").strip() or "Quiz Engine"
    )
    app.state.privacy_settings = PrivacySettings.load(
        config,
        site_name=app.state.app_name,
        blocked_days=app.state.blocked_retention_days,
    )
    logo_name = Path(config.get("site", "logo", fallback="scouizzz.png")).name
    app.state.site_logo = logo_name or "scouizzz.png"
    default_theme = config.get("site", "default_theme", fallback="normal").strip()
    if default_theme not in SITE_THEMES:
        default_theme = "normal"
    show_carthographie_link = config.getboolean(
        "site", "show_carthographie_link", fallback=True
    )
    app.state.session_labels = (
        dict(config["session_labels"])
        if config.has_section("session_labels")
        else {"partie": "f"}
    )
    if "partie" not in app.state.session_labels or any(
        gender not in {"f", "m"} for gender in app.state.session_labels.values()
    ):
        raise ValueError(
            "Session labels require a valid gender and the default partie."
        )
    plugin_timeout = config.getfloat(
        "preparation", "plugin_response_seconds", fallback=5.0
    )
    if plugin_timeout <= 0:
        raise ValueError("The plugin response deadline must be positive.")
    registry_options = {
        "choice_sources": {"session_labels": tuple(app.state.session_labels)},
        "timeout_seconds": plugin_timeout,
    }
    manifest_path = os.getenv("QUIZ_ENGINE_STARTUP_MANIFEST")
    if manifest_path:
        with Path(manifest_path).open(encoding="utf-8") as file:
            manifest = json.load(file)
        app.state.preparation_registry = PreparationRegistry.load_worker_manifest(
            manifest, **registry_options
        )
    else:
        app.state.preparation_registry = PreparationRegistry.discover(
            **registry_options
        )
    app.state.timer_default_seconds = config.getint(
        "preparation", "timer_default_seconds", fallback=30
    )
    if app.state.timer_default_seconds < 1:
        raise ValueError("The default timer duration must be positive.")
    app.state.edit_lock_seconds = config.getint(
        "preparation", "edit_lock_seconds", fallback=600
    )
    if app.state.edit_lock_seconds < 1:
        raise ValueError("The preparation edit lock duration must be positive.")
    templates = Jinja2Templates(directory=PACKAGE / "templates")

    app.mount("/static", StaticFiles(directory=PACKAGE / "static"), name="static")
    app.include_router(preparation_router)

    def page_context(request: Request, page: str) -> dict:
        offered = request.headers.get("accept-language", "fr").split(",")
        locales = (
            value.split(";")[0].strip().lower().split("-")[0] for value in offered
        )
        locale = request.cookies.get(LANGUAGE_COOKIE)
        if locale not in SITE_LOCALES:
            locale = next((value for value in locales if value in SITE_LOCALES), "fr")
        translate = gettext.translation(
            "messages", PACKAGE / "i18n" / "locales", [locale], fallback=True
        ).gettext
        wiki_page = config.get("wiki", page, fallback="").strip()
        return {
            "locale": locale,
            "_": translate,
            "app_name": app.state.app_name,
            "site_logo": app.state.site_logo,
            "default_theme": default_theme,
            "current_page": page,
            "show_carthographie_link": show_carthographie_link,
            "wiki_help_url": f"{WIKI_URL}/{quote(wiki_page, safe='')}"
            if wiki_page
            else WIKI_URL,
        }

    def can_view_moderation(request: Request, engine: Engine) -> bool:
        with Session(engine) as db:
            actor = current_account(request, db)
            return actor is not None and is_moderator(db, actor)

    @app.get("/", response_class=HTMLResponse)
    async def home(request: Request) -> HTMLResponse:
        engine = getattr(app.state, "preparation_engine", None)
        if engine is not None and request.cookies.get(COOKIE):
            if await run_in_threadpool(can_view_moderation, request, engine):
                return preparation_page(
                    request, "home", "index.html", show_moderation=True
                )
        return templates.TemplateResponse(
            request,
            "index.html",
            page_context(request, "home"),
        )

    @app.get("/sessions", response_class=HTMLResponse)
    async def sessions(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request,
            "sessions.html",
            page_context(request, "sessions"),
        )

    def preparation_page(
        request: Request, page: str, template: str, **extra_context: object
    ) -> HTMLResponse:
        context = {**page_context(request, page), **extra_context}
        # Reuse the compiled catalogue for texts created by the browser.
        catalogue = gettext.translation(
            "messages",
            PACKAGE / "i18n" / "locales",
            [context["locale"]],
            fallback=True,
        )
        context["_"] = catalogue.gettext
        context["messages"] = {
            message: catalogue.gettext(message) for message in PREPARATION_MESSAGES
        }
        return templates.TemplateResponse(request, template, context)

    @app.get("/preparation", response_class=HTMLResponse)
    async def preparation(request: Request) -> HTMLResponse:
        return preparation_page(request, "games", "preparation.html")

    @app.get("/account", response_class=HTMLResponse)
    async def account(request: Request) -> HTMLResponse:
        return preparation_page(request, "account", "account.html")

    @app.get("/groups", response_class=HTMLResponse)
    async def groups(request: Request) -> HTMLResponse:
        return preparation_page(request, "groups", "groups.html")

    @app.get("/themes", response_class=HTMLResponse)
    async def themes(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request, "site_preferences.html", page_context(request, "themes")
        )

    @app.get("/language", response_class=HTMLResponse)
    async def language(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request, "site_preferences.html", page_context(request, "language")
        )

    @app.post("/language")
    async def change_language(request: Request, locale: str) -> RedirectResponse:
        if locale not in SITE_LOCALES:
            raise HTTPException(status_code=400)
        response = RedirectResponse(request.url_for("language").path, status_code=303)
        response.set_cookie(
            LANGUAGE_COOKIE,
            locale,
            max_age=365 * 24 * 60 * 60,
            httponly=True,
            samesite="lax",
            secure=request.url.scheme == "https",
        )
        return response

    @app.get("/privacy", response_class=HTMLResponse)
    async def privacy(request: Request) -> HTMLResponse:
        context = page_context(request, "privacy")
        try:
            policy_html, fallback = render_policy(
                app.state.privacy_settings, context["locale"]
            )
        except (OSError, TemplateError, ValueError) as exc:
            raise HTTPException(503, "Privacy policy unavailable") from exc
        return templates.TemplateResponse(
            request,
            "privacy.html",
            {
                **context,
                "policy_html": policy_html,
                "policy_fallback": fallback,
            },
        )

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
