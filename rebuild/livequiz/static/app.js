import {demo} from "./demo.js";

const app = document.querySelector("#app");
const notice = document.querySelector("#notice");
const connection = document.querySelector("#connection");
const [, page, part] = location.pathname.split("/");
const preview = page === "demo";
const role = page === "host" || (preview && part === "host") ? "host" : "player";
const sessionCode = /^[a-z0-9]{6}$/i.test(part ?? "") ? part.toUpperCase() : "";
const api = "/api/v2/sessions";
const codeParam = new URLSearchParams(location.search).get("code")?.toUpperCase();
const escape = (value) => String(value).replace(/[&<>"']/g, (char) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[char]);

let state;
let online = true;
let busy = false;
let reconnectDelay = 500;
let terminal = false;

function message(text = "") {
  notice.textContent = text;
  notice.hidden = !text;
}

function status(text) {
  const wasOnline = online;
  connection.textContent = text;
  connection.hidden = !text;
  online = !text || text === "En direct";
  if (state && wasOnline !== online) render();
}

async function request(path, data) {
  const options = data === undefined ? {} : {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data),
  };
  let response;
  try {
    response = await fetch(path, options);
  } catch {
    throw new Error("Connexion indisponible. Réessaie.");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const error = new Error(typeof body.detail === "string" ? body.detail : "Vérifie les informations saisies.");
    error.status = response.status;
    throw error;
  }
  return response.json();
}

function home() {
  app.innerHTML = `
    <section class="panel stack hero">
      <p class="kicker">Culture générale</p>
      <h1>Une question.<br>Tout le monde joue.</h1>
      <p class="muted">Lance le QCM ou rejoins une partie avec le code de l’hôte.</p>
      <div class="actions">
        <button type="button" data-action="create">Créer une session</button>
        <a class="button secondary" href="/join">Rejoindre une partie</a>
      </div>
    </section>`;
}

function joinForm(code = "") {
  app.innerHTML = `
    <section class="panel stack narrow">
      <h1>Rejoindre</h1>
      <form class="stack" id="join">
        <label>Code de la partie
          <input name="code" class="code-input" value="${escape(code)}" minlength="6" maxlength="6"
                 pattern="[A-Za-z0-9]{6}" autocomplete="off" autocapitalize="characters" required>
        </label>
        <label>Pseudo
          <input name="name" maxlength="24" autocomplete="nickname" required>
        </label>
        <button>Entrer dans la partie</button>
      </form>
    </section>`;
}

function countLabel(count) {
  return `${count} ${count === 1 ? "joueur" : "joueurs"}`;
}

function lobby(s) {
  if (role === "player") {
    return `
      <section class="panel stack narrow">
        <h1>Tu es dans la partie.</h1>
        <p>Bonjour ${escape(s.name)} ! L’hôte va lancer le quiz.</p>
        <p class="muted">${countLabel(s.player_count)} · ${s.code}</p>
      </section>`;
  }
  const qrUrl = preview ? "/demo-qr" : `${api}/${s.code}/qr`;
  const joinUrl = preview ? "/demo/player?code=COSMOS" : `/join?code=${s.code}`;
  return `
    <section class="stack">
      <h1>Lobby</h1>
      <div class="grid">
        <div class="panel stack">
          <h2>Inviter les joueurs</h2>
          <div class="code">${s.code}</div>
          <img class="qr" src="${qrUrl}" alt="QR code pour rejoindre la partie">
          <a href="${joinUrl}" target="_blank" rel="noopener">Ouvrir le lien d’invitation</a>
        </div>
        <div class="panel stack">
          <h2>${countLabel(s.player_count)}</h2>
          ${s.players.length ? `<ul class="people">${s.players.map((name) => `<li>${escape(name)}</li>`).join("")}</ul>` :
            '<p class="muted">En attente des joueurs.</p>'}
          <button type="button" data-action="advance" ${online && !busy ? "" : "disabled"}>Lancer le quiz</button>
        </div>
      </div>
    </section>`;
}

function question(s) {
  const reveal = s.phase === "reveal";
  const host = role === "host";
  const options = s.question.choices.map((choice, index) => {
    const correct = reveal && s.correct === index;
    const selected = !host && s.selected === index;
    const enabled = !host && !reveal && s.selected === null && online && !busy;
    return `<button class="option${correct ? " correct" : ""}" type="button" data-action="answer"
      data-choice="${index}" aria-pressed="${selected}" ${enabled ? "" : "disabled"}>
      <span class="letter" aria-hidden="true">${"ABCD"[index]}</span>
      <span>${escape(choice)}${correct ? " ✓" : ""}</span>
      </button>`;
  }).join("");
  const feedback = reveal
    ? `<p class="feedback">Bonne réponse · ${escape(s.question.choices[s.correct])}</p>
       <p>${escape(s.explanation)}</p>`
    : !host && s.selected !== null ? '<p class="feedback" role="status">Réponse enregistrée.</p>' :
      !host && busy ? '<p class="muted" role="status">Envoi en cours…</p>' : "";
  const label = reveal ? (s.number === s.total ? "Afficher les résultats" : "Question suivante") : "Clôturer la question";
  return `
    <section class="stack panel ${host ? "" : "narrow"}">
      <p class="kicker">Question ${s.number} / ${s.total}</p>
      <h1>${escape(s.question.text)}</h1>
      <div class="options">${options}</div>
      ${feedback}
      ${host ? `<p class="muted">${s.answer_count} / ${s.player_count} réponses</p>
        <button type="button" data-action="advance" ${online && !busy ? "" : "disabled"}>${label}</button>`
        : reveal ? `<p class="score">Score · ${s.score} / ${s.total}</p>` : ""}
    </section>`;
}

function results(s) {
  return `
    <section class="stack panel ${role === "player" ? "narrow" : ""}">
      <h1>Résultats</h1>
      ${role === "host"
        ? (s.results.length ? `<ul class="results">${s.results.map(({name, score}) =>
            `<li><span>${escape(name)}</span><strong>${score} / ${s.total}</strong></li>`).join("")}</ul>`
          : '<p class="muted">La partie s’est terminée sans joueur.</p>')
        : `<p class="score">Ton score · ${s.score} / ${s.total}</p>`}
      <a class="button secondary" href="/">Retour à l’accueil</a>
    </section>`;
}

function render() {
  const focus = app.contains(document.activeElement) ? document.activeElement.dataset : {};
  if (state.phase === "join") {
    joinForm(codeParam === "COSMOS" ? "COSMOS" : "");
  } else {
    app.innerHTML = state.phase === "lobby" ? lobby(state)
      : state.phase === "finished" ? results(state) : question(state);
  }
  if (preview) {
    const actions = document.createElement("section");
    actions.className = "actions demo-controls";
    actions.setAttribute("aria-label", "Commandes du prototype");
    actions.innerHTML = `<button class="secondary" data-action="reset">Recommencer</button>
      ${state.phase !== "join" ? `<button class="secondary" data-action="connection">${online ? "Simuler une coupure" : "Rétablir la connexion"}</button>` : ""}
      ${role === "player" && !["join", "finished"].includes(state.phase)
        ? '<button class="secondary" data-action="advance">Simuler l’étape suivante</button>' : ""}`;
    app.append(actions);
  }
  if (focus.action) {
    Array.from(app.querySelectorAll("button[data-action]")).find((button) =>
      button.dataset.action === focus.action && button.dataset.choice === focus.choice
    )?.focus({preventScroll: true});
  }
}

function update(snapshot) {
  if (JSON.stringify(state) === JSON.stringify(snapshot)) return;
  state = snapshot;
  render();
}

const simulation = preview ? demo(role, update, status) : null;

function connect() {
  if (terminal) return;
  const url = new URL(`${api}/${sessionCode}/live?role=${role}`, location.href);
  url.protocol = location.protocol === "https:" ? "wss:" : "ws:";
  const socket = new WebSocket(url);
  socket.onmessage = ({data}) => {
    const event = JSON.parse(data);
    if (event.type !== "SESSION_STATE") return;
    update(event.payload);
    status("En direct");
    reconnectDelay = 500;
  };
  socket.onclose = async () => {
    if (terminal) return;
    status("Connexion perdue · Reconnexion en cours");
    try {
      update(await request(`${api}/${sessionCode}/state?role=${role}`));
    } catch (error) {
      if (error.status === 403 || error.status === 404) {
        showUnavailable(error);
        return;
      }
    }
    setTimeout(connect, reconnectDelay);
    reconnectDelay = Math.min(reconnectDelay * 2, 5000);
  };
}

function showUnavailable(error) {
  terminal = true;
  status("");
  app.innerHTML = `<section class="panel stack narrow">
    <h1>Session indisponible</h1>
    <p>${escape(error.message)}</p>
    <a class="button secondary" href="${role === "player" ? `/join?code=${sessionCode}` : "/"}">Revenir</a>
    </section>`;
}

async function startRoom() {
  try {
    update(await request(`${api}/${sessionCode}/state?role=${role}`));
  } catch (error) {
    if (error.status === 403 || error.status === 404) {
      showUnavailable(error);
      return;
    }
  }
  status("Connexion en cours");
  connect();
}

app.addEventListener("submit", async (event) => {
  if (event.target.id !== "join") return;
  event.preventDefault();
  const values = new FormData(event.target);
  const code = values.get("code").trim().toUpperCase();
  const name = values.get("name").trim();
  if (!name) {
    message("Saisis un pseudo.");
    return;
  }
  const button = event.target.querySelector("button");
  button.disabled = true;
  message();
  try {
    if (simulation) simulation.action("join", {code, name});
    else {
      await request(`${api}/${code}/join`, {name});
      location.assign(`/play/${code}`);
    }
  } catch (error) {
    message(error.message);
  } finally {
    button.disabled = false;
  }
});

app.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button || button.disabled || busy) return;
  const {action, choice} = button.dataset;
  message();
  if (simulation) {
    simulation.action(action, {choice: Number(choice)});
    return;
  }
  if (action === "create") {
    button.disabled = true;
    try {
      const session = await request(api, {});
      location.assign(`/host/${session.code}`);
    } catch (error) {
      button.disabled = false;
      message(error.message);
    }
    return;
  }
  const step = state.step;
  busy = true;
  render();
  try {
    await request(`${api}/${sessionCode}/${action}`, {
      step, ...(action === "answer" ? {choice: Number(choice)} : {}),
    });
  } catch (error) {
    message(error.message);
  } finally {
    busy = false;
    render();
  }
});

if (simulation) simulation.publish();
else if (page === "join") joinForm(codeParam && /^[A-Z0-9]{6}$/.test(codeParam) ? codeParam : "");
else if (sessionCode && ["host", "play"].includes(page)) startRoom();
else home();
