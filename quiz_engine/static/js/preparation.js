import { bindLogout, confirmAction, setConnection, showMessage } from "./site.js?v=editor-i18n";

const translations = JSON.parse(document.getElementById("translations").textContent);
const tr = (message) => translations[message] || message;
const formatMessage = (message, values) => tr(message).replace(/\{(\w+)\}/g, (_, key) => String(values[key] ?? ""));
const byId = (id) => document.getElementById(id);
const show = (id, visible) => {
  const section = byId(id);
  if (section) section.hidden = !visible;
};
const notify = (message) => { byId("notification").textContent = message; };
const engine = "/api/preparation";

const messages = {
  authentication_required: tr("Connecte-toi pour continuer."),
  database_unavailable: tr("La base de préparation est indisponible."),
  login_failed: tr("Connexion refusée. Vérifie ton identifiant et ton mot de passe."),
  password_change_required: tr("Indique le nouveau mot de passe à utiliser."),
  access_denied: tr("Cette action est indisponible ou le verrou a expiré."),
  not_found: tr("Cet élément est indisponible."),
  invalid_values: tr("Vérifie les informations du formulaire."),
  plugin_error: tr("Le plugin n’a pas pu décrire cette configuration."),
  transfer_review_required: tr("Vérifie et confirme la suppression définitive des droits concernés."),
  transfer_sharing_changed: tr("Les droits concernés ont changé. Le propriétaire doit renouveler la demande."),
  transfer_pending: tr("Une demande de transfert est déjà en attente pour ce jeu."),
  recovery_failed: tr("La réponse est incorrecte ou le compte est indisponible."),
};

async function api(path, method = "GET", data) {
  const response = await fetch(engine + path, {
    method,
    headers: { "Content-Type": "application/json", "X-Quiz-Request": "1" },
    body: data === undefined ? undefined : JSON.stringify(data),
  });
  const result = response.status === 204 ? null : await response.json();
  if (!response.ok) {
    const detail = result.detail;
    if (detail?.code === "locked") {
      const error = new Error(formatMessage("Ce jeu est verrouillé. Réessaie dans {seconds} s.", {seconds: detail.remaining}));
      error.status = 409;
      throw error;
    }
    const error = new Error(messages[detail] || tr("L’action a échoué."));
    error.status = response.status;
    throw error;
  }
  return result;
}

function handle(action) {
  return async (event) => {
    event?.preventDefault();
    notify("");
    try {
      await action();
    } catch (error) {
      notify(error.message);
    }
  };
}

function submit(id, action) {
  const form = byId(id);
  if (!form) return;
  form.addEventListener("submit", handle(async () => {
    const button = form.querySelector('button:not([type]), button[type="submit"]');
    button.disabled = true;
    try {
      await action(Object.fromEntries(new FormData(form)));
    } finally {
      button.disabled = false;
    }
  }));
}

function element(tag, label) {
  const node = document.createElement(tag);
  if (label !== undefined) node.textContent = label;
  return node;
}

function button(label, action) {
  const node = element("button", label);
  node.type = "button";
  node.addEventListener("click", handle(action));
  return node;
}

const hasLibrary = Boolean(byId("library"));
let libraryGroups = [];
let libraryConnected = false;
let libraryFilter = "all";
let libraryPage = 1;
let libraryRequest = 0;
let librarySearchTimer;
const librarySort = byId("game-sort");
try {
  if (librarySort && localStorage.getItem("qe-catalog-sort") === "title") librarySort.value = "title";
} catch {
  // Browser storage is optional.
}
let game;
let catalogue = [];
let editing;
let defining = false;
let fields = [];
let working = {};
let draft = false;
let settingsDraft = false;
let writeAccess = false;

const statuses = {
  valid: tr("✔️ Vérifié"), unavailable: tr("❌ Plugin indisponible ou dévalidé"),
  needs_attention: tr("⚠️ À vérifier"), pending: tr("⚠️ À vérifier"), invalid: tr("⚠️ À corriger"),
};
const gamePath = () => `/games/${game.id}`;
let lockUntil = 0;
let lastRenew = 0;
let acquiring = false;

function expectLock(seconds) {
  lockUntil = Date.now() + seconds * 1000;
  lastRenew = Date.now();
  show("reacquire-lock", false);
  reportLock();
}

function reportLock() {
  const remaining = Math.max(0, Math.ceil((lockUntil - Date.now()) / 1000));
  if (!remaining && lockUntil && writeAccess) {
    writeAccess = false;
    lockUntil = 0;
    for (const control of byId("fields").querySelectorAll("input, select, textarea")) control.disabled = true;
    for (const control of byId("settings").elements) control.disabled = true;
    byId("save-stage").disabled = true;
    show("reacquire-lock", Boolean(game?.can_edit));
    notify(tr("Le verrou a expiré. Reprends la modification pour sauvegarder."));
  }
  byId("edit-lock").textContent = remaining && writeAccess
    ? formatMessage("Verrou d’édition : {seconds} s avant expiration si tu restes inactif.", {seconds: remaining})
    : "";
}
if (hasLibrary) setInterval(reportLock, 1000);
for (const event of ["click", "input", "keydown", "scroll"]) {
  byId("editor")?.addEventListener(event, async () => {
    if (!game || !writeAccess || acquiring || Date.now() - lastRenew < 1000) return;
    acquiring = true;
    try {
      const result = await api(gamePath() + "/lock", "PATCH");
      expectLock(result.remaining);
    } catch (error) {
      notify(error.message);
    } finally {
      acquiring = false;
    }
  }, {capture: true, passive: true});
}
function pluginName(id) {
  return catalogue.find((plugin) => plugin.id === id)?.name || id;
}

