"use strict";

const byId = (id) => document.getElementById(id);
const menu = byId("navigation");

function openDialog(dialog) {
    const source = document.querySelector(`[data-open="${dialog.id}"]`);
    dialog.showModal();
    if (source?.hasAttribute("aria-expanded")) source.setAttribute("aria-expanded", "true");
}

for (const opener of document.querySelectorAll("[data-open]")) {
    opener.addEventListener("click", () => openDialog(byId(opener.dataset.open)));
}

for (const closer of document.querySelectorAll("[data-close], [data-close-menu]")) {
    closer.addEventListener("click", () => closer.closest("dialog").close());
}

menu.addEventListener("close", () => {
    document.querySelector('[data-open="navigation"]').setAttribute("aria-expanded", "false");
});

if (byId("session-preview")) {
    function showSessionPreview(message) {
        const previous = document.querySelector("dialog[open]");
        if (previous) previous.close();
        byId("session-preview-message").textContent = message;
        openDialog(byId("session-preview"));
    }

    byId("join-form").addEventListener("submit", (event) => {
        event.preventDefault();
        const code = byId("session-code").value.trim().toUpperCase();
        if (code) showSessionPreview(`Cet aperçu s’arrête avant l’entrée dans la session ${code}.`);
    });

    byId("host-form").addEventListener("submit", (event) => {
        event.preventDefault();
        showSessionPreview(`Cet aperçu s’arrête avant le lancement de « ${byId("ready-game").value} ».`);
    });
}

if (byId("game-search")) {
    const games = Array.from(document.querySelectorAll("[data-game]"));
    const normalize = (value) => value.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();

    byId("game-search").addEventListener("input", (event) => {
        const query = normalize(event.target.value.trim());
        for (const game of games) game.hidden = !normalize(game.dataset.game).includes(query);
        byId("no-games").hidden = games.some((game) => !game.hidden);
    });

    function followCreateLink() {
        const dialog = byId("create-game");
        if (location.hash === "#nouveau" && !dialog.open) openDialog(dialog);
    }

    window.addEventListener("hashchange", followCreateLink);
    byId("create-game").addEventListener("close", () => {
        if (location.hash === "#nouveau") history.replaceState(null, "", "jeux.html");
    });
    followCreateLink();
}

