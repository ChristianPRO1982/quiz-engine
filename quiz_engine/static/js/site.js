const menu = document.getElementById("navigation");
const menuButton = document.getElementById("menu-open");
const menuClose = menu.querySelector("[data-close-menu]");
const backdrop = document.getElementById("menu-backdrop");
const shell = document.querySelector(".site-shell");
const message = document.getElementById("message-box");
const themeChoice = document.getElementById("theme-choice");

function changeTheme(variant) {
  const themes = ["normal", "scout", "taize", "me†al"];
  const theme = themes.includes(variant) ? variant : "normal";
  if (themeChoice) themeChoice.value = theme;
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
    if (picture.closest(".site-nav-drawer nav")) {
      picture.classList.add("site-nav-link-picture");
      image.classList.add("site-nav-link-icon");
    } else if (picture.classList.contains("site-nav-brand-picture")) {
      image.classList.add("site-nav-brand-icon");
    } else if (picture.closest(".site-nav-rail, .site-nav-drawer")) {
      picture.classList.add("site-nav-button-picture");
      image.classList.add("site-nav-button-icon");
    }
    picture.replaceChildren(source, image);
  }
}

function storedTheme() {
  try {
    return localStorage.getItem("qe-theme");
  } catch {
    return null;
  }
}

changeTheme(storedTheme());
themeChoice?.addEventListener("change", () => {
  changeTheme(themeChoice.value);
  try {
    localStorage.setItem("qe-theme", themeChoice.value);
  } catch {
    // The chosen theme remains active on this page.
  }
});

function openMenu() {
  backdrop.hidden = false;
  menu.inert = false;
  menu.setAttribute("aria-hidden", "false");
  menuButton.setAttribute("aria-expanded", "true");
  shell.inert = true;
  document.documentElement.classList.add("site-nav-open");
  menuClose.focus();
}

function closeMenu() {
  if (menu.inert) return;
  document.documentElement.classList.remove("site-nav-open");
  menu.inert = true;
  menu.setAttribute("aria-hidden", "true");
  backdrop.hidden = true;
  shell.inert = false;
  menuButton.setAttribute("aria-expanded", "false");
  menuButton.focus();
}

menuButton.addEventListener("click", openMenu);
menuClose.addEventListener("click", closeMenu);
backdrop.addEventListener("click", closeMenu);
menu.addEventListener("click", (event) => {
  if (event.target.closest("a")) closeMenu();
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeMenu();
});

export function setConnection(connected) {
  for (const id of ["rail-account", "account-links"]) {
    document.getElementById(id).hidden = !connected;
  }
  for (const id of ["rail-guest", "guest-links"]) {
    document.getElementById(id).hidden = connected;
  }
}

function acknowledge(title, text, confirmation) {
  if (message.open) return Promise.resolve(false);
  closeMenu();
  const opener = document.activeElement;
  const cancel = document.getElementById("message-cancel");
  const confirm = document.getElementById("message-confirm");
  document.getElementById("message-title").textContent = title;
  document.getElementById("message-text").textContent = text;
  cancel.hidden = !confirmation;
  confirm.textContent = confirmation || "OK";
  message.returnValue = "";
  return new Promise((resolve) => {
    message.addEventListener("close", () => {
      opener?.focus();
      resolve(message.returnValue === "confirm");
    }, { once: true });
    message.showModal();
    (confirmation ? cancel : confirm).focus();
  });
}

document.getElementById("message-close").addEventListener("click", () => message.close());
document.getElementById("message-cancel").addEventListener("click", () => message.close());
document.getElementById("message-confirm").addEventListener("click", () => message.close("confirm"));

export function confirmAction(text, title = "Confirmation", confirm = "Confirmer") {
  return acknowledge(title, text, confirm);
}

export function showMessage(title, text) {
  return acknowledge(title, text, null);
}

export function bindLogout(logout) {
  for (const control of document.querySelectorAll("[data-logout]")) {
    control.addEventListener("click", async (event) => {
      event.preventDefault();
      if (await confirmAction("Veux-tu vraiment te déconnecter ?", "Déconnexion", "Se déconnecter")) {
        await logout();
      }
    });
  }
}