async function loadLibrary() {
  game = null;
  draft = false;
  show("library", true);
  show("editor", false);
  renderLibraryFilters();
  await Promise.all([renderLibrary(), renderTransfers()]);
}

function renderLibraryFilters() {
  const filters = libraryConnected
    ? [["favorites", tr("Favoris")], ...libraryGroups.map((group) => [String(group.id), group.name])]
    : [];
  filters.push(["all", tr("Tous")]);
  byId("game-filters").replaceChildren(...filters.map(([filter, label]) => {
    const control = button(label, async () => {
      libraryFilter = filter;
      libraryPage = 1;
      for (const candidate of byId("game-filters").children) {
        candidate.setAttribute("aria-pressed", String(candidate === control));
      }
      await renderLibrary();
    });
    control.setAttribute("aria-pressed", String(filter === libraryFilter));
    return control;
  }));
}

async function renderLibrary() {
  const request = ++libraryRequest;
  const isGroup = !["all", "favorites"].includes(libraryFilter);
  const params = new URLSearchParams({
    query: byId("game-search").value.trim(),
    scope: isGroup ? "group" : libraryFilter,
    sort: librarySort.value,
    page: libraryPage,
  });
  if (isGroup) params.set("group_id", libraryFilter);
  let result;
  try {
    result = await api("/catalog?" + params);
  } catch (error) {
    if (request === libraryRequest) throw error;
    return;
  }
  if (request !== libraryRequest || byId("library").hidden) return;
  if (!result.items.length && libraryPage > 1) {
    libraryPage -= 1;
    return renderLibrary();
  }
  byId("games").replaceChildren(...result.items.map((item) => {
    const row = element("li");
    const content = element("div");
    content.append(item.can_open ? button(item.title, () => openGame(item.id)) : element("strong", item.title));
    if (item.description) content.append(element("p", item.description));
    row.append(content);
    const actions = element("div");
    actions.classList.add("prep-actions");
    actions.append(element("span", `♥ ${item.like_count}`));
    if (libraryConnected) {
      const favorite = button(item.favorite ? "★" : "☆", async () => {
        favorite.disabled = true;
        try {
          await api(`/games/${item.id}/favorite?enabled=${!item.favorite}`, "PUT");
          await renderLibrary();
        } finally {
          favorite.disabled = false;
        }
      });
      favorite.setAttribute("aria-label", `${tr("Favori")} · ${item.title}`);
      favorite.setAttribute("aria-pressed", String(item.favorite));
      actions.append(favorite);
    }
    row.append(actions);
    return row;
  }));
  show("games-empty", !result.items.length);
  show("games-pagination", libraryPage > 1 || result.has_next);
  byId("games-page").textContent = `${tr("Page")} ${libraryPage}`;
  byId("games-previous").disabled = libraryPage === 1;
  byId("games-next").disabled = !result.has_next;
}

byId("game-search")?.addEventListener("input", () => {
  clearTimeout(librarySearchTimer);
  ++libraryRequest;
  libraryPage = 1;
  librarySearchTimer = setTimeout(handle(renderLibrary), 200);
});
librarySort?.addEventListener("change", handle(async () => {
  try {
    localStorage.setItem("qe-catalog-sort", librarySort.value);
  } catch {
    // The sort still applies on this page.
  }
  libraryPage = 1;
  await renderLibrary();
}));
for (const [id, delta] of [["games-previous", -1], ["games-next", 1]]) {
  byId(id)?.addEventListener("click", handle(async () => {
    libraryPage += delta;
    await renderLibrary();
  }));
}

async function loadCatalogue(moderator) {
  catalogue = await api("/plugins");
  show("moderation", moderator);
  if (moderator && byId("moderation-plugins")) {
    byId("moderation-plugins").replaceChildren(...catalogue.map((plugin) => {
      const row = element("li", `${plugin.name} `);
      if (plugin.available) row.append(button(plugin.validated ? tr("Dévalider") : tr("Valider"), async () => {
        await api(`/plugins/${plugin.id}/validation?validated=${!plugin.validated}`, "PUT");
        await loadCatalogue(true);
        await loadModerationIndicators();
        if (game) await renderGame();
      }));
      return row;
    }));
  }
}

