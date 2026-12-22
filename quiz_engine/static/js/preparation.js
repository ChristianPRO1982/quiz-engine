"use strict";

const message = document.querySelector("#message");
const identity = document.querySelector("#identity");
const games = document.querySelector("#games");
const identifyForm = document.querySelector("#identify-form");
const loginForm = document.querySelector("#login-form");
const instruction = document.querySelector("#login-instruction");
const useCurrent = document.querySelector("#use-current");
const newPassword = document.querySelector("#new-password-label");
let identifier = "";
let temporary = false;
let temporaryAvailable = false;

async function request(path, method = "GET", data = null) {
  const options = { method, headers: { "X-Requested-With": "XMLHttpRequest" } };
  if (data !== null) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(data);
  }
  const response = await fetch("/api/preparation" + path, options);
  if (!response.ok) throw new Error("Cette opération n’a pas pu être effectuée.");
  return response.status === 204 ? null : response.json();
}

function loginMode(isTemporary) {
  temporary = isTemporary;
  instruction.textContent = isTemporary
    ? "Saisissez le mot de passe provisoire, puis choisissez votre nouveau mot de passe."
    : "Saisissez votre mot de passe actuel.";
  newPassword.hidden = !isTemporary;
  newPassword.querySelector("input").required = isTemporary;
  useCurrent.hidden = !isTemporary;
  loginForm.elements.password.value = "";
}

async function refreshGames() {
  const list = await request("/games");
  document.querySelector("#game-list").replaceChildren(...list.map(game => {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = game.title;
    button.addEventListener("click", () => openEditor(game.id));
    item.append(button);
    return item;
  }));
  identity.hidden = true;
  games.hidden = false;
  await refreshModeration();
}

identifyForm.addEventListener("submit", async event => {
  event.preventDefault();
  message.textContent = "";
  identifier = identifyForm.elements.identifier.value.trim();
  try {
    const result = await request("/identify", "POST", { identifier });
    if (result.status !== "found") {
      message.textContent = result.status === "blocked" ? "Ce compte est bloqué." : "Compte introuvable.";
      return;
    }
    identifyForm.hidden = true;
    loginForm.hidden = false;
    temporaryAvailable = result.temporary;
    loginMode(result.temporary);
  } catch (error) { message.textContent = error.message; }
});

loginForm.addEventListener("submit", async event => {
  event.preventDefault();
  try {
    const data = { identifier, password: loginForm.elements.password.value, temporary };
    if (temporary) data.new_password = loginForm.elements.new_password.value;
    const result = await request("/login", "POST", data);
    if (result.status !== "accepted") {
      message.textContent = result.status === "paused" ? "Les tentatives sont temporairement suspendues." : result.status === "blocked" ? "Ce compte est bloqué." : "Connexion impossible. Vérifiez le mot de passe.";
      if (!temporary && temporaryAvailable) loginMode(true);
      return;
    }
    message.textContent = "";
    loginForm.reset();
    await refreshGames();
  } catch (error) { message.textContent = error.message; }
});

useCurrent.addEventListener("click", () => {
  loginMode(false);
  instruction.textContent = "Une procédure de mot de passe provisoire est en cours. Saisissez votre mot de passe actuel, ni le provisoire ni le futur.";
});
document.querySelector("#change-identity").addEventListener("click", () => {
  loginForm.hidden = true;
  identifyForm.hidden = false;
  loginForm.reset();
});
document.querySelector("#register-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const dialog = document.querySelector("#question-dialog");
  document.querySelector("#question-confirmation").textContent = form.elements.question_id.selectedOptions[0].textContent;
  dialog.showModal();
  dialog.addEventListener("close", async function submitRegistration() {
    if (dialog.returnValue !== "confirm") return;
    const values = Object.fromEntries(new FormData(form));
    values.question_id = Number(values.question_id);
    values.confirmed_question_id = values.question_id;
    try {
      await request("/accounts", "POST", values);
      form.reset();
      message.textContent = "Compte créé. Vous pouvez vous connecter.";
    } catch (error) { message.textContent = error.message; }
  }, { once: true });
});
document.querySelector("#create-game-form").addEventListener("submit", async event => {
  event.preventDefault();
  try {
    await request("/games", "POST", { title: event.currentTarget.elements.title.value });
    event.currentTarget.reset();
    await refreshGames();
  } catch (error) { message.textContent = error.message; }
});
document.querySelector("#logout").addEventListener("click", async () => {
  try {
    await request("/logout", "POST", {});
    games.hidden = true;
    identity.hidden = false;
    loginForm.hidden = true;
    identifyForm.hidden = false;
  } catch (error) { message.textContent = error.message; }
});
refreshGames().catch(() => {});

