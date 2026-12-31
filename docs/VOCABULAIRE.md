# Vocabulaire du projet

Ce glossaire rassemble les termes retenus pour le cadrage de quiz-engine. La [charte architecturale](CHARTE_ARCHITECTURALE.md) fixe les principes, la [vision](VISION.md) décrit les règles du produit et le [cadrage des échanges](contracts/CADRAGE_ECHANGES.md) détaille les comportements envisagés pour les futurs contrats.

## Moteur et plugins

| Terme | Signification |
| --- | --- |
| **Moteur** | Socle commun qui orchestre les sessions, les participations et les transitions, achemine les informations et gère les données. |
| **Plugin** | Module qui définit une activité, ses règles et ses panneaux. Il interprète les actions et calcule les résultats propres à cette activité. |
| **Registre technique des plugins** | Ensemble reconstruit au démarrage à partir des plugins installés et contrôlés. Les références persistantes restent identifiables après le retrait d’un plugin. |
| **Famille de plugins** | Catégorie du catalogue du moteur qui détermine quelles règles s’appliquent au plugin. Chaque plugin déclare exactement une famille : présentation, activité interactive, contribution ou restitution. |
| **Sous-famille de plugins** | Catégorie de classement facultative dans une famille. Un plugin peut déclarer plusieurs sous-familles de sa famille, qui en héritent les règles. |
| **Contrat** | Définition des échanges et responsabilités entre le moteur et un plugin ou une famille de plugins. Les futurs contrats restent à spécifier. |
| **Donnée universelle** | Information dont le moteur connaît le format et la signification, comme une liste de participants, un score ou une note. Son accès dépend des permissions. |
| **Capsule opaque** | Contenu dont la structure ou le sens métier appartient au plugin, accompagné des informations nécessaires au moteur pour le router, le conserver et l’effacer. Opaque ne signifie pas chiffré. |

## Préparation et lancement

| Terme | Signification |
| --- | --- |
| **Jeu** | Parcours préparé et configuré par un utilisateur. « Jeu » est aussi le terme affiché dans l’interface de préparation, y compris pour un formulaire ou une évaluation. |
| **Étape de jeu** | Élément du parcours préparé à partir d’un plugin, avec sa propre configuration. Une question, une slide et un podium peuvent être des étapes. |
| **Question** | Étape qui recueille une ou plusieurs réponses. Toutes les étapes ne sont pas des questions. |
| **Sauvegarde du jeu** | Enregistrement du jeu et de ses modifications pour les futures sessions. |
| **Export d’un jeu** | Fichier JSON versionné contenant les données nécessaires à la reconstruction du jeu, sans données de participation, résultats ni droits d’accès. |
| **Import d’un jeu** | Création ou mise à jour d’un jeu à partir d’un fichier JSON compatible, après vérification par le moteur et les plugins concernés. |
| **Session** | Exécution concrète d’un jeu, avec ses paramètres de lancement, ses participations et son propre état. Le jeu peut être lancé dans plusieurs sessions. |
| **Partie** | Libellé affiché par défaut pour une session. Le créateur peut choisir un autre libellé parmi ceux configurés pour le site. |
| **Libellé de session** | Terme choisi pour désigner la session dans l’interface. L’administrateur configure la liste et le genre grammatical des termes. La session conserve son libellé au lancement. |
| **Copie figée du jeu** | Parcours et configuration du jeu sauvegardé utilisés au lancement d’une session. Les modifications ultérieures du jeu concernent les futures sessions. Une mise à jour du code d’un plugin peut affecter une session en cours et un recalcul ultérieur ; le maintien simultané de plusieurs versions n’est pas requis. |
| **Paramètres de session** | Choix propres à un lancement, dans les limites autorisées par le jeu, comme l’activation de la conservation des résultats. |
| **Session à blanc** | Lancement destiné à tester le parcours sans produire les effets d’une session réelle, comme une inscription ou un résultat à conserver. |

## Déroulement

| Terme | Signification |
| --- | --- |
| **Section** | Repère facultatif du parcours dont le moteur peut suivre la position et que les écrans de session peuvent afficher. |
| **Étape de session** | Étape du jeu dans le contexte d’une session lancée, avec ses données et son état propres. |
<<<<<<< HEAD
| **Panneau** | Moment du déroulement d’une étape de session, comme l’accueil, la réponse ou la correction. Un plugin détermine les panneaux de son activité. |
| **Nature d’un panneau** | Catégorie universelle déclarée par le plugin pour chaque panneau. Les trois natures sont l’affichage simple, l’interaction avec les joueurs et la restitution de résultats. |
| **Panneau principal / panneau de contrôle / panneau joueur** | Interfaces fournies par le plugin pour un moment du déroulement, destinées respectivement à l’écran principal, au poste de pilotage de l’animateur et aux participants. Chacune peut contenir des sous-panneaux et doit être responsive. |
| **Transition de panneau** | Passage d’un panneau à un autre au sein d’une étape, sur commande autorisée ou selon les conditions automatiques applicables au panneau. |
| **Transition d’étape** | Passage à l’étape de session suivante. |
| **Chronomètre** | Compte à rebours facultatif demandé par le plugin pour un panneau, en secondes entières strictement positives. Le moteur l’exécute selon la nature du panneau. |
| **Sous-panneau de fin de temps** | État affiché sur l’écran principal lorsque le chronomètre d’un panneau d’interaction atteint zéro. Les règles de tolérance des réponses sont décrites dans le cadrage des échanges. |
=======
| **Panneau de jeu (ou panneau)** | Moment du déroulement d’une étape de session, comme l’accueil, la réponse ou la correction. Un plugin détermine les panneaux de son activité. |
| **Vue principale / vue de contrôle / vue joueur** | Interfaces associées à un panneau de jeu, destinées respectivement à l’écran principal, au poste de pilotage de l’animateur et aux participants. Le plugin fournit ses vues. Le moteur complète les vues omises selon le contrat de rendu. Chaque vue s’adapte à son écran et peut contenir des sous-panneaux. |
| **Transition de panneau** | Passage d’un panneau à un autre au sein d’une étape. À zéro, le chronomètre change d’abord le sous-panneau de l’écran principal. La transition sur expiration suit la [durée effective d’affichage de la fin de temps](contracts/engine-plugin_timer_expired.md). |
| **Transition d’étape** | Passage d’une étape de session à une autre dans le parcours. |
| **Chronomètre** | Durée demandée par le plugin pour un panneau. Le moteur en assure le fonctionnement, avec un pré-chronomètre et une marge de réception des réponses. |
| **Sous-panneau de fin de temps** | État affiché sur l’écran principal lorsque le chronomètre atteint zéro. Les règles de tolérance des réponses sont décrites dans le cadrage des échanges. |
>>>>>>> c0fa3f1d19c4960204ae4d5a378aceb93c28a590
| **Sas** | Espace d’attente fourni par le moteur pour rejoindre une session ou attendre l’étape suivante. |
| **Clôture de session** | Fin de la session, avec affichage de l’écran commun de fin et application des règles de conservation et d’effacement. |

