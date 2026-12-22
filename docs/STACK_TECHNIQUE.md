# Stack technique

Ce document présente la stack proposée pour la refonte. Il accompagne la [vision](VISION.md), le [glossaire](VOCABULAIRE.md) et le [cadrage des échanges moteur–plugin](contracts/CADRAGE_ECHANGES.md). Les contrats détaillés restent à définir.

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

Le moteur reçoit les tentatives et les transmet au plugin concerné. Le plugin les interprète et produit les résultats ou les mises à jour de son activité. Les données individuelles sont liées à une participation. Les échanges et responsabilités sont décrits dans le [cadrage des échanges](contracts/CADRAGE_ECHANGES.md).

PostgreSQL stocke les comptes, les jeux, leurs droits et les résultats dont la conservation est activée. SQLAlchemy fournit l’accès aux données et Alembic gère les migrations. Les données nécessaires pendant une session sans conservation sont effacées à sa clôture selon les règles de la vision.

## Frontend et temps réel

Les pages utilisent HTML, CSS, JavaScript natif et Jinja2. Un client JavaScript commun gère la connexion WebSocket, la reconnexion, l’envoi des actions et la réception des mises à jour. Les plugins fournissent les panneaux et le comportement de leurs vues.

Le panneau de jeu est commun aux participants d’une session. Une vue joueur peut évoluer localement, par exemple afficher une attente après un clic, sans changer le panneau commun. Le moteur transmet à chaque destinataire les seules données autorisées.

Pour une question en direct, le moteur diffuse le panneau de réponse. Le navigateur transmet les actions par WebSocket. Le moteur identifie la participation et transmet les tentatives au plugin. Le plugin produit ses mises à jour, que le moteur distribue aux vues autorisées.