async function start() {
  let profile;
  try {
    profile = await api("/me");
  } catch (error) {
    setConnection(false);
    show("anonymous", true);
    show("groups-sign-in", true);
    show("connected", false);
    show("moderation", false);
    libraryConnected = false;
    libraryGroups = [];
    libraryFilter = "all";
    libraryPage = 1;
    show("create-game-open", false);
    if (error.status !== 401) throw error;
    if (hasLibrary) await loadLibrary();
    return;
  }
  setConnection(true);
  libraryConnected = true;
  libraryFilter = "favorites";
  libraryPage = 1;
  show("create-game-open", true);
  show("anonymous", false);
  show("connected", true);
  show("groups-sign-in", false);
  if (hasLibrary) {
    await loadCatalogue(false);
    await loadGroups();
    await loadLibrary();
  } else if (byId("group-list")) {
    await loadGroups();
  } else if (profile.moderator && byId("moderation")) {
    await Promise.all([loadCatalogue(true), loadRecoveryQueue(), loadModerationIndicators()]);
  }
}

const login = byId("login");
let temporaryAvailable = false;
function showPasswordMode(temporary) {
  login.elements.temporary.checked = temporary;
  show("replacement", temporary);
  login.elements.new_password.required = temporary;
  show("temporary-instructions", temporary);
  show("current-password-instructions", temporaryAvailable && !temporary);
  show("use-current-password", temporaryAvailable && temporary);
}
function resetLogin() {
  login.reset();
  temporaryAvailable = false;
  login.elements.identifier.readOnly = false;
  show("password-step", false);
  show("identify", true);
  showPasswordMode(false);
}
byId("identify")?.addEventListener("click", handle(async () => {
  if (!login.elements.identifier.reportValidity()) return;
  const state = await api("/account-lookup", "POST", {identifier: login.elements.identifier.value});
  if (state.blocked) {
    notify(tr("Ce compte est bloqué. Demande de l’aide dans la rubrique Mot de passe oublié."));
    return;
  }
  login.elements.identifier.readOnly = true;
  temporaryAvailable = state.temporary;
  showPasswordMode(state.temporary);
  show("password-step", true);
  show("identify", false);
  login.elements.password.focus();
  if (state.temporary) notify(tr("Un mot de passe provisoire est attendu. Utilise le lien pour saisir ton mot de passe actuel."));
}));
byId("change-identifier")?.addEventListener("click", resetLogin);
byId("use-current-password")?.addEventListener("click", () => showPasswordMode(false));
submit("login", async (values) => {
  try {
    await api("/login", "POST", {
      ...values, temporary: login.elements.temporary.checked,
      new_password: values.new_password || null,
    });
  } catch (error) {
    if (temporaryAvailable && !login.elements.temporary.checked) showPasswordMode(true);
    throw error;
  }
  resetLogin();
  await start();
});
submit("registration", async (values) => {
  const question = byId("registration").elements.question_id;
  if (!await confirmAction(`${tr("Confirmer cette question secrète ?")}\n${question.selectedOptions[0].textContent}`)) return;
  await api("/accounts", "POST", {
    ...values, question_id: Number(values.question_id),
    confirmed_question_id: Number(values.question_id),
  });
  byId("registration").reset();
  notify(tr("Compte créé. Tu peux te connecter."));
});
bindLogout(handle(async () => {
  if (!(await leaveGame())) return;
  await api("/logout", "POST");
  await start();
}));
const createGameDialog = byId("create-game-dialog");
function updateCreationVisibility() {
  const form = byId("creation");
  const owner = libraryGroups.find((group) => group.id === Number(form.elements.owner_group_id.value));
  const visibility = form.elements.is_public;
  visibility.disabled = owner ? !owner.administer : false;
  if (visibility.disabled) visibility.value = "true";
}
byId("game-owner")?.addEventListener("change", updateCreationVisibility);
byId("create-game-open")?.addEventListener("click", () => {
  byId("create-game-error").textContent = "";
  updateCreationVisibility();
  createGameDialog.showModal();
});
for (const id of ["create-game-close", "create-game-cancel"]) {
  byId(id)?.addEventListener("click", () => createGameDialog.close());
}
submit("creation", async (values) => {
  let created;
  try {
    created = await api("/games", "POST", {
      title: values.title,
      owner_group_id: values.owner_group_id ? Number(values.owner_group_id) : null,
      is_public: values.is_public !== "false",
    });
  } catch (error) {
    byId("create-game-error").textContent = error.message;
    return;
  }
  byId("creation").reset();
  createGameDialog.close();
  await openGame(created.id);
});

async function openGame(id) {
  game = await api(`/games/${id}`);
  writeAccess = false;
  lockUntil = 0;
  show("reacquire-lock", false);
  if (game.can_edit) {
    try {
      const lock = await api(gamePath() + "/lock", "POST");
      writeAccess = true;
      expectLock(lock.remaining);
    } catch (error) {
      if (![403, 409].includes(error.status)) throw error;
      notify(error.message);
      show("reacquire-lock", true);
    }
  }
  show("library", false);
  show("connected", true);
  show("editor", true);
  show("stage-form", false);
  show("game-overview", true);
  draft = false;
  await renderGame();
}

