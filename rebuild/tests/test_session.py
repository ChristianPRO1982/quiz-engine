import asyncio
import json
import os

import httpx
import psycopg
import pytest
import websockets
from fastapi.testclient import TestClient
from websockets.sync.client import connect as connect_sync

from livequiz.app import API, build_app
from livequiz.storage import PostgresResults, migrate


def finish(host, room, reveal_step=2):
    for step in range(reveal_step, 7):
        response = host.post(f"{room}/advance", json={"step": step})
        assert response.status_code == 200, response.text


def test_session_and_reconnect(server, results):
    with httpx.Client(base_url=server) as host, httpx.Client(base_url=server) as player:
        assert host.get("/health").json() == {"status": "ok"}
        assert (
            player.post(f"{API}/ABCDEF/join", json={"name": "Camille"}).status_code
            == 404
        )
        assert (
            host.post(API, headers={"Origin": "https://example.net"}).status_code == 403
        )
        created = host.post(API)
        assert created.status_code == 201
        room = f"{API}/{created.json()['code']}"
        assert host.get(f"{room}/qr").headers["content-type"] == "image/png"
        assert player.get(f"{room}/qr").status_code == 403
        assert (
            player.post(f"{room}/join", json={"name": " Camille "}).status_code == 200
        )
        assert (
            player.post(f"{room}/join", json={"name": "Duplicate"}).status_code == 200
        )
        assert player.post(f"{room}/advance", json={"step": 0}).status_code == 403
        url = server.replace("http://", "ws://", 1) + f"{room}/live?role=player"
        token = player.cookies.get("livequiz_player")
        headers = {"Cookie": f"livequiz_player={token}"}
        with connect_sync(url, additional_headers=headers) as websocket:
            assert json.loads(websocket.recv(timeout=5))["payload"]["player_count"] == 1
            assert host.post(f"{room}/advance", json={"step": 0}).status_code == 200
            question = json.loads(websocket.recv(timeout=5))["payload"]
            assert question["phase"] == "question"
            assert "correct" not in question and "players" not in question
        with connect_sync(url, additional_headers=headers) as websocket:
            assert json.loads(websocket.recv(timeout=5))["payload"] == question
            answer = {"step": question["step"], "choice": 2}
            for _ in range(2):
                assert player.post(f"{room}/answer", json=answer).status_code == 200
            assert json.loads(websocket.recv(timeout=5))["payload"]["selected"] == 2
            assert (
                player.post(f"{room}/answer", json={**answer, "choice": 0}).status_code
                == 409
            )
            assert host.post(f"{room}/advance", json={"step": 1}).status_code == 200
            assert json.loads(websocket.recv(timeout=5))["payload"]["score"] == 1
            assert host.post(f"{room}/advance", json={"step": 1}).status_code == 409
            assert player.post(f"{room}/answer", json=answer).status_code == 409
        finish(host, room)
        assert player.get(f"{room}/state?role=player").json()["score"] == 1
        assert list(results.saved.values()) == [[{"name": "Camille", "score": 1}]]


def test_storage_failure_leaves_the_host_at_reveal(results):
    class FlakyResults:
        attempts = 0

        async def save(self, *args):
            self.attempts += 1
            if self.attempts == 1:
                raise psycopg.OperationalError("temporary storage failure")
            await results.save(*args)

    with TestClient(build_app(FlakyResults())) as host:
        room = f"{API}/{host.post(API).json()['code']}"
        for step in range(6):
            assert host.post(f"{room}/advance", json={"step": step}).status_code == 200
        assert host.post(f"{room}/advance", json={"step": 6}).status_code == 503
        assert host.get(f"{room}/state?role=host").json()["phase"] == "reveal"
        assert host.post(f"{room}/advance", json={"step": 6}).status_code == 200
        assert host.post(f"{room}/advance", json={"step": 6}).status_code == 409
        assert len(results.saved) == 1


@pytest.mark.postgres
def test_result_is_committed_on_postgresql():
    url = os.getenv("LIVEQUIZ_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set LIVEQUIZ_TEST_DATABASE_URL to an isolated test database")
    migrate(url)
    migrate(url)
    with TestClient(build_app(PostgresResults(url))) as host:
        code = host.post(API).json()["code"]
        room = f"{API}/{code}"
        assert host.post(f"{room}/join", json={"name": "Sacha"}).status_code == 200
        finish(host, room, reveal_step=0)
        assert host.get(f"{room}/state?role=host").json()["phase"] == "finished"
    with psycopg.connect(url) as connection:
        assert connection.execute(
            "SELECT players FROM livequiz_v2.results WHERE code = %s", (code,)
        ).fetchall() == [([{"name": "Sacha", "score": 0}],)]


def test_eighty_live_players(server, results):
    async def run():
        async with httpx.AsyncClient(base_url=server, timeout=10) as host:
            room = f"{API}/{(await host.post(API)).json()['code']}"
            url = server.replace("http://", "ws://", 1) + f"{room}/live?role=player"
            ready = asyncio.Queue()

            async def player(index):
                async with httpx.AsyncClient(base_url=server, timeout=10) as client:
                    assert (
                        await client.post(
                            f"{room}/join", json={"name": f"Joueur {index}"}
                        )
                    ).status_code == 200
                    token = client.cookies.get("livequiz_player")
                    headers = {"Cookie": f"livequiz_player={token}"}
                    async with websockets.connect(
                        url, additional_headers=headers
                    ) as websocket:
                        assert (
                            json.loads(await websocket.recv())["payload"]["phase"]
                            == "lobby"
                        )
                        ready.put_nowait(index)
                        while True:
                            state = json.loads(await websocket.recv())["payload"]
                            if state["phase"] == "question":
                                break
                        response = await client.post(
                            f"{room}/answer", json={"step": state["step"], "choice": 2}
                        )
                        assert response.status_code == 200
                        while True:
                            state = json.loads(await websocket.recv())["payload"]
                            if state["selected"] == 2:
                                return

            async with asyncio.TaskGroup() as group:
                for index in range(80):
                    group.create_task(player(index))
                for _ in range(80):
                    await asyncio.wait_for(ready.get(), timeout=10)
                assert (
                    await host.post(f"{room}/join", json={"name": "Excédent"})
                ).status_code == 409
                assert (
                    await host.post(f"{room}/advance", json={"step": 0})
                ).status_code == 200
            state = (await host.get(f"{room}/state?role=host")).json()
            assert state["answer_count"] == 80
            for step in range(1, 7):
                assert (
                    await host.post(f"{room}/advance", json={"step": step})
                ).status_code == 200
            scores = next(iter(results.saved.values()))
            assert len(scores) == 80 and all(row["score"] == 1 for row in scores)

    asyncio.run(asyncio.wait_for(run(), timeout=30))
