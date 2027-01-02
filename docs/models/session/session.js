"use strict";

for (const progress of document.querySelectorAll("[data-section-progress]")) {
    const current = progress.querySelector("[data-section-name]");
    if (document.body.classList.contains("player")) {
        const name = current.dataset.sectionName;
        const full = document.createElement("span");
        const short = document.createElement("span");
        full.className = "section-full-name";
        full.textContent = name;
        short.className = "section-short-name";
        short.textContent = Array.from(name).slice(0, 5).join("");
        short.setAttribute("aria-hidden", "true");
        current.replaceChildren(full, short);
    }
    window.setTimeout(() => {
        progress.classList.add("is-collapsing");
        window.setTimeout(() => progress.classList.add("is-collapsed"), 220);
    }, 1000);
}

const byId = (id) => document.getElementById(id);
let previousOpener = null;

function openDialog(dialog, opener) {
    const current = document.querySelector("dialog[open]");
    if (current) current.close();
    if (previousOpener?.hasAttribute("aria-expanded")) {
        previousOpener.setAttribute("aria-expanded", "false");
    }
    previousOpener = opener;
    if (opener?.hasAttribute("aria-expanded")) opener.setAttribute("aria-expanded", "true");
    dialog.showModal();
}

for (const opener of document.querySelectorAll("[data-open]")) {
    opener.addEventListener("click", () => openDialog(byId(opener.dataset.open), opener));
}
for (const dialog of document.querySelectorAll("dialog")) {
    dialog.addEventListener("close", () => {
        if (previousOpener?.hasAttribute("aria-expanded")) {
            previousOpener.setAttribute("aria-expanded", "false");
        }
    });
}
for (const closer of document.querySelectorAll("[data-close]")) {
    closer.addEventListener("click", () => closer.closest("dialog").close());
}

const lastNotification = byId("last-notification");
function notify(message) {
    if (!lastNotification) return;
    lastNotification.textContent = message;
    const item = document.createElement("li");
    item.textContent = message;
    byId("notification-list").prepend(item);
}

if (byId("contest")) {
    const contest = byId("contest");
    contest.addEventListener("click", () => {
        const active = contest.getAttribute("aria-pressed") !== "true";
        contest.setAttribute("aria-pressed", String(active));
        contest.textContent = active ? "Annuler" : "Contester";
        notify(active ? "Contestation signalée" : "Contestation annulée");
    });

    for (const answer of document.querySelectorAll(".player-answers button")) {
        answer.addEventListener("click", () => {
            for (const other of document.querySelectorAll(".player-answers button")) {
                other.setAttribute("aria-pressed", String(other === answer));
            }
            notify("Réponse prise en compte");
        });
    }

    const appearance = byId("appearance");
    try {
        appearance.value = localStorage.getItem("quiz-player-appearance") || "auto";
    } catch { appearance.value = "auto"; }
    function applyAppearance() {
        document.documentElement.dataset.playerAppearance = appearance.value;
    }
    applyAppearance();
    byId("player-settings").addEventListener("submit", (event) => {
        event.preventDefault();
        try { localStorage.setItem("quiz-player-appearance", appearance.value); } catch { /* Local preview */ }
        applyAppearance();
        byId("player-menu").close();
        notify("Paramètres enregistrés pour cet aperçu");
    });
}

if (byId("next-panel")) {
    byId("next-panel").addEventListener("click", () => {
        byId("control-feedback").textContent = "Dans cet aperçu, le panneau suivant n’est pas chargé.";
    });
    byId("confirm-skip").addEventListener("click", () => {
        byId("skip-stage").close();
        byId("control-feedback").textContent = "Dans cet aperçu, aucune étape n’est réellement passée.";
    });
}

if (byId("preview-menu-open")) {
    const opener = byId("preview-menu-open");
    const drawer = byId("navigation");
    const close = byId("preview-menu-close");
    const backdrop = byId("preview-menu-backdrop");
    const shell = document.querySelector(".site-shell");
    function toggleMenu(open) {
        document.documentElement.classList.toggle("site-nav-open", open);
        opener.setAttribute("aria-expanded", String(open));
        drawer.setAttribute("aria-hidden", String(!open));
        drawer.inert = !open;
        backdrop.hidden = !open;
        shell.inert = open;
        (open ? close : opener).focus();
    }
    opener.addEventListener("click", () => toggleMenu(true));
    close.addEventListener("click", () => toggleMenu(false));
    backdrop.addEventListener("click", () => toggleMenu(false));
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !drawer.inert) toggleMenu(false);
    });
}