byId("reacquire-lock")?.addEventListener("click", handle(async () => {
  if (!game || !game.can_edit || acquiring) return;
  acquiring = true;
  try {
    const lock = await api(gamePath() + "/lock", "POST");
    writeAccess = true;
    expectLock(lock.remaining);
    for (const control of byId("fields").querySelectorAll("input, select, textarea")) control.disabled = false;
    byId("save-stage").disabled = false;
    await renderGame();
    notify(tr("Modification reprise. Vérifie les changements avant de sauvegarder."));
  } finally {
    acquiring = false;
  }
}));

async function renderGame() {
  game = await api(gamePath());
  byId("game-title").textContent = game.title;
  byId("game-proprietor").querySelector("span").textContent = game.owner_name ?? "";
  show("game-proprietor", Boolean(game.owner_name));
  writeAccess = writeAccess && game.can_edit;
  show("settings-panel", true);
  for (const control of byId("settings").elements) control.disabled = !writeAccess;
  show("autosave-setting", writeAccess);
  show("save-stage", writeAccess);
  byId("save-stage").disabled = !writeAccess;
  byId("game-access").textContent = [
    game.is_public ? tr("Public") : tr("Privé"),
    game.editorially_validated ? tr("Jeu validé") : tr("Jeu non validé"),
    ...(!writeAccess ? [tr("Lecture seule")] : []),
  ].join(" · ");
  await renderSharing();
  if (!settingsDraft) {
    const labels = new Set([...game.session_labels, game.settings.session_label]);
    byId("settings").elements.session_label.replaceChildren(...Array.from(labels, (label) => {
      const option = element("option", label);
      option.value = label;
      return option;
    }));
    populateForm("settings", game.settings);
  }
  byId("game-status").textContent = game.stages.length ? statuses[game.state] : tr("Aucune étape");
  const available = catalogue.filter((plugin) => plugin.validated && plugin.available);
  const inactive = catalogue.filter((plugin) => !plugin.validated || !plugin.available);
  byId("add-stage").elements.plugin_id.replaceChildren(
    ...[...available, ...inactive].map((plugin) => {
      const enabled = plugin.validated && plugin.available;
      const option = element("option", enabled ? plugin.name : `❌ ${plugin.name}`);
      option.value = plugin.id;
      option.disabled = !enabled;
      return option;
    }),
  );
  byId("add-stage").querySelector("button").disabled = available.length === 0;
  show("add-stage", writeAccess && catalogue.length > 0);
  show("empty-catalog", writeAccess && !available.length);
  const list = byId("stage-list");
  function stageRow(stage, index) {
    const plugin = catalogue.find((entry) => entry.id === stage.plugin_id);
    const misplacedFinal = game.misplaced_final_stages.includes(stage.id);
    const status = !stage.plugin_ready ? "unavailable" : misplacedFinal ? "invalid" : stage.state;
    const label = `${stage.plugin_name || pluginName(stage.plugin_id)} — ${statuses[status] || statuses.unavailable}`;
    const row = element("li");
    row.dataset.stageId = stage.id;
    if (editing?.id && editing.id === stage.id && !byId("stage-form").hidden) row.setAttribute("aria-current", "step");
    if (writeAccess) row.append(element("span", label));
    else row.append(button(label, () => editStage(stage)));
    row.dataset.state = status;
    const errors = element("ul");
    if (misplacedFinal) errors.append(element("li", tr("La restitution finale doit être la dernière étape.")));
    for (const issue of stage.issues) errors.append(element("li", issue.message));
    row.append(errors);
    if (writeAccess) {
      const actions = element("div");
      actions.className = "stage-actions";
      if (plugin?.available) actions.append(button(tr("Modifier"), () => editStage(stage)));
      if (index > 0) actions.append(button(tr("Monter"), () => moveStage(index, -1)));
      if (index + 1 < game.stages.length) actions.append(button(tr("Descendre"), () => moveStage(index, 1)));
      actions.append(button(tr("Supprimer"), async () => {
        if (!await confirmAction(tr("Supprimer cette étape ?"))) return;
        await api(`${gamePath()}/stages/${stage.id}`, "DELETE");
        if (editing?.id === stage.id) {
          show("stage-form", false);
          draft = false;
        }
        await renderGame();
      }));
      row.append(actions);
    }
    return row;
  }
  list.replaceChildren(...game.stages.map(stageRow));
  byId("overview-stages").replaceChildren(...game.stages.map(stageRow));
}

