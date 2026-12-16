import asyncio
import io
import logging
import os
from pathlib import Path
from typing import Annotated, Literal

import psycopg
import qrcode
from fastapi import FastAPI, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StringConstraints

from .engine import Engine, QuizError, Results, Session
from .storage import PostgresResults

API = "/api/v2/sessions"
STATIC = Path(__file__).with_name("static")
Role = Literal["host", "player"]
logger = logging.getLogger(__name__)


class Join(BaseModel):
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=24)
    ]


class Advance(BaseModel):
    step: Annotated[int, Field(ge=0, strict=True)]


class Answer(Advance):
    choice: Annotated[int, Field(ge=0, le=3, strict=True)]


def origin_allowed(connection: Request | WebSocket) -> bool:
    url = connection.url
    scheme = "https" if url.scheme in {"https", "wss"} else "http"
    origin = connection.headers.get("origin")
    return origin is None or origin == f"{scheme}://{url.netloc}"


def cookie(
    response: Response, request: Request, session: Session, role: Role, token: str
) -> None:
    response.set_cookie(
        key=f"livequiz_{role}",
        value=token,
        path=f"{API}/{session.code}",
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="strict",
    )


def token_for(connection: Request | WebSocket, role: Role) -> str:
    return connection.cookies.get(f"livequiz_{role}", "")


def qr_response(url: str) -> Response:
    png = io.BytesIO()
    qrcode.make(url).save(png, format="PNG")
    return Response(png.getvalue(), media_type="image/png")


def build_app(storage: Results) -> FastAPI:
    app = FastAPI(title="Livequiz", version="2")
    app.mount("/assets", StaticFiles(directory=STATIC), name="assets")
    engine = Engine()

    @app.middleware("http")
    async def check_origin(request: Request, call_next):
        if request.method == "POST" and not origin_allowed(request):
            return JSONResponse({"detail": "Origine refusée."}, status_code=403)
        response = await call_next(request)
        if request.url.path.startswith(API):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(QuizError)
    async def quiz_error(request: Request, error: QuizError):
        return JSONResponse({"detail": error.detail}, status_code=error.status)

    @app.get("/", include_in_schema=False)
    @app.get("/join", include_in_schema=False)
    @app.get("/host/{code}", include_in_schema=False)
    @app.get("/play/{code}", include_in_schema=False)
    @app.get("/demo/{role}", include_in_schema=False)
    async def index():
        return FileResponse(STATIC / "index.html")

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.get("/demo-qr", include_in_schema=False)
    async def demo_qr(request: Request):
        url = request.base_url.replace(path="/demo/player", query="code=COSMOS")
        return qr_response(str(url))

    @app.post(API, status_code=201)
    async def create(request: Request, response: Response):
        session = engine.create()
        cookie(response, request, session, "host", session.host)
        return {"code": session.code}

    @app.post(API + "/{code}/join")
    async def join(code: str, data: Join, request: Request, response: Response):
        session = engine.get(code)
        token = session.join(data.name, token_for(request, "player"))
        cookie(response, request, session, "player", token)
        return {"code": session.code}

    @app.post(API + "/{code}/advance")
    async def advance(code: str, data: Advance, request: Request):
        session = engine.get(code)
        try:
            await session.advance(token_for(request, "host"), data.step, storage)
        except (psycopg.Error, OSError) as exc:
            logger.exception("Could not save result for session %s", session.id)
            raise QuizError(503, "Résultats indisponibles. Réessaie.") from exc
        return {"step": session.step}

    @app.post(API + "/{code}/answer")
    async def answer(code: str, data: Answer, request: Request):
        session = engine.get(code)
        session.answer(token_for(request, "player"), data.step, data.choice)
        return {"step": session.step}

    @app.get(API + "/{code}/state")
    async def state(code: str, role: Role, request: Request):
        session = engine.get(code)
        token = token_for(request, role)
        session.authorize(role, token)
        return session.snapshot(role, token)

    @app.get(API + "/{code}/qr")
    async def qr(code: str, request: Request):
        session = engine.get(code)
        session.authorize("host", token_for(request, "host"))
        url = request.base_url.replace(path="/join", query=f"code={session.code}")
        return qr_response(str(url))

    @app.websocket(API + "/{code}/live")
    async def live(websocket: WebSocket, code: str, role: Role):
        token = token_for(websocket, role)
        try:
            if not origin_allowed(websocket):
                raise QuizError(403, "Origine refusée.")
            session = engine.get(code)
            session.authorize(role, token)
        except QuizError:
            await websocket.close(code=1008)
            return

        await websocket.accept()
        changed = asyncio.Event()
        session.listeners.add(changed)

        async def send_snapshots():
            while True:
                changed.clear()
                if engine.sessions.get(session.code) is not session:
                    await websocket.close(code=1008)
                    return
                await websocket.send_json(
                    {"type": "SESSION_STATE", "payload": session.snapshot(role, token)}
                )
                await changed.wait()

        async def watch_disconnect():
            while (await websocket.receive())["type"] != "websocket.disconnect":
                pass

        tasks = [
            asyncio.create_task(coro()) for coro in (send_snapshots, watch_disconnect)
        ]
        try:
            done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for task in done:
                task.result()
        except (WebSocketDisconnect, OSError):
            pass
        finally:
            session.listeners.discard(changed)
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)

    return app


def create_app() -> FastAPI:
    return build_app(PostgresResults(os.environ["LIVEQUIZ_DATABASE_URL"]))
