"""Vérification du point d’entrée de la refonte."""

import asyncio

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
            assert "Game preparation is in development." in home.text
            assert (await client.get("/preparation")).status_code == 404

    asyncio.run(verify())
