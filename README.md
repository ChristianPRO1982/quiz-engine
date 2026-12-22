# Quiz-Engine

🇬🇧 EN: Quiz-Engine is a free, open-source, modular and extensible engine for live interactive group experiences. It is under active development and currently in a documentation and design phase ahead of a rebuild.

Its intended uses include quizzes and knowledge activities, interactive presentations and live polls, multiplayer and strategic games, cooperative challenges, game theory and social simulations, collaborative workshops, and collective decision-making. These are possibilities for the ecosystem, not a list of implemented plugins.

**Play, learn, think and collaborate together.**

🇫🇷 FR: Quiz-Engine est un moteur libre, open source, modulaire et extensible pour des expériences interactives de groupe en direct. Il est en cours de développement, dans une phase de documentation et de conception en vue de sa refonte.

Il vise notamment les quiz et activités de connaissance, les présentations interactives et sondages en direct, les jeux multijoueurs et stratégiques, les défis coopératifs, la théorie des jeux et les simulations sociales, les ateliers collaboratifs et la prise de décision collective. Ces usages décrivent les possibilités de l’écosystème ; ils ne constituent pas une liste de plugins déjà implémentés.

**Jouer, apprendre, réfléchir et collaborer ensemble.**

## One engine. Multiple identities. Countless experiences. / Un moteur. Plusieurs identités. D’innombrables expériences.

🇬🇧 EN: Quiz-Engine aims to provide a common technical foundation for distinct applications. Deployments can have their own name, branding, visual identity, terminology, configuration, enabled plugins and activity templates. The same engine could support a scouting application and a professional application for workshops, training and team building. These deployment capabilities are goals, not a claim that all configuration is implemented today.

🇫🇷 FR: Quiz-Engine vise à fournir une base technique commune à des applications distinctes. Chaque déploiement pourra avoir son nom, sa marque, son identité visuelle, sa terminologie, sa configuration, ses plugins activés et ses modèles d’activités. Un même moteur pourrait ainsi servir à une application scoute et à une application professionnelle pour des ateliers, des formations et la cohésion d’équipe. Ces capacités sont des objectifs ; toutes les options de configuration ne sont pas encore implémentées.

## Design principles / Principes de conception

### The show must go on / Continuer autant que possible

🇬🇧 EN: Continuity is a fundamental objective for live sessions. Recoverable errors should be isolated, handled and reported clearly so that the host can continue where possible, including after a failed activity. Continuity must preserve security, data integrity and consistent results. A failure that prevents the engine from functioning must still stop it; for example, an invalid plugin declaration or a plugin that fails to start blocks engine startup.

🇫🇷 FR: La continuité est un objectif fondamental des sessions en direct. Les erreurs récupérables doivent être isolées, traitées et signalées clairement afin que l’animateur puisse poursuivre la session lorsque c’est possible, y compris après l’échec d’une activité. La continuité doit préserver la sécurité, l’intégrité des données et la cohérence des résultats. Une erreur qui empêche le moteur de fonctionner reste bloquante ; par exemple, une déclaration de plugin invalide ou un plugin qui ne démarre pas empêche le démarrage du moteur.

### Dumb engine, smart plugins / Moteur générique, plugins intelligents

🇬🇧 EN: The engine orchestrates; plugins define the activity. The engine manages sessions, participation, permissions, progress, timing, data, persistence and distribution, including real-time communication and aggregation of applicable scores. Plugins define activity logic, rules, player interactions, validation, result computation and their own panels and views. The engine remains agnostic to individual game mechanics and scoring rules. The [contracts](docs/contracts/README.md) define the boundary and remain the reference for details.

🇫🇷 FR: Le moteur orchestre ; les plugins définissent l’activité. Le moteur gère les sessions, les participations, les permissions, l’avancement, les chronomètres, les données, leur persistance et leur distribution, y compris les échanges en temps réel et l’agrégation des scores applicables. Les plugins définissent la logique de leurs activités, leurs règles, les interactions des joueurs, les validations, le calcul des résultats ainsi que leurs panneaux et leurs vues. Le moteur reste indépendant des mécaniques et des règles de score propres à chaque jeu. Les [contrats](docs/contracts/README.md) précisent cette frontière et font référence pour ses détails.

## Experience and values / Expérience et valeurs

🇬🇧 EN: A session can use three conceptual screens: a shared **main screen** for presentation and play, a **control screen** for host supervision and commands, and a responsive **player screen** for individual interactions. Participants can join without a mandatory account.

The project aims for free and open-source software without advertising, unnecessary tracking or data collection, or artificial usage restrictions. Accessibility, simplicity, reliability, fun, self-hosting and deployment independence guide its development. It is intended for youth groups and scouting movements, associations and communities, educators and trainers, friends and families, and professional teams.

🇫🇷 FR: Une session peut utiliser trois écrans : un **écran principal** partagé pour la présentation et le jeu, un **écran de contrôle** pour le suivi et les commandes de l’animateur, et un **écran joueur** adapté aux différents appareils pour les interactions individuelles. Les participants peuvent rejoindre une session sans créer de compte.