const recoveryIdentifyForm = document.querySelector("#recovery-identify-form");
const recoveryForm = document.querySelector("#recovery-form");
let recoveryIdentifier = "";

recoveryIdentifyForm.addEventListener("submit", async event => {
  event.preventDefault();
  recoveryIdentifier = recoveryIdentifyForm.elements.identifier.value.trim();
  try {
    const result = await request("/recovery/question", "POST", { identifier: recoveryIdentifier });
    if (result.status !== "found") {
      recoveryForm.hidden = true;
      message.textContent = result.status === "paused"
        ? "Les tentatives sont temporairement suspendues."
        : result.status === "blocked" ? "Ce compte est bloqué." : "Compte introuvable.";
      return;
    }
    const option = document.querySelector(
      `#register-form select[name="question_id"] option[value="${result.question_id}"]`
    );
    document.querySelector("#recovery-question").textContent = option.textContent;
    recoveryForm.hidden = false;
    message.textContent = "";
  } catch (error) { message.textContent = error.message; }
});

recoveryForm.addEventListener("submit", async event => {
  event.preventDefault();
  try {
    const result = await request("/recovery/password", "POST", {
      identifier: recoveryIdentifier,
      answer: recoveryForm.elements.answer.value,
      new_password: recoveryForm.elements.new_password.value
    });
    if (result.status === "accepted") {
      recoveryForm.reset();
      recoveryForm.hidden = true;
      message.textContent = "Mot de passe modifié. Vous pouvez vous connecter.";
    } else {
      recoveryForm.elements.answer.value = "";
      message.textContent = result.status === "paused"
        ? "Les tentatives sont temporairement suspendues."
        : result.status === "blocked" ? "Ce compte est bloqué." : "Réponse incorrecte.";
    }
  } catch (error) { message.textContent = error.message; }
});

document.querySelector("#request-moderator").addEventListener("click", async () => {
  const value = recoveryIdentifyForm.elements.identifier.value.trim();
  if (!value) {
    recoveryIdentifyForm.elements.identifier.reportValidity();
    return;
  }
  try {
    await request("/recovery/request", "POST", { identifier: value });
    message.textContent = "Si le compte existe, la demande a été transmise aux modérateurs.";
  } catch (error) { message.textContent = error.message; }
});


const moderation = document.querySelector("#moderation");
const moderationDialog = document.querySelector("#moderation-dialog");

function showModerationDialog(title, content, confirmAction) {
  document.querySelector("#moderation-dialog-title").textContent = title;
  document.querySelector("#moderation-dialog-content").textContent = content;
  document.querySelector("#moderation-confirm").hidden = !confirmAction;
  moderationDialog.returnValue = "";
  moderationDialog.showModal();
  moderationDialog.addEventListener("close", async () => {
    if (confirmAction && moderationDialog.returnValue === "confirm") {
      try { await confirmAction(); }
      catch (error) { message.textContent = error.message; }
    }
  }, { once: true });
}