async function moveStage(index, by) {
  const order = game.stages.map((stage) => stage.id);
  [order[index], order[index + by]] = [order[index + by], order[index]];
  await api(gamePath() + "/stage-order", "PUT", order);
  await renderGame();
}
async function leaveGame() {
  if (saving) return false;
  if ((draft || settingsDraft) && !await confirmAction(tr("Quitter cette étape sans sauvegarder les modifications ?"))) return false;
  if (game && writeAccess) {
    try {
      await api(gamePath() + "/lock", "DELETE");
    } catch (error) {
      if (![403, 404].includes(error.status)) throw error;
    }
  }
  clearTimeout(autoTimer);
  draft = settingsDraft = false;
  return true;
}
byId("back")?.addEventListener("click", handle(async () => {
  if (await leaveGame()) await loadLibrary();
}));
byId("show-overview")?.addEventListener("click", handle(async () => {
  if (saving || defining) return;
  if (draft && !await confirmAction(tr("Abandonner les modifications de cette étape ?"))) return;
  clearTimeout(autoTimer);
  draft = false;
  show("stage-form", false);
  show("game-overview", true);
  document.querySelectorAll("#stage-list [aria-current]").forEach((row) => row.removeAttribute("aria-current"));
  byId("overview-title").focus();
}));
window.addEventListener("beforeunload", (event) => {
  if (draft || settingsDraft || saving) event.preventDefault();
});

async function refreshFields() {
  if (defining) return;
  defining = true;
  try {
    const description = await api(gamePath() + "/plugins/describe", "POST", {
      plugin_id: editing.plugin_id, values: working,
    });
    fields = description.fields;
    working = description.values;
    byId("fields").replaceChildren(...fields.map((field) => {
      const label = element(field.type === "canonical" && field.option === "timer" ? "fieldset" : "label");
      if (label.tagName === "FIELDSET") label.append(element("legend", field.label));
      else label.textContent = field.label + (field.required ? " *" : "");
      label.hidden = description.hidden.includes(field.id);
      if (field.type === "canonical" && field.option === "timer") {
        const timer = working[field.id] || { enabled: false, buffer_seconds: 0 };
        const toggle = element("input");
        toggle.type = "checkbox";
        toggle.id = `stage-field-${field.id}`;
        toggle.checked = timer.enabled;
        const duration = element("input");
        duration.type = "number";
        duration.min = "1";
        duration.value = timer.duration_seconds ?? "";
        duration.setAttribute("aria-label", tr("Durée du chronomètre en secondes"));
        const buffer = element("input");
        buffer.type = "number";
        buffer.min = "0";
        buffer.value = timer.buffer_seconds ?? 0;
        buffer.setAttribute("aria-label", tr("Délai tampon en secondes"));
        duration.hidden = buffer.hidden = !toggle.checked;
        const update = () => {
          duration.hidden = buffer.hidden = !toggle.checked;
          working[field.id] = {
            enabled: toggle.checked, buffer_seconds: Number(buffer.value),
            duration_seconds: duration.value ? Number(duration.value) : null,
          };
          markDraft();
        };
        toggle.addEventListener("change", update);
        duration.addEventListener("input", update);
        buffer.addEventListener("input", update);
        const toggleLabel = element("label", tr("Activer le chronomètre"));
        toggleLabel.append(toggle);
        label.append(toggleLabel, duration, buffer);
        return label;
      }
      const input = element(field.type === "markdown" ? "textarea" : field.type === "select" ? "select" : "input");
      if (input.tagName === "SELECT") {
        for (const value of ["", ...(field.choices || [])]) {
          const option = element("option", field.choice_labels?.[value] ?? value);
          option.value = value;
          input.append(option);
        }
      } else if (input.tagName === "INPUT") {
        input.type = field.type === "checkbox" || ["contest", "final_results"].includes(field.option) ? "checkbox" : field.type === "integer" ? "number" : "text";
        if (field.type === "text") input.maxLength = 300;
      }
      input.id = `stage-field-${field.id}`;
      input.value = working[field.id] ?? "";
      input.checked = working[field.id] === true;
      if (field.placeholder) input.placeholder = field.placeholder;
      input.addEventListener("input", () => {
        if (input.type === "number" && input.value === "") delete working[field.id];
        else working[field.id] = input.type === "number" ? Number(input.value) : input.type === "checkbox" ? input.checked : input.value;
        markDraft();
      });
      if (fields.some((candidate) => candidate.visible_if?.field_id === field.id)) {
        input.addEventListener("change", handle(refreshFields));
      }
      label.append(input);
      return label;
    }));
    for (const control of byId("fields").querySelectorAll("input, select, textarea")) {
      control.disabled = !writeAccess;
    }
  } finally {
    defining = false;
  }
}