FastAPI prend en charge les WebSockets et Traefik les achemine en WSS avec HTTPS. [WebSockets avec FastAPI](https://fastapi.tiangolo.com/advanced/websockets/) · [WebSockets avec Traefik](https://doc.traefik.io/traefik/expose/overview/)

La stack visée fonctionne sans Node.js pour construire ou lancer l’application. Playwright peut être utilisé pour les tests navigateur.

## Migrations et traductions

Les évolutions du schéma PostgreSQL sont livrées sous forme de fichiers de migration Alembic versionnés avec le code. Les migrations permettent de faire évoluer une base existante dans l’ordre prévu et sont vérifiées sur un schéma personnalisé, y compris pour la table de suivi Alembic. Aucune reprise des données historiques n’est prévue. PostgreSQL est administré en externe, y compris en mode autonome. Les paramètres de connexion sont configurés dans `.env` et le mot de passe est fourni par un secret fichier.

Tous les textes d’interface fournis par le moteur et les plugins sont prévus pour la traduction, y compris les libellés, messages et erreurs affichés. Babel et gettext servent à extraire les messages et à maintenir des catalogues `.po`, compilés en `.mo` pour l’exécution. La sélection de langue et les paramètres de présentation sont communs aux interfaces. Les données saisies par les créateurs et les participants restent des contenus du jeu ou de la session, distincts des traductions de l’interface. Les langues initiales, les catalogues des plugins et les commandes de compilation de la refonte restent à préciser.

## Sessions en cours

La première version doit fonctionner avec un ou plusieurs workers Uvicorn. Le premier déploiement peut n’en activer qu’un seul. Les connexions et états gardés uniquement dans la mémoire d’un worker disparaissent à son redémarrage. Les données nécessaires pour reprendre une session après interruption et les mécanismes de coordination entre workers restent à définir dans les contrats. [WebSockets et gestion en mémoire, FastAPI](https://fastapi.tiangolo.com/advanced/websockets/)

## Indépendance des sessions et évolution des workers

La cible exprimée est de 1 à 10 sessions simultanées, avec 5 à 20 participants par session. Les performances restent à vérifier sur le VPS et avec les plugins réels.

Chaque session possède son propre contexte d’exécution, notamment ses participations, son étape et son panneau actifs, ses chronomètres, ses résultats et ses erreurs. Deux sessions utilisant le même plugin évoluent indépendamment. Un problème dans une session ne doit pas perturber les autres. Cette indépendance logique n’impose pas un processus système par session.

La première version prend en charge plusieurs workers. Le premier déploiement peut en utiliser un seul. À un instant donné, un seul worker est responsable de l’exécution d’une session : il traite ses événements, pilote ses chronomètres et ses échanges avec le plugin actif. Un worker peut être responsable de plusieurs sessions.

Les connexions d’une même session peuvent arriver sur différents workers. Ceux qui ne sont pas responsables de la session transmettent les événements au worker responsable et distribuent les mises à jour aux connexions concernées. Si le worker responsable s’arrête, un autre worker tente automatiquement de reprendre la session. Si cette tentative échoue, l’animateur peut réessayer manuellement avant de décider d’arrêter la session. Les mécanismes de coordination, de partage des données et de reprise restent à définir.

Lorsqu’un déploiement ne comporte qu’un seul worker, celui-ci tente également de reprendre automatiquement les sessions interrompues à son redémarrage.

Pendant la reprise, le chronomètre de la session est mis en pause afin de préserver le temps des participants. Une fois la restauration réussie, la session et son chronomètre reprennent automatiquement, sans confirmation de l’animateur. Le chronomètre reprend avec le temps restant au moment de l’interruption. La reprise de l’étape s’appuie notamment sur la dernière liste provisoire de notes et scores, selon le [contrat de publication](contracts/plugin-engine_publish_data.md). Les modalités de détection de l’arrêt et de restitution du temps restant sont à définir.

Les tests devront inclure plusieurs sessions réellement simultanées et des réponses arrivant en rafale, notamment pour vérifier leur indépendance, les confirmations et la déduplication.

## Docker et VPS

Le déploiement reprend l’organisation de la stack qr-code du VPS :

- Une image applicative versionnée, construite avec les dépendances verrouillées par uv.
- Docker Compose pour les services et leur configuration.
- Le réseau externe `proxy` et les labels Traefik pour le routage.
- L’entrée `websecure`, HTTPS avec Let’s Encrypt et le port interne `8080`.
- Un conteneur applicatif exécuté par un utilisateur non privilégié et doté d’un endpoint de santé.
- Une connexion à PostgreSQL configurée pour l’environnement de déploiement.

L’image installe les dépendances à partir du fichier de verrouillage. [Utiliser uv avec Docker](https://docs.astral.sh/uv/guides/integration/docker/)

## Qualité et releases

uv gère l’environnement Python et les dépendances. pytest et coverage servent aux tests et à la mesure de couverture. Ruff vérifie le lint et le formatage. python-semantic-release gère les versions, le changelog et la publication des releases.

Les vérifications couvrent le moteur, les plugins et des parcours complets avec plusieurs connexions WebSocket. Des tests navigateur vérifient les vues et la reconnexion.

## Versionnement des plugins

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

Quiz-engine conserve ses propres représentations des utilisateurs, groupes et appartenances, avec des identifiants stables permettant leur rapprochement avec un référentiel externe. En mode autonome, il les gère directement ; en mode externe, le référentiel fait autorité et des routines externes peuvent alimenter et mettre à jour les représentations locales. Ces routines ne relèvent pas de quiz-engine et leurs modalités restent à définir. Les jeux, contributions, droits, sessions et résultats restent sous la responsabilité de quiz-engine. Un groupe ne possède pas de jeu et sa suppression ne supprime pas les jeux associés. Les droits sur les jeux ne donnent pas automatiquement accès aux résultats.

Ces contraintes cadrent la refonte ; elles ne décrivent pas nécessairement les migrations historiques ou le prototype déjà présents dans le dépôt.

Trois modes de stockage sont pris en charge : utilisateurs et groupes locaux, utilisateurs partagés avec groupes locaux, ou utilisateurs et groupes partagés. Les groupes partagés nécessitent des utilisateurs partagés : les appartenances de `common.g_group_user` référencent `users.users`. Les tables locales des utilisateurs et des groupes, proches de celles de cARThographie, sont dans le schéma dédié à quiz-engine. Les données partagées résident respectivement dans les schémas `users` et `common`. En mode autonome, quiz-engine reprend les structures et le fonctionnement des utilisateurs et des groupes de cARThographie comme base, dans son propre schéma. Les règles de gestion des groupes et de leurs membres restent compatibles avec cARThographie. Le rôle `is_group_admin` donne le droit de gérer les membres du groupe dans les deux modes. Dans l’intégration centralisée, Keycloak gère les utilisateurs en création, lecture, modification et suppression. Des scripts externes alimentent la table `users.users`, accessible en lecture seule aux applications, dont quiz-engine. Les applications liées de cARThographie utilisent le schéma `common` en lecture et écriture. Quiz-engine peut y créer, consulter, modifier et supprimer les groupes ainsi que gérer leurs appartenances, sans modifier les utilisateurs du référentiel partagé. La suppression d’un groupe ne supprime pas les jeux associés. Les modalités techniques de cette intégration restent à définir.
