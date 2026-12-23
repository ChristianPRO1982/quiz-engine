import { bindLogout, setConnection } from "./site.js?v=floating-help-2";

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
    status.textContent = "Impossible de vérifier la connexion au compte.";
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
    status.textContent = "Tu es déconnecté.";
    document.getElementById("menu-open").focus();
  } catch {
    status.textContent = "La déconnexion a échoué. Réessaie.";
  }
});

await loadAccount();
