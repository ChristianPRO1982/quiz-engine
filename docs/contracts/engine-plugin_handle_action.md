# Transmettre une action

Statut : en cours de définition.

## Échange

Pendant la collecte en direct, le moteur identifie la participation, contrôle la validité technique de l’événement et sa recevabilité, l’horodate sur le serveur et enregistre chaque tentative admissible avant de la confirmer et de la diffuser. Les commandes universelles sont exécutées par le moteur. Les actions propres à l’activité, par exemple une commande d’animation, suivent les échanges autorisés avec le plugin. Les tentatives de réponse en direct suivent le circuit décrit ci-dessous.

## Enveloppe des événements en direct

L’enveloppe identifie la session, la participation du joueur, l’étape de session, l’occurrence du panneau et l’événement. Elle porte le type technique de l’événement, l’horodatage serveur de réception, les repères nécessaires à son ordre et son contenu opaque (`payload`). Pour une réponse chronométrée, le moteur fournit aussi le [temps retenu](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps) lorsque le contrat le prévoit. L’identité de la participation provient du contexte autorisé de la connexion. Les identifiants fournis par le client sont contrôlés, notamment contre la session et le panneau qui acceptent encore les réponses.

Le plugin définit le contenu métier. Une valeur JSON peut représenter un choix, plusieurs choix, un nombre, du texte, des coordonnées ou une combinaison. L’enveloppe distingue une réponse absente d’un contenu JSON `null` autorisé et permet au moteur de reconnaître une tentative sans déterminer sa validité métier. Les noms et types exacts des champs du protocole restent à formaliser. Ils suivront les identifiants du [modèle de données](../MODELE_DONNEES.md#sessions-participations-et-résultats) et les conventions de nommage du projet.

## Collecte et historique

Le moteur conserve l’ordre et le temps de réception de toutes les tentatives enregistrées pour chaque participation et chaque étape, y compris les modifications de réponse. Par exemple, A à 3 secondes, C à 7 secondes et B à 12 secondes donnent trois entrées. Le moteur transmet l’historique complet enregistré jusqu’à la fermeture de chaque panneau de réponse à la [résolution](engine-plugin_finalize.md#déroulement-normal), selon les permissions et les règles de conservation et d’effacement. Le backend du plugin détermine quelles tentatives, quels changements et quels temps exploiter. Le moteur fournit l’historique sans en dériver une réponse finale, une meilleure réponse ou une dernière réponse retenue.

Pendant la collecte, le frontend du plugin peut interpréter les événements autorisés pour mettre à jour l’affichage. Le backend du plugin n’est pas appelé pour interpréter chaque tentative. Les tentatives en cours ne donnent lieu à aucun calcul de note ou de score, ni à un retour d’évaluation vers le joueur. Le moteur assure en parallèle les indications techniques, le chronométrage et la détection des conditions de clôture.

## Diffusion par écran

Le moteur applique ces règles à l’envoi et au rejeu. Les événements de réponse sont diffusés après leur enregistrement.

| Écran | Règle pendant la collecte en direct |
| --- | --- |
| Principal | Reçoit les événements de réponse uniquement si le plugin a déclaré ce besoin et si le mode de jeu l’autorise. En mode examen, le moteur ne les envoie pas. Dans un QCM autorisé, le frontend du plugin peut, par exemple, déplacer un point associé au joueur et au choix contenu dans l’événement. La représentation visible peut faire partie de la mécanique de l’activité. |
| De contrôle | En V1, l’écran de contrôle autorisé reçoit systématiquement les événements de réponse, dans tous les modes de jeu. En mode examen, ils sont masqués par défaut. L’animateur dispose d’une commande à bascule pour les afficher ou les masquer pour chaque étape. Ce masquage relève de l’interface et ne retire pas l’accès de l’examinateur. La commande ne change rien aux flux des autres écrans. |
| Joueur | Reçoit les accusés de réception, les informations de chronométrage, l’état de l’étape, les transitions et les autres données techniques autorisées. Pendant la collecte, il ne reçoit ni les réponses des autres joueurs, ni de retour métier sur celles-ci, ni l’évaluation de ses propres réponses. |

Les règles de diffusion ci-dessus portent sur les événements de réponse. Les notes, scores et résultats suivent leurs [règles de visibilité](../VISION.md#paramètres-de-score-du-jeu-et-de-la-session).

En V1, le mode examen organise l’affichage des réponses pendant l’épreuve. Il ne garantit pas que l’examinateur soit privé d’accès aux réponses en cours.

Seul un [panneau d’interaction](plugin-engine_publish_panel.md#nature-du-panneau) peut collecter des réponses. Le moteur conserve chaque tentative admissible avec la participation et l’identifiant du panneau de collecte, de façon à distinguer plusieurs collectes pour la même étape. À la résolution, il peut fournir au plugin l’historique complet des tentatives admissibles du panneau concerné, avec leur ordre et leurs temps de réception, selon les permissions et règles de conservation. Le format et les modalités de remise de ces historiques restent à préciser. Les autres actions autorisées, dont la contestation, suivent leurs propres règles.

## Identifiant et renvoi d’une action

Chaque envoi de réponse possède un identifiant unique. Si le navigateur renvoie le même message, notamment après une coupure avant confirmation, il conserve cet identifiant. Le moteur reconnaît le renvoi comme la même action afin de ne pas créer une nouvelle tentative pour le plugin. Si la réponse a déjà été enregistrée mais que sa confirmation a été perdue, le moteur renvoie cette confirmation lorsque c’est possible, y compris après le passage au panneau suivant. Un nouveau clic constitue une nouvelle tentative avec un nouvel identifiant ; le plugin l’interprète selon ses règles.

## Retour au participant

Lors de l’envoi d’une réponse, définitive ou modifiable, une première coche apparaît sur le bouton du QCM et une notification dans la zone commune en haut de l’interface indique que l’envoi est fait. Lorsque le moteur confirme l’enregistrement de la réponse, une seconde coche apparaît et la notification est mise à jour. La confirmation d’enregistrement reste distincte de l’interprétation métier par le plugin.

Si le moteur ne parvient pas à enregistrer la réponse, une notification d’erreur est affichée au participant, qui peut réessayer de l’envoyer. Après un rechargement complet, l’interface retrouve le fait que la réponse a été envoyée et affiche les coches et le sous-panneau correspondant à son état de confirmation.

La présentation dépend du panneau. Un QCM à réponse définitive peut afficher immédiatement un sous-panneau après le clic : celui-ci présente la première coche, puis la seconde à réception de la confirmation. La zone commune de notification reste au même emplacement et montre l’action. Les détails d’affichage pour les autres activités restent à définir.

## Notifications du participant

Le participant dispose d’une zone commune de notification, sous la forme d’une barre immuable en haut de l’interface. Une notification contient un code et un message à afficher dans cette barre. La vue joueur peut interpréter le code pour afficher cette notification ou une variation, selon le développement du plugin. La barre reste en place lorsque le panneau change.

## Erreurs de diffusion ou de résolution

Un échec de diffusion vers un écran laisse la tentative enregistrée et n’empêche pas la collecte. Le moteur peut la retransmettre selon les [règles de reconnexion](plugin-engine_publish_panel.md#reconnexion). Si la résolution échoue, appliquer les règles d’erreur et de relance de la [transition](engine-plugin_next_panel.md#délai-de-réponse) et de la [fin d’étape](engine-plugin_finalize.md#absence-de-réponse-du-plugin). Le moteur signale les erreurs détectables à l’animateur avec les informations disponibles et autorisées.

## Limites temporelles et reprise

La réception est ouverte pour le panneau de collecte concerné selon ses paramètres. À l’échéance d’un chronomètre interactif, elle se poursuit jusqu’à la fin de la [marge de réception](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps). Une transition avant cette limite ferme la réception pour le panneau quitté. Une nouvelle tentative hors de la période autorisée est refusée et n’est pas transmise pour évaluation, y compris après un échec d’enregistrement. La retransmission d’une confirmation pour une tentative déjà enregistrée reste possible selon les règles de renvoi.

Après reconnexion, le participant retrouve sa participation et l’état correspondant à l’activité. Les modalités techniques de restauration des coches et du sous-panneau correspondant restent à définir. Les modalités techniques des identifiants, de la déduplication, de l’ordre et de la concurrence restent à spécifier.
