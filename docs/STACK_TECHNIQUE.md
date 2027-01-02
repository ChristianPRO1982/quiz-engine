# Stack technique

Ce document présente la stack de la refonte. Il accompagne la [vision](VISION.md), le [glossaire](VOCABULAIRE.md) et le [cadrage des échanges moteur–plugin](contracts/CADRAGE_ECHANGES.md). Les contrats de préparation disposent d’interfaces Python. Les formats des échanges de session restent à préciser.

La [charte architecturale](CHARTE_ARCHITECTURALE.md) fixe les principes dans lesquels s’inscrivent ces choix techniques.

L’application est conçue comme un monolithe modulaire Python, déployé sur un VPS. Un même backend sert le site, l’API et les connexions temps réel. Les plugins apportent leurs règles et leurs panneaux.

| Besoin | Technologie | Rôle |
| --- | --- | --- |
| Backend | Python, FastAPI, Uvicorn | API, sessions, permissions, orchestration et WebSockets |
| Données persistantes | PostgreSQL, SQLAlchemy, Alembic | Comptes, jeux, droits, résultats conservés et migrations |
| Frontend | HTML, CSS, JavaScript natif, Jinja2 | Pages du site, vues des plugins et interactions |
| Internationalisation | gettext, fichiers PO et MO, Babel | Extraction, traduction, compilation et sélection de la langue |
| Temps réel | WebSocket natif | Actions des participants et diffusion des changements |
| Déploiement | Docker Compose, Traefik | Conteneurs, HTTPS et routage |
| Dépendances et qualité | uv, pytest, coverage, Ruff | Dépendances reproductibles, tests et qualité du code |
| Versions | python-semantic-release | Versionnement, changelog et publication des releases |

## Backend et plugins

FastAPI sert les pages, les ressources statiques, l’API et les connexions WebSocket. Le moteur gère les sessions, les participations, les permissions, les chronomètres et la distribution des informations. Les plugins Python définissent les activités, leurs configurations, leurs règles et leurs vues.

