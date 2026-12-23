const menu = document.getElementById("navigation");
const menuButton = document.getElementById("menu-open");
const message = document.getElementById("message-box");
const status = document.getElementById("home-message");
let lastFocus;

const selectedTheme = localStorage.getItem("qe-theme");
const theme = ["normal", "scout", "taize", "me†al"].includes(selectedTheme) ? selectedTheme : "normal";
document.getElementById("theme").href = `/static/css/charter/${encodeURIComponent(theme)}.css`;
for (const picture of document.querySelectorAll("picture[data-icon]")) {
  const size = picture.dataset.size || "64";
  const root = `/static/icons/ui/${encodeURIComponent(theme)}/${size}`;
  const source = document.createElement("source");
  source.media = "(prefers-color-scheme: dark)";
  source.srcset = `${root}/dark/${picture.dataset.icon}.png`;
  const image = document.createElement("img");
  image.src = `${root}/light/${picture.dataset.icon}.png`;
  image.alt = "";
  image.width = image.height = Number(size);
  if (picture.closest(".site-nav-rail") || picture.closest(".site-nav-drawer")) {
    picture.classList.add("site-nav-button-picture");
    image.classList.add("site-nav-button-icon");
    if (picture.closest(".site-nav-drawer nav")) {
      picture.className = "site-nav-link-picture";
      image.className = "site-nav-link-icon";
    }
  }
  picture.append(source, image);
}

const backdrop = document.getElementById("menu-backdrop");
function openMenu() {
  backdrop.hidden = false;
  menu.inert = false;
  menu.setAttribute("aria-hidden", "false");
  menuButton.setAttribute("aria-expanded", "true");
  document.documentElement.classList.add("site-nav-open");
  document.querySelector("[data-close-menu]").focus();
}
function closeMenu(restoreFocus = true) {
  document.documentElement.classList.remove("site-nav-open");
  menu.setAttribute("aria-hidden", "true");
  menu.inert = true;
  backdrop.hidden = true;
  menuButton.setAttribute("aria-expanded", "false");
  if (restoreFocus) menuButton.focus();
}
menuButton.addEventListener("click", openMenu);
document.querySelector("[data-close-menu]").addEventListener("click", () => closeMenu());
backdrop.addEventListener("click", () => closeMenu());
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && document.documentElement.classList.contains("site-nav-open")) closeMenu();
});

function popup(title, text, confirm = false) {
  lastFocus = document.activeElement;
  document.getElementById("message-title").textContent = title;
  document.getElementById("message-text").textContent = text;
  document.getElementById("message-cancel").hidden = !confirm;
  document.getElementById("message-confirm").textContent = confirm ? "Déconnexion" : "OK";
  message.showModal();
}
document.getElementById("message-close").addEventListener("click", () => message.close());
document.getElementById("message-cancel").addEventListener("click", () => message.close());
message.addEventListener("close", () => lastFocus?.focus());
document.getElementById("message-confirm").addEventListener("click", async () => {
  if (message.dataset.action !== "logout") { message.close(); return; }
  try {
    const response = await fetch("/api/preparation/logout", { method: "POST", headers: { "X-Quiz-Request": "1" } });
    if (!response.ok) throw new Error();
    message.close();
    await loadAccount();
    status.textContent = "Vous êtes déconnecté.";
  } catch {
    status.textContent = "La déconnexion a échoué. Réessayez.";
    message.close();
  }
});
for (const link of document.querySelectorAll("[data-logout]")) link.addEventListener("click", (event) => {
  event.preventDefault();
  closeMenu(false);
  message.dataset.action = "logout";
  popup("Déconnexion", "Voulez-vous vraiment vous déconnecter ?", true);
});
for (const link of document.querySelectorAll("[data-sessions]")) {
  link.addEventListener("click", (event) => {
    event.preventDefault();
    if (!menu.inert) closeMenu(false);
    message.dataset.action = "";
    popup("Sessions", "Les sessions seront disponibles dans une prochaine étape.");
  });
}
async function loadAccount() {
  try {
    const response = await fetch("/api/preparation/me");
    if (response.status === 401) {
      document.getElementById("rail-guest").hidden = false;
      document.getElementById("rail-account").hidden = true;
      document.getElementById("guest-links").hidden = false;
      document.getElementById("account-links").hidden = true;
    } else if (response.ok) {
      document.getElementById("rail-guest").hidden = true;
      document.getElementById("rail-account").hidden = false;
      document.getElementById("guest-links").hidden = true;
      document.getElementById("account-links").hidden = false;
    } else {
      throw new Error();
    }
  } catch {
    status.textContent = "Impossible de vérifier la connexion au compte.";
  }
}
loadAccount();
