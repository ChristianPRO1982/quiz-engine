"""Vérification du point d’entrée de la refonte."""

import asyncio
from html import escape

from httpx import ASGITransport, AsyncClient

from quiz_engine.app import create_app


def test_engine_http_entrypoint() -> None:
    async def verify() -> None:
        app = create_app()
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.get("/health")
            assert response.status_code == 200
            assert response.json() == {"status": "ok"}

            home = await client.get("/", headers={"Accept-Language": "en"})
            assert home.status_code == 200
            assert f"Bienvenue sur {escape(app.state.app_name)}" in home.text
            for path, current in (("/preparation", "Jeux"), ("/sessions", "Sessions")):
                page = await client.get(path)
                assert page.status_code == 200
                assert 'id="menu-open"' in page.text
                assert f"<h1>{current}</h1>" in page.text

    asyncio.run(verify())
