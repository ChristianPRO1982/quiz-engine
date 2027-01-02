import { bindLogout, setConnection, siteTranslations } from "./site.js?v=editor-i18n";

const status = document.getElementById("site-message");
const accountAPI = "/api/preparation";

async function loadAccount() {
  try {
    const response = await fetch(`${accountAPI}/me`);
    if (response.status === 401) {
      setConnection(false);
    } else if (response.ok) {
      setConnection(true);
    } else {
      throw new Error();
    }
  } catch {
    setConnection(false);
    status.textContent = siteTranslations.account_error;
  }
}

bindLogout(async () => {
  try {
    const response = await fetch(`${accountAPI}/logout`, {
      method: "POST",
      headers: { "X-Quiz-Request": "1" },
    });
    if (!response.ok) throw new Error();
    setConnection(false);
    status.textContent = siteTranslations.logged_out;
    document.getElementById("menu-open").focus();
  } catch {
    status.textContent = siteTranslations.logout_error;
  }
});

await loadAccount();