Le projet vise un logiciel libre et open source, sans publicité, suivi ou collecte de données inutiles, ni restrictions d’usage artificielles. Son développement est guidé par l’accessibilité, la simplicité, la fiabilité, le plaisir, l’auto-hébergement et l’indépendance du déploiement. Il s’adresse aux mouvements de jeunesse et scouts, associations et communautés, éducateurs et formateurs, groupes d’amis et familles, ainsi qu’aux équipes professionnelles.

## Project status and getting started / État du projet et démarrage

🇬🇧 EN: For local setup, migrations, translations and VPS preparation, see the [quick start guide](docs/DEMARRAGE_RAPIDE.md).

The target engine is being specified; its planned capabilities should not be assumed to be available. The repository also contains a historical application and a separate experimental multiple-choice prototype created before the current framing. The [roadmap](docs/ROADMAP.md) starts with contracts, followed by the preparation engine and a first slide plugin.

To run the current experiment, follow the [prototype instructions](rebuild/README.md). They cover prerequisites, a dedicated PostgreSQL database, installation, configuration, database initialization, local execution and tests. The prototype uses a single worker and does not implement the full target architecture. Its instructions apply to the prototype only; they are not deployment instructions for the planned engine.

The proposed stack is Python, FastAPI, Uvicorn, PostgreSQL, SQLAlchemy and Alembic, with HTML, CSS, native JavaScript, Jinja2 and WebSockets. PostgreSQL is required for the target architecture. Docker Compose and Traefik are planned for deployment; uv, pytest, coverage and Ruff support dependencies and quality. See the [technical stack](docs/STACK_TECHNIQUE.md) for the architecture and remaining decisions. The repository also contains historical [SQL migration documentation](db/migrations/sql/README.md); do not apply it to the prototype database without following the relevant implementation's instructions.

The planned standalone account mode is intended for small communities whose moderators know their members. For larger communities, use a dedicated identity provider such as Keycloak with email management.

🇫🇷 FR: Pour l’installation locale, les migrations, les traductions et la préparation du VPS, consulter le [guide de démarrage rapide](docs/DEMARRAGE_RAPIDE.md).

Le moteur cible est en cours de définition ; ses capacités prévues ne sont pas toutes disponibles. Le dépôt contient aussi une application historique et un prototype expérimental de QCM distinct, réalisé avant le cadrage actuel. La [feuille de route](docs/ROADMAP.md) commence par les contrats, puis prévoit le moteur de préparation et un premier plugin slide.

Pour lancer l’essai actuel, suivre les [instructions du prototype](rebuild/README.md). Elles décrivent les prérequis, une base PostgreSQL dédiée, l’installation, la configuration, l’initialisation de la base, l’exécution locale et les tests. Le prototype utilise un seul worker et ne met pas en œuvre toute l’architecture cible. Ses instructions s’appliquent uniquement au prototype ; elles ne constituent pas une procédure de déploiement du moteur prévu.

La stack proposée comprend Python, FastAPI, Uvicorn, PostgreSQL, SQLAlchemy et Alembic, ainsi que HTML, CSS, JavaScript natif, Jinja2 et WebSockets. PostgreSQL est requis pour l’architecture cible. Docker Compose et Traefik sont prévus pour le déploiement ; uv, pytest, coverage et Ruff servent aux dépendances et à la qualité. La [stack technique](docs/STACK_TECHNIQUE.md) décrit l’architecture et les décisions restantes. Le dépôt contient également une [documentation historique des migrations SQL](db/migrations/sql/README.md) ; ne pas l’appliquer à la base du prototype sans suivre les instructions de l’implémentation concernée.

Le mode de comptes autonomes prévu s’adresse aux petites communautés dont les modérateurs connaissent les membres. Pour les communautés plus larges, utiliser un fournisseur d’identité dédié comme Keycloak avec gestion des e-mails.

## Documentation

🇬🇧 EN: The project documentation is primarily in French:

- [Project vision](docs/VISION.md) and [glossary](docs/VOCABULAIRE.md)
- [Technical stack](docs/STACK_TECHNIQUE.md) and [roadmap](docs/ROADMAP.md)
- [Engine–plugin framing](docs/contracts/CADRAGE_ECHANGES.md) and [contracts](docs/contracts/README.md)
- Historical plugin documentation: [slide](quiz_engine/plugins/slide/README.md) and [multiple choice](quiz_engine/plugins/mcq/README.md)
- [Visual design and interactive mockups](docs/CHARTE_GRAPHIQUE.md#maquettes-consultables)
- [Prototype and its instructions](rebuild/README.md)
- [License](LICENSE)

🇫🇷 FR: La documentation du projet est principalement en français :

- [Vision du projet](docs/VISION.md) et [vocabulaire](docs/VOCABULAIRE.md)
- [Stack technique](docs/STACK_TECHNIQUE.md) et [feuille de route](docs/ROADMAP.md)
- [Cadrage moteur–plugin](docs/contracts/CADRAGE_ECHANGES.md) et [contrats](docs/contracts/README.md)
- Documentation historique des plugins : [slide](quiz_engine/plugins/slide/README.md) et [QCM](quiz_engine/plugins/mcq/README.md)
- [Charte graphique et maquettes interactives](docs/CHARTE_GRAPHIQUE.md#maquettes-consultables)
- [Prototype et ses instructions](rebuild/README.md)
- [Licence](LICENSE)