async function editStage(stage) {
  if (saving || defining) return;
  if (draft && !await confirmAction(tr("Abandonner les modifications de cette étape ?"))) return;
  editing = stage;
  working = { ...stage.values };
  draft = false;
  try {
    await refreshFields();
  } catch (error) {
    if (writeAccess || error.status !== 404) throw error;
    const savedValues = element("pre", JSON.stringify(stage.values, null, 2));
    byId("fields").replaceChildren(savedValues);
  }
  show("stage-form", true);
  show("game-overview", false);
  for (const row of byId("stage-list").children) {
    if (stage.id && row.dataset.stageId === stage.id) row.setAttribute("aria-current", "step");
    else row.removeAttribute("aria-current");
  }
  byId("stage-heading").focus();
  renderFieldErrors();
}
submit("add-stage", ({plugin_id}) => editStage({ plugin_id, values: {} }));
async function saveEditedStage() {
  if (!writeAccess || defining || saving) return;
  clearTimeout(autoTimer);
  saving = true;
  const inputs = byId("fields");
  inputs.inert = true;
  try {
    const path = gamePath() + "/stages" + (editing.id ? `/${editing.id}` : "");
    const saved = await api(path, editing.id ? "PUT" : "POST", {
      plugin_id: editing.plugin_id, values: working,
    });
    editing = saved;
    working = saved.values;
    draft = false;
    renderFieldErrors();
    await renderGame();
    notify(saved.issues.length ? tr("Étape sauvegardée. Consulte les erreurs de l’étape.") : tr("Étape sauvegardée."));
  } finally {
    saving = false;
    inputs.inert = false;
  }
}
submit("stage-form", saveEditedStage);

function renderFieldErrors() {
  const issues = editing?.issues || [];
  for (const input of byId("fields").querySelectorAll("input, select, textarea")) {
    input.removeAttribute("aria-invalid");
    input.removeAttribute("aria-describedby");
  }
  byId("field-errors").replaceChildren(...issues.map((issue, index) => {
    const row = element("li");
    row.id = `stage-issue-${index}`;
    const id = `stage-field-${issue.field_id}`;
    if (issue.field_id && byId(id)) {
      const input = byId(id);
      input.setAttribute("aria-invalid", "true");
      input.setAttribute("aria-describedby", [input.getAttribute("aria-describedby"), row.id].filter(Boolean).join(" "));
      const anchor = element("a", issue.message);
      anchor.href = `#${id}`;
      row.append(anchor);
    } else row.textContent = issue.message;
    return row;
  }));
  show("field-errors", issues.length > 0);
}

let autoTimer;
let saving = false;
if (hasLibrary) byId("autosave").checked = localStorage.getItem("qe-autosave") === "true";
byId("autosave")?.addEventListener("change", () => {
  localStorage.setItem("qe-autosave", byId("autosave").checked);
  if (draft) markDraft();
});
function markDraft() {
  draft = true;
  notify(tr("Modifications non sauvegardées."));
  clearTimeout(autoTimer);
  if (byId("autosave").checked) autoTimer = setTimeout(handle(saveEditedStage), 800);
}

let recoveryIdentifier;
submit("recovery-lookup", async ({identifier}) => {
  show("recovery", false);
  const state = await api("/account-lookup", "POST", {identifier});
  if (!state.question_id) {
    notify(tr("La récupération par question secrète est indisponible. Tu peux demander de l’aide."));
    return;
  }
  recoveryIdentifier = identifier;
  const questions = byId("registration").elements.question_id;
  byId("recovery-question").textContent = questions.options[state.question_id - 1].textContent;
  show("recovery", true);
});
byId("request-help")?.addEventListener("click", handle(async () => {
  const {identifier} = byId("recovery-lookup").elements;
  if (!identifier.reportValidity()) return;
  await api("/recovery-request", "POST", {identifier: identifier.value});
  notify(tr("La demande a été transmise si ce compte est disponible."));
}));
submit("recovery", async (values) => {
  await api("/recover", "POST", {...values, identifier: recoveryIdentifier});
  byId("recovery").reset();
  show("recovery", false);
  notify(tr("Mot de passe modifié. Tu peux te connecter."));
});

function populateForm(id, values) {
  const form = byId(id);
  for (const [key, value] of Object.entries(values)) {
    const field = form.elements.namedItem(key);
    if (!field) continue;
    if (field.type === "checkbox") field.checked = Boolean(value);
    else field.value = value ?? "";
  }
}

byId("profile-panel")?.addEventListener("toggle", handle(async () => {
  if (!byId("profile-panel").open) return;
  const controls = Array.from(byId("profile").elements);
  controls.forEach((control) => { control.disabled = true; });
  try {
    populateForm("profile", await api("/profile"));
  } finally {
    controls.forEach((control) => { control.disabled = false; });
  }
}));
submit("profile", async (data) => {
  await api("/profile", "PUT", data);
  await start();
  notify(tr("Profil enregistré."));
});
submit("secret-question", async (data) => {
  await api("/profile/secret", "PUT", {...data, question_id: Number(data.question_id)});
  byId("secret-question").reset();
  notify(tr("Question secrète modifiée."));
});
submit("delete-account", async (data) => {
  if (!await confirmAction(tr("Supprimer définitivement ton compte et tous les jeux qui t’appartiennent ?"))) return;
  if (!(await leaveGame())) return;
  await api("/profile", "DELETE", data);
  byId("delete-account").reset();
  await start();
});

