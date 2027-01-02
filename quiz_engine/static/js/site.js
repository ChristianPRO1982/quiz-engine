const menu = document.getElementById("navigation");
const menuButton = document.getElementById("menu-open");
const menuClose = menu.querySelector("[data-close-menu]");
const backdrop = document.getElementById("menu-backdrop");
const shell = document.querySelector(".site-shell");
const message = document.getElementById("message-box");
const themeButtons = document.querySelectorAll("[data-theme-select]");

function changeTheme(variant) {
  const themes = ["normal", "scout", "taize", "me†al"];
  const defaultTheme = document.documentElement.dataset.defaultTheme;
  const theme = themes.includes(variant) ? variant : defaultTheme;
  themeButtons.forEach((button) => {
    const active = button.dataset.themeSelect === theme;
    button.disabled = active;
    button.textContent = active ? button.dataset.activeLabel : button.dataset.selectLabel;
    button.closest("[data-theme-option]").classList.toggle("is-active", active);
  });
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
themeButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const theme = button.dataset.themeSelect;
    changeTheme(theme);
    try {
      localStorage.setItem("qe-theme", theme);
    } catch {
      // The chosen theme remains active on this page.
    }
  });
});

const floatingHelp = document.getElementById("floating-help");
const floatingHelpToggle = document.getElementById("floating-help-toggle");
const floatingHelpPanel = document.getElementById("floating-help-panel");

let floatingHelpTimeout = null;

function setFloatingHelp(open, focusToggle = false) {
  window.clearTimeout(floatingHelpTimeout);
  floatingHelpTimeout = null;
  floatingHelp.dataset.state = open ? "expanded" : "collapsed";
  floatingHelpToggle.hidden = open;
  floatingHelpPanel.hidden = !open;
  floatingHelpToggle.setAttribute("aria-expanded", String(open));
  if (open) floatingHelpTimeout = window.setTimeout(() => setFloatingHelp(false), 3000);
  if (focusToggle) floatingHelpToggle.focus();
}

floatingHelpToggle.addEventListener("click", () => setFloatingHelp(true));
floatingHelpPanel.addEventListener("mouseenter", () => {
  window.clearTimeout(floatingHelpTimeout);
  floatingHelpTimeout = null;
});
floatingHelpPanel.addEventListener("mouseleave", () => {
  window.clearTimeout(floatingHelpTimeout);
  floatingHelpTimeout = window.setTimeout(() => setFloatingHelp(false), 3000);
});
document.addEventListener("click", (event) => {
  if (!floatingHelpPanel.hidden && !floatingHelp.contains(event.target)) {
    setFloatingHelp(false);
  }
});

function openMenu() {
  setFloatingHelp(false);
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
  if (event.key !== "Escape" || message.open) return;
  if (!menu.inert) {
    closeMenu();
  } else if (!floatingHelpPanel.hidden) {
    setFloatingHelp(false, true);
  }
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

export const siteTranslations = JSON.parse(document.getElementById("site-translations").textContent);

export function confirmAction(text, title = siteTranslations.confirmation, confirm = siteTranslations.confirm) {
  return acknowledge(title, text, confirm);
}

export function showMessage(title, text) {
  return acknowledge(title, text, null);
}

export function bindLogout(logout) {
  for (const control of document.querySelectorAll("[data-logout]")) {
    control.addEventListener("click", async (event) => {
      event.preventDefault();
      if (await confirmAction(siteTranslations.logout_question, siteTranslations.logout_title, siteTranslations.logout_action)) {
        await logout();
      }
    });
  }
}
