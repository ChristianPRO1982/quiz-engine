"""Point d’entrée du moteur quiz-engine."""

import asyncio
import gettext
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from starlette.templating import Jinja2Templates

from quiz_engine.preparation.account_maintenance import maintain_local_accounts
from quiz_engine.preparation.database import (
    DatabaseSettings,
    database_url_from_environment,
    preparation_engine,
)
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.service import synchronize_catalog

PACKAGE = Path(__file__).resolve().parent
logger = logging.getLogger(__name__)


def _maintain_accounts(engine: Engine) -> None:
    with Session(engine) as session, session.begin():
        maintain_local_accounts(session)


async def _maintenance_loop(engine: Engine, stop: asyncio.Event) -> None:
    while not stop.is_set():
        try:
            await asyncio.wait_for(stop.wait(), timeout=3600)
        except TimeoutError:
            try:
                await asyncio.to_thread(_maintain_accounts, engine)
            except Exception:
                logger.exception("Local account maintenance failed")


@asynccontextmanager
async def _lifespan(app: FastAPI):
    if not (os.getenv("DB_PASSWORD_FILE") or os.getenv("DB_PASSWORD_FILE_HOST")):
        yield
        return

    settings = DatabaseSettings.load()
    engine = preparation_engine(database_url_from_environment(), settings)
    stop = asyncio.Event()
    task = None
    try:
        with Session(engine) as session, session.begin():
            synchronize_catalog(session, app.state.preparation_registry)
        if settings.users == "local":
            await asyncio.to_thread(_maintain_accounts, engine)
            task = asyncio.create_task(_maintenance_loop(engine, stop))
        yield
    finally:
        if task is not None:
            stop.set()
            await task
        engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="Quiz Engine", lifespan=_lifespan)
    app.state.preparation_registry = PreparationRegistry.discover()
    templates = Jinja2Templates(directory=PACKAGE / "templates")

    @app.get("/", response_class=HTMLResponse)
    async def home(request: Request) -> HTMLResponse:
        offered = request.headers.get("accept-language", "fr").split(",")
        locales = (
            value.split(";")[0].strip().lower().split("-")[0] for value in offered
        )
        locale = next((value for value in locales if value in {"fr", "en"}), "fr")
        translate = gettext.translation(
            "messages", PACKAGE / "i18n" / "locales", [locale], fallback=True
        ).gettext
        return templates.TemplateResponse(
            request, "index.html", {"locale": locale, "_": translate}
        )

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