async function refreshModeration() {
  let counts;
  try { counts = await request("/moderation/count"); }
  catch { moderation.hidden = true; return; }
  moderation.hidden = false;
  const isModerationPage = location.pathname === "/preparation/moderation";
  document.querySelector("#moderation-link").hidden = isModerationPage;
  document.querySelector("#moderation-list").hidden = !isModerationPage;
  document.querySelector("#moderation-count").textContent =
    `Comptes bloqués : ${counts.blocked}. Demandes d’aide : ${counts.requests}.`;
  if (!isModerationPage) return;
  const accounts = await request("/moderation/accounts");
  const items = accounts.map(account => {
    const item = document.createElement("li");
    const name = document.createElement("strong");
    name.textContent = `${account.username} — ${account.first_name} ${account.last_name}`;
    item.append(name);
    if (account.blocked_at) {
      const reason = document.createElement("p");
      reason.textContent = account.blocked_reason === "password"
        ? "Blocage : erreurs de mot de passe" : "Blocage : erreurs de réponse secrète";
      const deadline = new Date(Date.parse(account.blocked_at) + 62 * 86400000);
      const remaining = Math.max(0, deadline.getTime() - Date.now());
      const text = document.createElement("p");
      text.textContent = `Suppression le ${deadline.toLocaleString()} — ${Math.ceil(remaining / 86400000)} jour(s) restant(s).`;
      const progress = document.createElement("progress");
      progress.max = 62 * 86400000;
      progress.value = Math.max(0, progress.max - remaining);
      progress.setAttribute("aria-label", "Temps écoulé depuis le blocage");
      item.append(reason, text, progress);
    }
    if (account.has_email) {
      const email = document.createElement("button");
      email.type = "button";
      email.textContent = "Afficher l’e-mail";
      email.addEventListener("click", async () => {
        try {
          const result = await request(`/moderation/accounts/${account.id}/email`);
          showModerationDialog("Adresse e-mail", result.email || "", null);
        } catch (error) { message.textContent = error.message; }
      });
      item.append(email);
    }
    for (const temporary of [false, true]) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = temporary ? "Débloquer avec mot de passe provisoire" : "Débloquer";
      button.addEventListener("click", () => {
        showModerationDialog("Confirmer le déblocage", "Avez-vous vérifié l’identité de cette personne ?", async () => {
          const result = await request(`/moderation/accounts/${account.id}/resolve`, "POST", { temporary });
          await refreshModeration();
          if (result.temporary_password) {
            showModerationDialog("Mot de passe provisoire", result.temporary_password, null);
          } else {
            message.textContent = "Compte débloqué.";
          }
        });
      });
      item.append(button);
    }
    return item;
  });
  document.querySelector("#moderation-list").replaceChildren(...items);
}

const editor = document.querySelector("#editor");
const stageEditor = document.querySelector("#stage-editor");
let currentGame = null;
let declarations = [];
let editorDirty = false;
let lockHeartbeat = null;
let editorActivity = false;

async function openEditor(gameId) {
  try {
    await request(`/games/${gameId}/lock`, "POST", {});
    currentGame = gameId;
    games.hidden = true;
    editor.hidden = false;
    declarations = await request("/plugins");
    const selector = document.querySelector("#plugin-select");
    selector.replaceChildren(...declarations.map(plugin => {
      const option = document.createElement("option");
      option.value = plugin.id;
      option.textContent = plugin.validated ? plugin.name : `${plugin.name} — non validé`;
      option.disabled = !plugin.validated;
      return option;
    }));
    await renderStages();
    lockHeartbeat = setInterval(() => {
      if (!editorActivity) return;
      editorActivity = false;
      request(`/games/${currentGame}/lock`, "POST", {}).catch(error => {
        message.textContent = error.message;
      });
    }, 60000);
  } catch (error) {
    if (currentGame) await request(`/games/${currentGame}/lock`, "DELETE").catch(() => {});
    currentGame = null;
    editor.hidden = true;
    games.hidden = false;
    message.textContent = error.message;
  }
}

