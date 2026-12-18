# Demander le panneau suivant

Statut : en cours de définition.

## Échange

Lorsque l’animateur demande « suivant », le moteur transmet la demande au plugin de l’étape en cours. Le plugin indique le panneau à afficher ou signale qu’il n’a plus de panneau. Le moteur vérifie et effectue la transition. Si le plugin n’a plus de panneau, le moteur passe à l’étape de session suivante.

Le plugin définit le parcours de son activité. Le moteur reste responsable de l’état de la session et des transitions. L’animateur peut demander de passer à l’étape suivante ou d’arrêter la session à tout moment, y compris si le plugin rencontre une erreur.

Tous les participants d’une session partagent le même panneau de jeu. Une vue joueur peut évoluer localement sans déclencher de transition de panneau. Les panneaux et leurs vues sont décrits dans [la fourniture des panneaux](plugin-engine_publish_panel.md).

## À préciser

Le format de la demande et de la réponse, les erreurs, les commandes anticipées, ainsi que l’ordre et la déduplication des événements concurrents restent à définir.
