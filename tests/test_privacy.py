"""Privacy policy rendering and installation-specific configuration."""

import asyncio
import shutil
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from quiz_engine.app import create_app


@pytest.fixture
def policy_dir(tmp_path):
    source = Path(__file__).resolve().parents[1] / "docs" / "policy"
    target = tmp_path / "policy"
    shutil.copytree(source, target)
    return target


def make_app(tmp_path, monkeypatch, policy_dir, *, extra="", users="local"):
    (tmp_path / "config.ini").write_text(
        "[site]\nname = Demo\n[preparation_database]\n"
        f"schema = qe\nusers = {users}\ngroups = local\n"
        "[accounts]\nblocked_retention_days = 17\n[privacy]\n"
        f"policy_directory = {policy_dir}\n{extra}",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    return create_app()


def test_render_policy_from_config_and_reload(policy_dir, tmp_path, monkeypatch):
    app = make_app(
        tmp_path,
        monkeypatch,
        policy_dir,
        extra=(
            "controller_name = Example Association\n"
            "contact_email = privacy@example.org\n"
            "updated_at = 2027-01-02\nhosting_provider = Example Host\n"
            "hosting_location = France\nsupervisory_authority_name = Authority\n"
            "supervisory_authority_url = https://example.org\n"
            "legal_basis_account = Example legal basis\n"
            "technical_logs_information = Logs retained for 7 days\n"
            "backup_enabled = true\nbackup_provider = Backup Co\n"
            "backup_location = France\nbackup_retention_duration = 30 days\n"
            "email_provider_enabled = true\nemail_provider = Mail Co\n"
        ),
    )

    async def verify():
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            page = (await client.get("/privacy")).text
            for value in (
                "Example Association",
                "privacy@example.org",
                "Example Host",
                "Backup Co",
                "Mail Co",
                "2027-01-02",
                "17 jours",
                "Example legal basis",
                "Logs retained for 7 days",
            ):
                assert value in page
            assert "<table>" in page
            assert 'href="https://www.cnil.fr/fr/adresser-une-plainte"' in page
            assert 'href="https://example.org"' in page
            assert "Argon2id" in page
            english = (
                await client.get("/privacy", headers={"Accept-Language": "en"})
            ).text
            assert "Standalone installations" in english and "17 days" in english
            assert "Example Association" in english and "Backup Co" in english
            policy = policy_dir / "policy.md"
            policy.write_text(policy.read_text() + "\n\nTexte mis à jour.\n")
            (tmp_path / "config.ini").write_text("[site]\nname = Changed\n")
            reloaded = (await client.get("/privacy")).text
            assert "Texte mis à jour." in reloaded
            assert "Example Association" in reloaded

    asyncio.run(verify())


def test_unknown_values_conditionals_and_external_mode(
    policy_dir, tmp_path, monkeypatch
):
    app = make_app(tmp_path, monkeypatch, policy_dir, users="shared")

    async def verify():
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            page = (await client.get("/privacy")).text
            assert "À RENSEIGNER" in page
            assert "Particularités du mode autonome" not in page
            assert "sauvegardes sont conservées auprès" not in page
            assert "L’envoi de certains e-mails est assuré" not in page
            (policy_dir / "policy.en.md").unlink()
            fallback = (
                await client.get("/privacy", headers={"Accept-Language": "en"})
            ).text
            assert "English policy is unavailable" in fallback
            assert 'lang="fr"' in fallback

    asyncio.run(verify())


def test_config_is_neither_jinja_nor_markup(policy_dir, tmp_path, monkeypatch):
    payload = "<script>alert(1)</script> [click](javascript:alert(1)) {{ 7 * 7 }}"
    app = make_app(
        tmp_path,
        monkeypatch,
        policy_dir,
        extra=f"controller_name = {payload}\n"
        "supervisory_authority_url = javascript:alert(1)\n"
        'contact_email = x" onmouseover="alert(1)\n',
    )

    async def verify():
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.get("/privacy")
            assert response.status_code == 200
            assert "<script>alert(1)</script>" not in response.text
            assert "&lt;script&gt;alert(1)&lt;/script&gt;" in response.text
            assert 'href="javascript:' not in response.text
            assert 'onmouseover="alert(1)' not in response.text
            assert "{{ 7 * 7 }}" in response.text

    asyncio.run(verify())


def test_broken_policy_fails_explicitly(policy_dir, tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch, policy_dir)
    (policy_dir / "policy.md").write_text("{{ undefined_variable }}")

    async def verify():
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.get("/privacy")
            assert response.status_code == 503
            assert "undefined_variable" not in response.text

    asyncio.run(verify())


@pytest.mark.skipif(
    not __import__("os").getenv("QUIZ_PREPARATION_TEST_CHROME"),
    reason="Provide Chrome and Playwright for browser verification.",
)
def test_policy_in_browser(policy_dir, tmp_path, monkeypatch):
    import os
    import socket
    from threading import Thread

    import uvicorn

    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
    app = make_app(
        tmp_path,
        monkeypatch,
        policy_dir,
        extra="controller_name = Example Association\n"
        "contact_email = privacy@example.org\n",
    )
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        server = uvicorn.Server(
            uvicorn.Config(app, lifespan="off", log_level="error", ws="none")
        )
        thread = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    executable_path=os.environ["QUIZ_PREPARATION_TEST_CHROME"]
                )
                page = browser.new_page(locale="fr-FR")
                page.goto(f"http://127.0.0.1:{port}/privacy")
                assert (
                    page.get_by_role("heading", level=1).inner_text()
                    == "Cookies et politique de confidentialité"
                )
                assert page.locator(".site-policy table").count() == 1
                contact = page.get_by_role("link", name="privacy@example.org").first
                assert contact.get_attribute("href") == "mailto:privacy@example.org"
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= innerWidth"
                )
                browser.close()
        finally:
            server.should_exit = True
            thread.join(timeout=10)
