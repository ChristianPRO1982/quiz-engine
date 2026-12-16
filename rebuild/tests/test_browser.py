import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.browser


def test_prototype_on_phone(server, chromium):
    page = chromium.new_page(
        viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True
    )
    page.goto(f"{server}/demo/player")
    page.get_by_label("Code de la partie").fill("ERREUR")
    page.get_by_label("Pseudo").fill("Camille")
    page.get_by_role("button", name="Entrer dans la partie").click()
    expect(page.get_by_text("Code introuvable. Essaie COSMOS.")).to_be_visible()
    page.get_by_label("Code de la partie").fill("COSMOS")
    page.get_by_role("button", name="Entrer dans la partie").click()
    expect(page.get_by_text("Tu es dans la partie.")).to_be_visible()
    page.get_by_role("button", name="Simuler l’étape suivante").click()
    page.get_by_role("button", name="Simuler une coupure").click()
    expect(page.get_by_text("Connexion perdue", exact=False)).to_be_visible()
    expect(page.get_by_role("button", name="Jupiter")).to_be_disabled()
    page.get_by_role("button", name="Rétablir la connexion").click()
    page.get_by_role("button", name="Jupiter").click()
    expect(page.get_by_text("Réponse enregistrée.")).to_be_visible()
    page.get_by_role("button", name="Simuler l’étape suivante").click()
    expect(page.get_by_text("Bonne réponse", exact=False)).to_be_visible()
    page.get_by_role("button", name="Simuler l’étape suivante").click()
    expect(page.get_by_text("Ton score · 1 / 1")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")


def test_host_and_two_phone_viewports(server, chromium):
    host = chromium.new_page(viewport={"width": 1280, "height": 900})
    players = [
        chromium.new_page(
            viewport={"width": width, "height": 844}, is_mobile=True, has_touch=True
        )
        for width in (360, 414)
    ]
    host.goto(server)
    host.get_by_role("button", name="Créer une session").click()
    expect(host).to_have_url(re.compile(r"/host/[A-Z0-9]{6}$"))
    qr = host.get_by_alt_text("QR code pour rejoindre la partie")
    expect(qr).to_be_visible()
    assert qr.evaluate("(image) => image.decode().then(() => image.naturalWidth > 0)")
    invite = host.get_by_role("link", name="Ouvrir le lien d’invitation")
    for index, player in enumerate(players):
        player.goto(server + invite.get_attribute("href"))
        player.get_by_label("Pseudo").fill(f"Joueur {index}")
        player.get_by_role("button", name="Entrer dans la partie").click()
        expect(player.get_by_text("Tu es dans la partie.")).to_be_visible()
    expect(host.get_by_role("heading", name="2 joueurs")).to_be_visible()
    host.get_by_role("button", name="Lancer le quiz").click()
    players[0].get_by_role("button", name="Jupiter").click()
    expect(players[0].get_by_text("Réponse enregistrée.")).to_be_visible()
    players[0].reload()
    expect(players[0].get_by_text("Réponse enregistrée.")).to_be_visible()
    players[1].get_by_role("button", name="Mars").click()
    expect(host.get_by_text("2 / 2 réponses")).to_be_visible()
    for _ in range(2):
        host.get_by_role("button", name="Clôturer la question").click()
        host.get_by_role("button", name="Question suivante").click()
    host.get_by_role("button", name="Clôturer la question").click()
    host.get_by_role("button", name="Afficher les résultats").click()
    expect(players[0].get_by_text("Ton score · 1 / 3")).to_be_visible()
    expect(players[1].get_by_text("Ton score · 0 / 3")).to_be_visible()
    expect(host.get_by_text("Joueur 0")).to_be_visible()