if (byId("stage-form")) {
    const examples = {
        cosmos: ["Le ciel et les planètes", [
            ["Accueil", "Slide", "# Le ciel et les planètes\n\nBienvenue ! Nous allons explorer le Système solaire."],
            ["Les planètes rocheuses", "Slide", "Découvrons Mercure, Vénus, la Terre et Mars."],
            ["La planète rouge", "QCM", "Quelle planète surnomme-t-on la planète rouge ?"],
            ["Les géantes gazeuses", "Slide", "Jupiter et Saturne sont des géantes gazeuses."],
            ["Les anneaux", "QCM", "Quelle planète est surtout connue pour ses anneaux ?"],
            ["Les lunes", "Slide", "Certaines planètes ont de nombreuses lunes."],
            ["Au-delà de Neptune", "Slide", "La ceinture de Kuiper s’étend au-delà de Neptune."],
            ["Dernière question", "QCM", "Combien de planètes compte le Système solaire ?"],
            ["Conclusion", "Slide", "Merci pour votre participation !"],
        ]],
        oiseaux: ["À la découverte des oiseaux", [
            ["Accueil", "Slide", "Quels oiseaux connais-tu ?"],
            ["Les oiseaux du jardin", "Slide", "Prenons le temps d’observer autour de nous."],
            ["Reconnaître un oiseau", "QCM", "Quel oiseau a la gorge orange ?"],
            ["Conclusion", "Slide", "Merci pour votre participation !"],
        ]],
        atelier: ["Atelier des idées", [
            ["Accueil", "Slide", "Bienvenue à l’atelier des idées."],
            ["À vos idées", "Formulaire", "Quelle idée aimerais-tu proposer ?"],
            ["Restitution", "Slide", ""],
        ]],
    };

    const query = new URLSearchParams(location.search);
    const requestedGame = query.get("jeu");
    const example = Object.hasOwn(examples, requestedGame) ? examples[requestedGame] : examples.cosmos;
    const newName = query.get("nom")?.trim();
    const [title, sampleSteps] = newName ? [newName, [["Accueil", "Slide", ""]]] : example;
    const steps = sampleSteps.map(([name, plugin, content]) => ({
        name, plugin, content, timer: plugin === "QCM", duration: "30", buffer: "0",
    }));
    let selected = 0;

    function displayTitle(value) {
        byId("game-title").textContent = value;
        byId("global-title").value = value;
        document.title = `${value} · Quiz-Engine`;
    }

    function buildStepLabel(control, stage, index) {
        const position = document.createElement("span");
        const label = document.createElement("span");
        const kind = document.createElement("small");
        position.textContent = `${index + 1}.`;
        label.className = "step-title";
        label.textContent = stage.name;
        kind.className = "step-kind";
        kind.textContent = stage.plugin;
        label.append(kind);
        control.append(position, label);
    }

    function displaySteps() {
        const list = byId("step-list");
        const previousScroll = list.scrollTop;
        list.replaceChildren();
        byId("overview-steps").replaceChildren();
        steps.forEach((stage, index) => {
            const item = document.createElement("li");
            const button = document.createElement("button");
            button.type = "button";
            if (index === selected) button.setAttribute("aria-current", "step");
            buildStepLabel(button, stage, index);
            button.addEventListener("click", () => selectStep(index, true));
            item.append(button);
            list.append(item);

            const overviewItem = document.createElement("li");
            const link = document.createElement("a");
            link.href = `#etape-${index + 1}`;
            buildStepLabel(link, stage, index);
            overviewItem.append(link);
            byId("overview-steps").append(overviewItem);
        });
        list.scrollTop = previousScroll;
    }

    function selectStep(index, restoreFocus = false) {
        selected = index;
        const stage = steps[index];
        byId("stage-title").value = stage.name;
        byId("stage-plugin").textContent = stage.plugin;
        byId("stage-content-label").textContent = stage.plugin === "Slide" ? "Contenu de la slide (Markdown)" : "Question";
        byId("stage-content").value = stage.content;
        byId("timer-enabled").checked = stage.timer;
        byId("timer-values").hidden = !stage.timer;
        byId("timer-duration").value = stage.duration;
        byId("timer-buffer").value = stage.buffer;
        byId("stage-message").textContent = "";
        displaySteps();
        if (restoreFocus) byId("step-list").querySelector('[aria-current="step"]').focus();
    }

    function displayView() {
        const overview = location.hash === "#vue-ensemble";
        byId("edition").hidden = overview;
        byId("vue-ensemble").hidden = !overview;
        const stepNumber = /^#etape-(\d+)$/.exec(location.hash);
        const index = stepNumber ? Number(stepNumber[1]) - 1 : -1;
        if (steps[index]) selectStep(index, true);
    }

    byId("timer-enabled").addEventListener("change", (event) => {
        byId("timer-values").hidden = !event.target.checked;
    });

    byId("stage-form").addEventListener("submit", (event) => {
        event.preventDefault();
        const name = byId("stage-title").value.trim();
        if (!name) return;
        Object.assign(steps[selected], {
            name,
            content: byId("stage-content").value,
            timer: byId("timer-enabled").checked,
            duration: byId("timer-duration").value,
            buffer: byId("timer-buffer").value,
        });
        displaySteps();
        byId("stage-message").textContent = "Étape mise à jour dans la maquette.";
    });

    byId("game-settings").addEventListener("submit", (event) => {
        event.preventDefault();
        const value = byId("global-title").value.trim();
        if (!value) return;
        displayTitle(value);
        byId("game-message").textContent = "Paramètres mis à jour dans la maquette.";
    });

    window.addEventListener("hashchange", displayView);
    displayTitle(title);
    selectStep(0);
    displayView();
}
