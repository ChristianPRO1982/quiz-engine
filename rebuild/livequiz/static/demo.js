const question = {
  text: "Quelle planète du Système solaire possède la journée la plus courte\u00a0?",
  choices: ["Terre", "Mars", "Jupiter", "Saturne"],
};

export function demo(role, update, connected) {
  let phase = role === "host" ? "lobby" : "join";
  let selected = null;
  let name = "Camille";
  let online = true;
  const phases = ["lobby", "question", "reveal", "finished"];

  function publish() {
    connected(online ? "" : "Connexion perdue · Reconnexion en cours");
    update({
      code: "COSMOS", phase, step: phases.indexOf(phase), number: 1, total: 1,
      question, selected, name, players: ["Camille", "Sacha"],
      player_count: 2, answer_count: selected === null ? 0 : 1,
      correct: 2, explanation: "Jupiter tourne sur elle-même en moins de 10 heures.",
      score: selected === 2 ? 1 : 0,
      results: [{name: "Camille", score: 1}, {name: "Sacha", score: 0}],
    });
  }

  return {
    publish,
    action(action, data = {}) {
      if (action === "connection") online = !online;
      if (action === "advance") {
        phase = phases[Math.min(phases.indexOf(phase) + 1, phases.length - 1)];
      }
      if (action === "answer" && online && phase === "question" && selected === null) {
        selected = data.choice;
      }
      if (action === "join") {
        if (data.code !== "COSMOS") throw new Error("Code introuvable. Essaie COSMOS.");
        name = data.name;
        phase = "lobby";
      }
      if (action === "reset") {
        phase = role === "host" ? "lobby" : "join";
        selected = null;
        online = true;
      }
      publish();
    },
  };
}