byId("settings")?.addEventListener("input", () => { settingsDraft = true; });
submit("settings", async (data) => {
  await api(gamePath(), "PATCH", {
    ...data, allow_result_retention: data.allow_result_retention === "on",
    allow_result_email: data.allow_result_email === "on",
  });
  settingsDraft = false;
  await renderGame();
  notify(tr("Réglages enregistrés."));
});
async function updateIndividualShare(username, permission) {
  const enabled = permission !== "none";
  const params = new URLSearchParams({enabled, permission: enabled ? permission : "read"});
  await api(gamePath() + "/contributors?" + params, "PUT", {username});
}

async function updateGroupShare(name, permission) {
  await api(gamePath() + "/group-sharing", "PUT", {name, permission});
}

async function renderSharing() {
  const canManage = game.owner || game.can_share_individually;
  show("contributors-panel", canManage);
  if (!canManage) return;
  const collective = game.owner_group_id !== null;
  show("game-governance", game.owner);
  show("contributors", game.can_share_individually);
  show("group-access", game.owner && collective);
  show("game-transfer-person", game.owner);
  show("delete-game", game.owner);
  show("game-transfer-group", game.owner);
  byId("game-governance").elements.is_public.value = String(game.is_public);
  byId("game-governance").elements.editorially_validated.checked = game.editorially_validated;
  const shares = await api(gamePath() + "/sharing");
  const rows = [
    ...shares.people.map(({username, permission}) => ({
      name: username, permission, active: !collective, revoke: updateIndividualShare,
    })),
    ...shares.groups.map(({name, permission}) => ({
      name, permission, active: collective, revoke: updateGroupShare,
    })),
  ];
  byId("existing-shares").replaceChildren(...rows.map(({name, permission, active, revoke}) => {
    const right = active ? tr(permission === "read" ? "Lecture seule" : "Modification") : tr("Partage inactif");
    const row = element("li", `${name} · ${right} `);
    row.append(button(tr("Retirer le droit"), async () => {
      await revoke(name, "none");
      await renderSharing();
    }));
    return row;
  }));
}

submit("contributors", async ({username, permission}) => {
  await updateIndividualShare(username, permission);
  await renderSharing();
  notify(tr("Droits mis à jour."));
});
submit("group-access", async ({name, permission}) => {
  await updateGroupShare(name, permission);
  await renderSharing();
  notify(tr("Droit du groupe mis à jour."));
});
submit("game-governance", async (values) => {
  const choices = {
    is_public: values.is_public === "true",
    editorially_validated: values.editorially_validated === "on",
  };
  const changes = Object.fromEntries(Object.entries(choices).filter(([key, value]) => game[key] !== value));
  if (Object.keys(changes).length) await api(gamePath() + "/governance", "PATCH", changes);
  await renderGame();
  notify(tr("Droits mis à jour."));
});
async function transferGame(target) {
  if (draft || settingsDraft || saving) {
    notify(tr("Sauvegarde l’étape en cours avant de transférer ce jeu."));
    return;
  }
  const path = gamePath() + "/transfer";
  const impact = await api(path + "/preview", "POST", target);
  const message = [tr("Les droits liés à la propriété prennent fin à l’acceptation du transfert.")];
  if (impact.shares.length) {
    message.push(tr("Les droits suivants seront supprimés définitivement à l’acceptation :"));
    for (const share of impact.shares) {
      const kind = tr(share.kind === "person" ? "Personne" : "Groupe");
      const permission = tr(share.permission === "read" ? "Lecture seule" : "Modification");
      message.push(`• ${kind} · ${share.name} · ${permission}`);
    }
  }
  if (!await confirmAction(message.join("\n"), tr("Demander le transfert"))) return;
  await api(path, "POST", {...target, confirmed_impact: impact});
  if (!(await leaveGame())) return;
  await loadLibrary();
  notify(tr("Demande de transfert envoyée."));
}
submit("game-transfer-person", ({username}) => transferGame({username}));
submit("game-transfer-group", ({group_name}) => transferGame({group_name}));

async function renderTransfers() {
  const transfers = libraryConnected ? await api("/transfers") : [];
  show("pending-transfers", transfers.length > 0);
  byId("transfer-list").replaceChildren(...transfers.map((transfer) => {
    const row = element("li", `${transfer.title} → ${transfer.recipient} `);
    const path = `/games/${transfer.game_id}/transfer/${transfer.id}`;
    if (transfer.can_accept) row.append(button(tr("Accepter le transfert"), async () => {
      const message = [tr("Accepter définitivement la propriété de ce jeu ?")];
      if (transfer.shares_to_remove) {
        message.push(`${tr("Droits de partage supprimés définitivement à l’acceptation :")} ${transfer.shares_to_remove}`);
      }
      if (!await confirmAction(message.join("\n"))) return;
      await api(path + "/accept?confirm_removals=true", "POST");
      await loadLibrary();
      notify(tr("Propriété transférée."));
    }));
    if (transfer.can_cancel) row.append(button(tr("Annuler la demande"), async () => {
      await api(path, "DELETE");
      await renderTransfers();
    }));
    return row;
  }));
}
byId("delete-game")?.addEventListener("click", handle(async () => {
  if (saving || !await confirmAction(tr("Supprimer définitivement ce jeu et toutes ses sessions ?"))) return;
  await api(gamePath(), "DELETE");
  settingsDraft = false;
  await loadLibrary();
}));