async function renderStages() {
  const game = await request(`/games/${currentGame}`);
  document.querySelector("#editor-title").textContent = game.title;
  document.querySelector("#stage-list").replaceChildren(...game.stages.map((stage, index) => {
    const item = document.createElement("li");
    const select = document.createElement("button");
    select.type = "button";
    const declaration = declarations.find(plugin => plugin.id === stage.plugin_id);
    select.textContent = `${index + 1}. ${declaration?.name || stage.plugin_id} · ${stage.verification_state}`;
    select.addEventListener("click", () => {
      if (editorDirty && !window.confirm("Les modifications non enregistrées seront perdues. Continuer ?")) return;
      editorDirty = false;
      editStage(stage).catch(error => { message.textContent = error.message; });
    });
    item.append(select);
    for (const [label, delta] of [["↑", -1], ["↓", 1]]) {
      const move = document.createElement("button");
      move.type = "button";
      move.textContent = label;
      move.setAttribute("aria-label", delta < 0 ? "Monter l’étape" : "Descendre l’étape");
      move.disabled = index + delta < 0 || index + delta >= game.stages.length;
      move.addEventListener("click", async () => {
        if (editorDirty && !window.confirm("Les modifications non enregistrées seront perdues. Continuer ?")) return;
        const ids = game.stages.map(item => item.id);
        [ids[index], ids[index + delta]] = [ids[index + delta], ids[index]];
        try {
          await request(`/games/${currentGame}/stage-order`, "PUT", { stage_ids: ids });
          editorDirty = false;
          stageEditor.replaceChildren();
          await renderStages();
        } catch (error) { message.textContent = error.message; }
      });
      item.append(move);
    }
    return item;
  }));
}

async function editStage(stage) {
  const description = await request(`/games/${currentGame}/stages/${stage.id}/description`);
  const form = document.createElement("form");
  form.noValidate = true;
  const title = document.createElement("h3");
  const declaration = declarations.find(plugin => plugin.id === stage.plugin_id);
  title.textContent = declaration?.name || stage.plugin_id;
  form.append(title);
  const values = { ...(stage.configuration.values || {}) };
  const controls = new Map();

  for (const field of description.fields) {
    const wrapper = document.createElement("div");
    const label = document.createElement("label");
    label.textContent = field.label + (field.required ? " *" : "");
    let input;
    if (field.type === "select") {
      input = document.createElement("select");
      if (!field.required) {
        const blank = document.createElement("option");
        blank.value = "";
        blank.textContent = "—";
        input.append(blank);
      }
      for (const choice of field.choices || []) {
        const option = document.createElement("option");
        option.value = choice;
        option.textContent = choice;
        input.append(option);
      }
    } else if (field.type === "markdown") {
      input = document.createElement("textarea");
    } else {
      input = document.createElement("input");
      input.type = field.type === "integer" ? "number" : field.type === "checkbox" || field.option === "contest" ? "checkbox" : "text";
    }
    if (field.option === "timer") {
      input = document.createElement("input");
      input.type = "checkbox";
      input.checked = !!values[field.id]?.enabled;
      const duration = document.createElement("input");
      duration.type = "number"; duration.min = "1";
      duration.value = values[field.id]?.duration_seconds ?? 30;
      const durationLabel = document.createElement("label");
      durationLabel.textContent = "Durée en secondes";
      durationLabel.append(duration);
      const buffer = document.createElement("input");
      buffer.type = "number"; buffer.min = "0";
      buffer.value = values[field.id]?.buffer_seconds ?? 0;
      const bufferLabel = document.createElement("label");
      bufferLabel.textContent = "Délai tampon en secondes";
      bufferLabel.append(buffer);
      wrapper.append(durationLabel, bufferLabel);
      controls.set(field.id, { field, input, wrapper, duration, buffer, durationLabel, bufferLabel });
    } else {
      if (input.type === "checkbox") input.checked = values[field.id] ?? field.default ?? false;
      else input.value = values[field.id] ?? field.default ?? "";
      if (field.placeholder) input.placeholder = field.placeholder;
      if (field.min !== undefined) input.min = field.min;
      if (field.max !== undefined) input.max = field.max;
      controls.set(field.id, { field, input, wrapper });
    }
    input.required = !!field.required;
    label.append(input);
    wrapper.prepend(label);
    form.append(wrapper);
  }

  function readValues() {
    const result = {};
    for (const [id, control] of controls) {
      const { field, input, duration, buffer } = control;
      if (field.option === "timer") {
        result[id] = { enabled: input.checked, duration_seconds: Number(duration.value), buffer_seconds: Number(buffer.value) };
      } else if (input.type === "checkbox") {
        result[id] = input.checked;
      } else if (input.value !== "") {
        result[id] = field.type === "integer" ? Number(input.value) : input.value;
      }
    }
    return result;
  }

  function refreshVisibility() {
    const state = readValues();
    for (const control of controls.values()) {
      const { field, input, wrapper, durationLabel, bufferLabel } = control;
      const visible = !field.visible_if || state[field.visible_if.field_id] === field.visible_if.equals;
      wrapper.hidden = !visible;
      input.disabled = !visible;
      if (!visible) {
        if (input.type === "checkbox") input.checked = field.default ?? false;
        else input.value = field.default ?? "";
      }
      if (durationLabel) {
        durationLabel.hidden = !input.checked;
        bufferLabel.hidden = !input.checked;
      }
    }
  }

  form.addEventListener("input", () => { editorDirty = true; refreshVisibility(); });
  form.addEventListener("change", refreshVisibility);
  const save = document.createElement("button");
  save.type = "submit"; save.textContent = "Enregistrer l’étape";
  form.append(save);
  for (const issue of stage.issues || []) {
    const error = document.createElement("p");
    error.textContent = issue.message;
    error.setAttribute("role", "alert");
    form.append(error);
  }
  form.addEventListener("submit", async event => {
    event.preventDefault();
    try {
      const updated = await request(`/games/${currentGame}/stages/${stage.id}`, "PUT", { plugin_id: stage.plugin_id, values: readValues() });
      editorDirty = false;
      await renderStages();
      await editStage(updated);
      message.textContent = updated.verification_state === "valid" ? "Étape enregistrée." : "Étape enregistrée. Sa configuration nécessite une vérification.";
    } catch (error) { message.textContent = error.message; }
  });
  const remove = document.createElement("button");
  remove.type = "button"; remove.textContent = "Supprimer l’étape";
  remove.addEventListener("click", async () => {
    if (!window.confirm("Supprimer cette étape ?")) return;
    try {
      await request(`/games/${currentGame}/stages/${stage.id}`, "DELETE");
      editorDirty = false; stageEditor.replaceChildren(); await renderStages();
    } catch (error) { message.textContent = error.message; }
  });
  form.append(remove);
  refreshVisibility();
  stageEditor.replaceChildren(form);
}