Le moteur enregistre les tentatives au nom d’une participation. Le frontend du plugin interprète les événements autorisés pour l’affichage en direct. Le backend du plugin reçoit l’historique à la fermeture de chaque panneau de réponse. Les [contrats de session](contracts/README.md#session) décrivent la séparation de ces circuits.

PostgreSQL stocke les comptes, les jeux, leurs droits et les résultats dont la conservation est activée. SQLAlchemy fournit l’accès aux données et Alembic gère les migrations. Les données nécessaires pendant une session sans conservation sont effacées à sa clôture selon les règles de la vision.

## Frontend et temps réel

Les pages utilisent HTML, CSS, JavaScript natif et Jinja2. Un client JavaScript commun gère la connexion WebSocket, la reconnexion, l’envoi des actions et la réception des mises à jour. Les plugins fournissent les panneaux et le comportement de leurs vues.

Le panneau de jeu est commun aux participants d’une session. Une vue joueur peut évoluer localement, par exemple afficher une attente après un clic, sans changer le panneau commun. Le moteur transmet à chaque destinataire les seules données autorisées.

WebSocket transporte les [événements et confirmations techniques](contracts/engine-plugin_handle_action.md) entre le moteur et les écrans. Les autorisations sont appliquées côté serveur pour la diffusion comme pour le rejeu. Le client commun participe à la [reconnexion et à la resynchronisation](contracts/plugin-engine_publish_panel.md#reconnexion). Le frontend du plugin reconstruit sa vue et le moteur reste maître de l’état de la session.

FastAPI prend en charge les WebSockets et Traefik les achemine en WSS avec HTTPS. [WebSockets avec FastAPI](https://fastapi.tiangolo.com/advanced/websockets/) · [WebSockets avec Traefik](https://doc.traefik.io/traefik/expose/overview/)

La stack visée fonctionne sans Node.js pour construire ou lancer l’application. Playwright peut être utilisé pour les tests navigateur.

## Migrations et traductions

Les évolutions du schéma PostgreSQL sont livrées sous forme de fichiers de migration Alembic versionnés avec le code. Les migrations permettent de faire évoluer une base existante dans l’ordre prévu et sont vérifiées sur un schéma personnalisé, y compris pour la table de suivi Alembic. Aucune reprise des données historiques n’est prévue. PostgreSQL est administré en externe, y compris en mode autonome. Les paramètres de connexion sont configurés dans `.env` et le mot de passe est fourni par un secret fichier.

Tous les textes d’interface fournis par le moteur et les plugins sont prévus pour la traduction, y compris les libellés, messages et erreurs affichés. Babel et gettext servent à extraire les messages et à maintenir des catalogues `.po`, compilés en `.mo` pour l’exécution. La sélection de langue et les paramètres de présentation sont communs aux interfaces. Les données saisies par les créateurs et les participants restent des contenus du jeu ou de la session, distincts des traductions de l’interface. Les langues initiales sont le français et l’anglais. L’image compile les catalogues du moteur avec `pybabel compile -d quiz_engine/i18n/locales -D messages`. Chaque plugin compile et inclut ses propres catalogues dans son paquet comme indiqué par le [contrat de configuration](contracts/engine-plugin_configure.md#interface-et-données-de-configuration).

## Indépendance des sessions et évolution des workers

La cible est de 1 à 10 sessions simultanées, avec 5 à 20 participants par session. À la cible haute, compter jusqu’à 200 connexions joueur et 20 connexions supplémentaires pour les écrans principaux et de contrôle. Les performances sont à vérifier sur le VPS avec les plugins réels selon la [feuille de route](ROADMAP.md).

Chaque session possède son propre contexte d’exécution, notamment ses participations, son étape et son panneau actifs, ses chronomètres, ses actions en attente, ses résultats et ses erreurs. Deux sessions utilisant le même plugin isolent leurs états et évoluent indépendamment, y compris au sein d’un même worker. Le moteur fait autorité sur l’état de la session et ses transitions. Les confirmations et la déduplication relèvent du [contrat des actions](contracts/engine-plugin_handle_action.md).

La première version du moteur de session doit fonctionner avec un ou plusieurs workers Uvicorn. Le premier déploiement peut en utiliser un seul. À un instant donné, un seul worker est responsable de l’exécution d’une session. Il traite ses événements, pilote ses chronomètres et ses échanges avec le plugin actif. Un worker peut être responsable de plusieurs sessions.

Les connexions d’une même session peuvent arriver sur différents workers. Ceux qui ne sont pas responsables de la session transmettent les événements au worker responsable et distribuent les mises à jour aux connexions concernées. Si le worker responsable s’arrête, un autre worker tente automatiquement de reprendre la session. Si cette tentative échoue, l’animateur peut réessayer manuellement avant de décider d’arrêter la session. Les connexions et l’état gardés uniquement en mémoire disparaissent au redémarrage d’un worker. Les mécanismes de coordination, de partage des données et de reprise restent à définir. Redis reste une option si le mécanisme retenu en a besoin.

Lorsqu’un déploiement ne comporte qu’un seul worker, celui-ci tente également de reprendre automatiquement les sessions interrompues à son redémarrage.

Pendant la reprise après interruption du worker responsable, le chronomètre de la session est mis en pause afin de préserver le temps des participants. Une fois la restauration réussie, la session et son chronomètre reprennent automatiquement, sans confirmation de l’animateur. Le chronomètre reprend avec le temps restant au moment de l’interruption. La reprise de l’étape s’appuie notamment sur la dernière liste provisoire de notes et scores, selon le [contrat de publication](contracts/plugin-engine_publish_data.md). Les modalités de détection de l’arrêt et de restitution du temps restant sont à définir.

Une reconnexion de navigateur ou une erreur du JavaScript d’un plugin ne déclenche pas cette pause. Les tests devront inclure plusieurs sessions réellement simultanées et des réponses arrivant en rafale, notamment pour vérifier leur indépendance, les confirmations et la déduplication.

## Docker et VPS

Le déploiement reprend l’organisation de la stack qr-code du VPS :

- Une image applicative versionnée, construite avec les dépendances verrouillées par uv.
- Docker Compose pour les services et leur configuration.
- Le réseau externe `proxy` et les labels Traefik pour le routage.
- L’entrée `websecure`, HTTPS avec Let’s Encrypt et le port interne `8080`.
- Un conteneur applicatif exécuté par un utilisateur non privilégié et doté d’un endpoint de santé.
- Une connexion à PostgreSQL configurée pour l’environnement de déploiement.

L’image installe les dépendances à partir du fichier de verrouillage. [Utiliser uv avec Docker](https://docs.astral.sh/uv/guides/integration/docker/)

La mise en service d’un conteneur intervient après une seule campagne de [contrôles des plugins installés](contracts/engine-plugin_identify.md#contrôles-au-démarrage) et la validation de la [reconstruction du registre](MODELE_DONNEES.md#reconstruction-du-registre-au-démarrage). Le choix du mécanisme qui partage ce résultat entre les workers et conditionne leur disponibilité relève de l’implémentation du démarrage.

## Qualité et releases

uv gère l’environnement Python et les dépendances. pytest et coverage servent aux tests et à la mesure de couverture. Ruff vérifie le lint et le formatage. python-semantic-release gère les versions, le changelog et la publication des releases.

La CI/CD GitHub exécute les vérifications reproductibles du dépôt. Les parcours à couvrir comprennent les tests unitaires, contractuels, fonctionnels et d’intégration, les analyses statiques et la non-régression. Les futurs essais de session incluent plusieurs connexions WebSocket, la résilience, le rendu et la reconnexion dans le navigateur.

Le démarrage du conteneur contrôle les exigences techniques essentielles dans l’environnement effectivement déployé. Les contrôles restent simples, déterministes et proportionnés. Les tests de CI peuvent exercer ces contrôles, notamment l’agrégation des anomalies et le retour arrière PostgreSQL. La revue architecturale examine les responsabilités et l’intention des contrats, selon la [charte architecturale](CHARTE_ARCHITECTURALE.md#portée-des-contrôles).

## Versionnement des plugins

La version déclarée d’un plugin et ses effets sur les jeux suivent le [contrat d’identification](contracts/engine-plugin_identify.md#version-du-plugin) et le [contrat de configuration](contracts/engine-plugin_configure.md#compatibilité-après-un-changement-de-version). Les règles ci-dessous portent sur les commits et les releases du projet.

- L’ajout d’un plugin est un `feat` et la correction d’un plugin est un `fix`.
- Une modification est un `fix` ou un `feat` selon sa nature.
- Modifier l’identifiant technique stable d’un plugin constitue un `BREAKING CHANGE`.
- Ajouter ou modifier un plugin exigeant un changement fort du moteur ou susceptible de modifier les autres plugins constitue un `BREAKING CHANGE`.

Avant de supprimer un plugin, une requête de dépendance peut être passée manuellement sur la base de données maîtrisée. Si la requête est passée et indique qu’aucun jeu ne dépend du plugin, un message de commit non `BREAKING CHANGE` peut être utilisé. Si la requête n’est pas passée ou si elle révèle une dépendance, la suppression est signalée comme `BREAKING CHANGE`.

## Points à préciser

- La fourniture du HTML et du JavaScript des plugins, ainsi que la protection des données individuelles dans les vues.
- Les données temporaires nécessaires à la reprise d’une session après redémarrage.
- Les contrats de messages, de transitions, de chronomètre et de reconnexion.
- Les modalités d’accès à PostgreSQL sur le VPS et les migrations pour la nouvelle application.

## Contraintes de la base et des identités pour la refonte

PostgreSQL est obligatoire en développement, en test et en production, y compris pour les installations indépendantes qui respectent cette architecture. La compatibilité avec d’autres SGBD n’est pas recherchée. SQLAlchemy et Alembic utilisent un schéma PostgreSQL dédié, dont le nom est configuré dans `config.ini` : les objets applicatifs et la table de suivi des migrations appartiennent à ce schéma, sans recours implicite à `public`. La cohabitation de plusieurs applications dans une même base doit être possible. Les migrations et l’application devront être vérifiées avec un nom de schéma personnalisé. JSONB peut porter les configurations et contenus propres aux plugins, tandis que les données universelles restent relationnelles.

Le mode d’identité est configurable dans `config.ini` : autonome ou délégué à un fournisseur externe, notamment Keycloak via OpenID Connect. Une interface commune isole le moteur du fournisseur ; elle permet l’authentification, l’identification stable, la récupération du pseudonyme et, si nécessaire, de l’adresse e-mail, ainsi que la recherche des utilisateurs autorisés. Les jetons sont vérifiés selon le mécanisme utilisé. Le pseudonyme et l’adresse e-mail ne sont pas des identifiants stables. En mode externe, le fournisseur reste la référence des profils ; en mode autonome, les données d’identité et de profil sont isolées des données métier. Une indisponibilité du fournisseur ne signifie pas une suppression de compte et les interactions de jeu ne doivent pas nécessiter un appel systématique à celui-ci. Le rapprochement des comptes lors d’un changement de fournisseur reste à définir.

Le mode d’identité détermine comment les personnes se connectent. Le mode de stockage détermine où le moteur lit les utilisateurs, les groupes et leurs appartenances. Quiz-engine conserve un compte métier avec un identifiant interne stable, qu’il peut relier à l’identité externe. Les jeux, contributions, droits, sessions et résultats restent sous sa responsabilité. Le backend applique les droits de [propriété, confidentialité, partage et validation éditoriale](VISION.md#propriété-et-modification-des-jeux). Les effets de la suppression suivent le [modèle de données](MODELE_DONNEES.md#suppression-en-cascade). Les droits sur les jeux ne donnent pas automatiquement accès aux résultats.

Les trois modes sont prévus dans la configuration. Les parcours applicatifs de la préparation sont validés en mode autonome avec utilisateurs et groupes locaux.

| Utilisateurs | Groupes | Stockage utilisé par quiz-engine |
| --- | --- | --- |
| Locaux | Locaux | Comptes, groupes et appartenances dans le schéma dédié. |
| Partagés | Locaux | Utilisateurs lus dans `users.users`. Groupes et appartenances dans le schéma dédié. |
| Partagés | Partagés | Utilisateurs lus dans `users.users`. Groupes et appartenances utilisés directement dans `common`. |

Les groupes partagés exigent des utilisateurs partagés. Les appartenances de `common.g_group_user` référencent directement `users.users`. Dans l’intégration centralisée, Keycloak gère les identités et des scripts externes alimentent la table partagée `users.users`, lue par quiz-engine. Le schéma `common` est utilisé directement en lecture et en écriture pour gérer les groupes et leurs appartenances. La synchronisation alimente le référentiel partagé. Le compte métier local conserve le lien stable vers ce référentiel. Les règles de gestion des membres restent compatibles avec cARThographie, notamment le rôle `is_group_admin`. Les modalités d’intégration restent à préciser et à vérifier.
