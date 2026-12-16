import os
import socket
import threading
import time
from uuid import UUID

import pytest
import uvicorn

from livequiz.app import build_app


class MemoryResults:
    def __init__(self):
        self.saved: dict[UUID, list[dict]] = {}

    async def save(self, session_id: UUID, code: str, players: list[dict]):
        self.saved[session_id] = players


@pytest.fixture
def results():
    return MemoryResults()


@pytest.fixture
def app(results):
    return build_app(results)


@pytest.fixture
def server(app):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        service = uvicorn.Server(
            uvicorn.Config(app, log_level="warning", ws="websockets-sansio")
        )
        thread = threading.Thread(
            target=service.run, kwargs={"sockets": [sock]}, daemon=True
        )
        thread.start()
        deadline = time.monotonic() + 5
        try:
            while (
                not service.started
                and thread.is_alive()
                and time.monotonic() < deadline
            ):
                time.sleep(0.01)
            assert service.started, "The local web server did not start"
            yield f"http://127.0.0.1:{sock.getsockname()[1]}"
        finally:
            service.should_exit = True
            thread.join(timeout=5)


@pytest.fixture
def chromium():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        executable = os.getenv("LIVEQUIZ_CHROMIUM")
        with playwright.chromium.launch(executable_path=executable) as browser:
            yield browser