document.querySelector("#add-stage").addEventListener("click", async () => {
  const pluginId = document.querySelector("#plugin-select").value;
  if (!pluginId) { message.textContent = "Aucun plugin validé n’est disponible."; return; }
  if (editorDirty && !window.confirm("Les modifications non enregistrées seront perdues. Continuer ?")) return;
  const declaration = declarations.find(plugin => plugin.id === pluginId);
  const values = {};
  for (const field of declaration.configuration.fields) {
    if (field.default !== undefined) values[field.id] = field.default;
    if (field.option === "contest") values[field.id] = true;
    if (field.option === "timer") values[field.id] = { enabled: false, duration_seconds: 30, buffer_seconds: 0 };
  }
  try {
    const stage = await request(`/games/${currentGame}/stages`, "POST", { plugin_id: pluginId, values });
    editorDirty = false; await renderStages(); await editStage(stage);
  } catch (error) { message.textContent = error.message; }
});

editor.addEventListener("click", () => { editorActivity = true; });
editor.addEventListener("input", () => { editorActivity = true; });
editor.addEventListener("keydown", () => { editorActivity = true; });

document.querySelector("#close-editor").addEventListener("click", async () => {
  if (editorDirty && !window.confirm("Les modifications non enregistrées seront perdues. Continuer ?")) return;
  try {
    await request(`/games/${currentGame}/lock`, "DELETE");
    clearInterval(lockHeartbeat); currentGame = null; editorDirty = false;
    stageEditor.replaceChildren(); editor.hidden = true; await refreshGames();
  } catch (error) { message.textContent = error.message; }
});

window.addEventListener("beforeunload", event => {
  if (editorDirty) { event.preventDefault(); event.returnValue = ""; }
});
