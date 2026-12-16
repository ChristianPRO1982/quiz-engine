# Contrat du parcours QCM v2

> Ce contrat décrit le prototype QCM. Le contrat du futur moteur sera défini à partir du [cadrage produit](../docs/VISION.md).

Les API ci-dessous sont servies sous `/api/v2`. Une session passe par le lobby, puis alterne question et correction avant d’atteindre les résultats. Le champ entier `step` augmente à chaque transition. Le QCM attribue un point par bonne réponse. La première réponse valide est retenue et sa répétition exacte pendant la question est idempotente. Une réponse à une ancienne étape est refusée.

| Méthode et route | Effet |
| --- | --- |
| POST /sessions | Crée une session et délivre le cookie de l’hôte. |
| POST /sessions/{code}/join | Accepte `{name}` dans le lobby et délivre le cookie du joueur. |
| POST /sessions/{code}/advance | L’hôte envoie `{step}` pour passer à l’étape suivante. Une répétition avec l’ancien numéro renvoie 409. |
| POST /sessions/{code}/answer | Le joueur envoie `{step, choice}`, avec l’index du choix à partir de zéro. |
| GET /sessions/{code}/state?role=host ou player | Renvoie l’état personnalisé du participant. |
| GET /sessions/{code}/qr | PNG de l’URL d’invitation d’après l’origine de la requête. |
| WebSocket /sessions/{code}/live?role=host ou player | Envoie dès la connexion `{"type":"SESSION_STATE","payload":{…}}`, puis l’état le plus récent après chaque changement. |

Les cookies sont propres à la session et au rôle. Les commandes vérifient le rôle à partir du cookie. L’état fournit le code, la phase, l’étape, le nombre de questions et, selon cette phase, la question, la correction ou les résultats. L’hôte reçoit la liste des joueurs et le nombre de réponses. Le joueur reçoit sa sélection et son score personnel. La correction est diffusée après clôture. Les vues ouvertes à la même origine partagent ce protocole.

Le lobby accepte 80 joueurs. Les sessions restent en mémoire et expirent après six heures d’inactivité. La transition finale enregistre une ligne par UUID de session dans PostgreSQL avant de publier les résultats. Une erreur de stockage laisse la correction ouverte pour une nouvelle tentative. Le résultat en base contient les pseudos et points, avec horodatage côté PostgreSQL.