async function loadGroups() {
  const groups = await api("/groups");
  libraryGroups = groups;
  const ownerOptions = [{id: "", name: tr("Mon compte")}, ...groups];
  byId("game-owner")?.replaceChildren(...ownerOptions.map((owner) => new Option(owner.name, owner.id)));
  byId("group-list")?.replaceChildren(...groups.map((group) => element("li", group.name)));
  if (byId("group-members")) {
    const managedGroups = groups.filter(({administer}) => administer);
    byId("group-members").elements.group.replaceChildren(...managedGroups.map((group) => {
      const option = element("option", group.name);
      option.value = group.id;
      return option;
    }));
    show("group-members", managedGroups.length > 0);
  }
}
submit("groups", async (data) => {
  await api("/groups", "POST", data);
  byId("groups").reset();
  await loadGroups();
  notify(tr("Groupe créé."));
});
submit("group-members", async ({group, username, action}) => {
  const params = new URLSearchParams({enabled: action !== "revoke"});
  if (action.endsWith("administer")) params.set("administer", action === "administer");
  await api(`/groups/${group}/members?` + params, "PUT", {username});
  notify(tr("Membres du groupe mis à jour."));
});

async function loadModerationIndicators() {
  const values = await api("/moderation/indicators");
  const numberFormat = new Intl.NumberFormat(document.documentElement.lang);
  for (const indicator of document.querySelectorAll("[data-moderation-indicator]")) {
    indicator.textContent = numberFormat.format(values[indicator.dataset.moderationIndicator]);
  }
}

async function loadRecoveryQueue() {
  const queue = await api("/moderation/recovery");
  byId("moderation-recovery").replaceChildren(...queue.map((account) => {
    const row = element("li", `${account.username} — ${account.first_name} ${account.last_name} `);
    const reason = account.reason === "password" ? tr("Échecs de connexion") : account.reason === "answer" ? tr("Échecs de récupération") : tr("Compte bloqué");
    if (account.blocked_at && account.deletion_deadline) {
      const start = Date.parse(account.blocked_at);
      const duration = account.blocked_retention_days * 86400000;
      const deadline = Date.parse(account.deletion_deadline);
      const progress = element("progress");
      progress.max = duration;
      progress.value = Math.max(0, Math.min(duration, Date.now() - start));
      const remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 86400000));
      progress.setAttribute("aria-label", tr("Temps écoulé depuis le blocage"));
      row.append(element("p", formatMessage("{reason} · échéance {date} · {days} j", {reason, date: new Date(deadline).toLocaleDateString(), days: remaining})), progress);
    } else if (account.blocked_at) {
      row.append(element("p", reason));
    }
    if (account.email) row.append(button(tr("Voir l’e-mail"), () => showMessage(tr("Adresse e-mail"), account.email)));
    for (const temporary of [false, true]) {
      row.append(button(temporary ? tr("Créer un mot de passe provisoire") : tr("Débloquer"), async () => {
        if (!await confirmAction(formatMessage("Confirmer l’action pour {name} ?", {name: account.username}))) return;
        const result = await api(`/moderation/recovery/${account.id}?temporary=${temporary}`, "POST");
        if (result.temporary_password) await showMessage(tr("Mot de passe provisoire"), result.temporary_password);
        await Promise.all([loadRecoveryQueue(), loadModerationIndicators()]);
      }));
    }
    return row;
  }));
}
submit("moderator-role", async (data) => {
  if (!await confirmAction(formatMessage("Attribuer le rôle de modérateur à {name} ?", {name: data.username}))) return;
  await api("/moderation/role", "POST", data);
  notify(tr("Rôle attribué."));
});
let verificationCursor;
byId("recheck-games")?.addEventListener("click", handle(async () => {
  const result = await api(`/moderation/verify${verificationCursor ? "?after=" + verificationCursor : ""}`, "POST");
  verificationCursor = result.after;
  await loadModerationIndicators();
  notify(formatMessage(result.after ? "Étapes vérifiées : {count}. Un autre lot est disponible." : "Étapes vérifiées : {count}. Fin de la vérification.", {count: result.processed}));
}));
byId("review-games")?.addEventListener("click", handle(async () => {
  const games = await api("/moderation/games");
  byId("moderation-games").replaceChildren(...games.map((item) => element("li", `${item.title} — ${statuses[item.state]}`)));
}));
function revealAccountSection() {
  if (!["#login", "#registration", "#profile-panel"].includes(location.hash)) return;
  if (hasLibrary) {
    location.replace("/account" + location.hash);
    return;
  }
  const target = document.querySelector(location.hash);
  if (!target || target.closest("[hidden]")) return;
  const details = target.closest("details");
  if (details) details.open = true;
  target.scrollIntoView();
}
await handle(start)();
revealAccountSection();
window.addEventListener("hashchange", revealAccountSection);