## Personnes et droits

| Terme | Signification |
| --- | --- |
| **Administrateur** | Personne qui développe, déploie et configure le site hors de l’application. |
| **Modérateur** | Personne connectée qui gère le site et certains droits, sans accès aux réponses, scores ou résultats au seul titre de sa modération. |
| **Utilisateur** | Personne connectée qui peut notamment créer des jeux et lancer des sessions selon ses droits. |
| **Invité** | Personne qui utilise le site sans compte connecté. Elle peut participer à une session et consulter en lecture seule les jeux accessibles selon leurs paramètres de confidentialité. |
| **Propriétaire** | Personne ou groupe auquel appartient le jeu et dans le catalogue duquel il figure. Chaque jeu a un seul propriétaire. |
| **Responsables du groupe** | Membres dont l’appartenance donne le droit de gérer le groupe. Dans le groupe propriétaire, ils administrent aussi ses jeux collectifs. |
| **Confidentialité du jeu** | Choix public ou privé qui détermine la consultation dans le catalogue. |
| **Partage d’un jeu** | Droit de lecture seule ou de modification attribué à une personne pour un jeu individuel ou à un groupe pour un jeu collectif. |
| **Validation éditoriale** | Choix du propriétaire individuel ou des responsables du groupe propriétaire de protéger les modifications d’un jeu. Elle est distincte de l’état technique du jeu et de la validation d’un plugin. |
| **Animateur** | Personne qui lance et pilote une session. Le lancement d’une session nécessite un utilisateur connecté disposant des droits nécessaires. |
| **Participant** | Personne qui prend part à une session, avec ou sans compte. Dans une interface ludique, elle peut être appelée « joueur ». |
| **Participation** | Inscription d’une personne dans une session et données associées, notamment son pseudo, son état, ses réponses et ses résultats. Une personne peut avoir plusieurs participations dans une session. |
| **Participant attendu** | Participant pris en compte pour une activité ou un panneau donné. Une déconnexion technique ne le retire pas automatiquement des participants attendus. |
| **Retrait** | Action de l’animateur qui désactive une participation et cesse de l’attendre, tout en conservant ses données selon les règles de la session. |
| **Bannissement** | Action de l’animateur qui retire une participation, invalide son lien de reprise et supprime ses données de participation. Les repères temporaires de retour sont décrits dans le cadrage des échanges. |
| **Fusion de participations** | Rattachement de deux participations d’une même personne dans une session selon les conditions prévues par le cadrage des échanges. |

## Actions, résultats et conservation

| Terme | Signification |
| --- | --- |
| **Action** | Interaction transmise pendant la session, comme une réponse ou une commande de l’animateur. |
| **Événement en direct** | Action transportée dans une enveloppe technique commune. La structure et le sens de son contenu métier relèvent du plugin. |
| **Tentative de réponse** | Envoi ou modification d’une réponse. Le moteur enregistre chaque tentative admissible et la rattache à sa participation, à son étape et à son panneau. |
| **Collecte en direct** | Phase d’enregistrement des tentatives et de diffusion des événements aux écrans autorisés. |
| **Résolution** | Phase qui suit la collecte. Le backend du plugin interprète l’historique des tentatives et produit les résultats de l’activité. |
| **Réponse courante** | Réponse retenue selon les règles du plugin pour une participation et une activité. Elle relève du plugin. Le moteur ne la déduit pas de l’historique. |
| **Résultat** | Information produite par une activité ou une session, par exemple une note, un score ou une répartition de votes. |
| **Note** | Évaluation des réponses ou des compétences. Le plugin transmet une note obtenue et un maximum entiers ; le moteur les additionne séparément pour la note globale. |
| **Score** | Valeur utilisée par la mécanique du jeu, qui peut notamment tenir compte de la rapidité. Le plugin calcule le score entier de son étape. Le moteur additionne tels quels les scores d’étape validés et applicables. |
| **Restitution** | Présentation d’informations ou de résultats, comme une correction, un graphique ou un podium. En V1, le plugin d’une question présente lui-même ses résultats propres. |
| **Conservation des résultats** | Maintien de données d’une session après sa clôture, selon les choix autorisés et les règles applicables. La durée est configurée pour le site. |
| **Pseudonyme technique** | Libellé propre à la session, par exemple `player001`, utilisé dans les résultats conservés lorsque le participant refuse leur association à son identité. Un contenu opaque peut lui-même contenir des éléments identifiants. |
