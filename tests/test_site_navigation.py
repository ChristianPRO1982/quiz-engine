import asyncio

import pytest
from httpx import ASGITransport, AsyncClient

from quiz_engine.app import create_app


@pytest.mark.parametrize("configured", [None, "true", "false"])
def test_drawer_footer_and_page_wiki_link(tmp_path, monkeypatch, configured):
    logo_option = (
        "" if configured is None else f"show_carthographie_link = {configured}\n"
    )
    (tmp_path / "config.ini").write_text(
        f"[site]\n{logo_option}\n[wiki]\nsessions = Aide sessions\n", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)

    async def verify():
        async with AsyncClient(
            transport=ASGITransport(app=create_app()), base_url="http://testserver"
        ) as client:
            home = await client.get("/")
            sessions = await client.get("/sessions")
            assert home.status_code == sessions.status_code == 200
            assert ('alt="cARThographie"' in home.text) is (configured != "false")
            assert "quiz-engine/blob/main/CHANGELOG.md" in home.text
            assert (
                'href="https://github.com/ChristianPRO1982/quiz-engine/wiki"'
                in home.text
            )
            assert "quiz-engine/wiki/Aide%20sessions" in sessions.text
            assert 'href="#site-top"' in home.text
            assert home.text.count('href="http://testserver/privacy"') == 2

            assert (await client.get("/privacy")).status_code == 200

    asyncio.run(verify())


def test_navigation_order_and_preferences():
    async def verify():
        async with AsyncClient(
            transport=ASGITransport(app=create_app()), base_url="http://testserver"
        ) as client:
            home = (await client.get("/")).text
            rail, drawer = home.split('<aside id="navigation"', 1)
            assert rail.index("data-logout") < rail.index("#profile-panel")
            assert drawer.index("#login") < drawer.index("#registration")
            assert drawer.index("data-logout") < drawer.index("#profile-panel")
            assert (
                drawer.index("/themes")
                < drawer.index("/language")
                < drawer.index("/privacy")
            )
            assert (await client.get("/themes")).text.count("data-theme-select=") == 4
            games = (await client.get("/preparation")).text
            assert "data-theme-select=" not in games
            for control in (
                "login",
                "profile-panel",
                "account-name",
                "moderation",
                "group-list",
            ):
                assert f'id="{control}"' not in games
            assert rail.index('href="/preparation"') < rail.index('href="/groups"')
            assert drawer.index('href="/preparation"') < drawer.index('href="/groups"')
            account = (await client.get("/account")).text
            assert 'id="login"' in account and 'id="moderation"' not in account
            assert 'id="moderation"' not in home
            assert 'id="profile-panel"' in account
            assert 'id="group-list"' in (await client.get("/groups")).text
            assert (
                'lang="en"'
                in (await client.get("/", headers={"Accept-Language": "en"})).text
            )
            english = (
                await client.get("/preparation", headers={"Accept-Language": "en-US"})
            ).text
            assert "Back to games" in english
            assert "Resume editing" in english
            assert "Sign out" in english

            response = await client.post("/language?locale=fr", follow_redirects=False)
            assert response.status_code == 303
            assert response.headers["location"] == "/language"
            assert client.cookies["qe_language"] == "fr"
            assert (
                'lang="fr"'
                in (
                    await client.get("/sessions", headers={"Accept-Language": "en"})
                ).text
            )
            assert (await client.post("/language?locale=unknown")).status_code == 400

    asyncio.run(verify())


def test_privacy_displays_configured_controller_and_contact(tmp_path, monkeypatch):
    (tmp_path / "config.ini").write_text(
        "[privacy]\ncontroller_name = Association test\n"
        "contact_email = contact@example.org\n"
        "[preparation_database]\nschema = qe\nusers = local\ngroups = local\n"
        "[accounts]\nblocked_retention_days = 17\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)

    async def verify():
        async with AsyncClient(
            transport=ASGITransport(app=create_app()), base_url="http://testserver"
        ) as client:
            page = (await client.get("/privacy")).text
            assert "Association test" in page
            assert 'href="mailto:contact@example.org"' in page
            assert "17 jours" in page
            assert "qe-catalog-sort" in page

    asyncio.run(verify())
