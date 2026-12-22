# Quiz-Engine

Quiz-Engine is a free, open-source, modular and extensible engine for live interactive group experiences. It is under active development and currently in a documentation and design phase ahead of a rebuild.

Its intended uses include quizzes and knowledge activities, interactive presentations and live polls, multiplayer and strategic games, cooperative challenges, game theory and social simulations, collaborative workshops, and collective decision-making. These are possibilities for the ecosystem, not a list of implemented plugins.

**Play, learn, think and collaborate together.**

## One engine. Multiple identities. Countless experiences.

Quiz-Engine aims to provide a common technical foundation for distinct applications. Deployments can have their own name, branding, visual identity, terminology, configuration, enabled plugins and activity templates. The same engine could support a scouting application and a professional application for workshops, training and team building. These deployment capabilities are goals, not a claim that all configuration is implemented today.

## Design principles

### The show must go on

Continuity is a fundamental objective for live sessions. Recoverable errors should be isolated, handled and reported clearly so that the host can continue where possible, including after a failed activity. Continuity must preserve security, data integrity and consistent results. A failure that prevents the engine from functioning must still stop it; for example, an invalid plugin declaration or a plugin that fails to start blocks engine startup.

### Dumb engine, smart plugins

The engine orchestrates; plugins define the activity. The engine manages sessions, participation, permissions, progress, timing, data, persistence and distribution, including real-time communication and aggregation of applicable scores. Plugins define activity logic, rules, player interactions, validation, result computation and their own panels and views. The engine remains agnostic to individual game mechanics and scoring rules. The [contracts](docs/contracts/README.md) define the boundary and remain the reference for details.

## Experience and values

A session can use three conceptual screens: a shared **main screen** for presentation and play, a **control screen** for host supervision and commands, and a responsive **player screen** for individual interactions. Participants can join without a mandatory account.

The project aims for free and open-source software without advertising, unnecessary tracking or data collection, or artificial usage restrictions. Accessibility, simplicity, reliability, fun, self-hosting and deployment independence guide its development. It is intended for youth groups and scouting movements, associations and communities, educators and trainers, friends and families, and professional teams.

## Project status and getting started

The target engine is being specified; its planned capabilities should not be assumed to be available. The repository also contains a historical application and a separate experimental multiple-choice prototype created before the current framing. The [roadmap](docs/ROADMAP.md) starts with contracts, followed by the preparation engine and a first slide plugin.

To run the current experiment, follow the [prototype instructions](rebuild/README.md). They cover prerequisites, a dedicated PostgreSQL database, installation, configuration, database initialization, local execution and tests. The prototype uses a single worker and does not implement the full target architecture. Its instructions apply to the prototype only; they are not deployment instructions for the planned engine.

The proposed stack is Python, FastAPI, Uvicorn, PostgreSQL, SQLAlchemy and Alembic, with HTML, CSS, native JavaScript, Jinja2 and WebSockets. PostgreSQL is required for the target architecture. Docker Compose and Traefik are planned for deployment; uv, pytest, coverage and Ruff support dependencies and quality. See the [technical stack](docs/STACK_TECHNIQUE.md) for the architecture and remaining decisions. The repository also contains historical [SQL migration documentation](db/migrations/sql/README.md); do not apply it to the prototype database without following the relevant implementation's instructions.

The planned standalone account mode is intended for small communities whose moderators know their members. For larger communities, use a dedicated identity provider such as Keycloak with email management.

## Documentation

The project documentation is primarily in French:

- [Project vision](docs/VISION.md) and [glossary](docs/VOCABULAIRE.md)
- [Technical stack](docs/STACK_TECHNIQUE.md) and [roadmap](docs/ROADMAP.md)
- [Engine–plugin framing](docs/contracts/CADRAGE_ECHANGES.md) and [contracts](docs/contracts/README.md)
- Historical plugin documentation: [slide](quiz_engine/plugins/slide/README.md) and [multiple choice](quiz_engine/plugins/mcq/README.md)
- [Visual design and interactive mockups](docs/CHARTE_GRAPHIQUE.md#maquettes-consultables)
- [Prototype and its instructions](rebuild/README.md)
- [License](LICENSE)

## Présentation en français

Quiz-Engine est un moteur libre, modulaire et extensible pour des expériences interactives de groupe en direct. Il vise aussi bien les quiz et présentations que les jeux, simulations, ateliers collaboratifs et activités de décision collective. Ces usages décrivent les possibilités envisagées ; ils ne sont pas tous implémentés. Le projet est en cours de cadrage avant sa refonte.

Un même moteur pourra servir de fondation à plusieurs applications, chacune avec son identité, sa terminologie, sa configuration et ses activités. Il peut ainsi convenir à des mouvements de jeunesse comme à des équipes professionnelles.

**Show must go on :** les erreurs récupérables sont isolées et signalées afin de poursuivre la session lorsque c’est possible, sans compromettre la sécurité, l’intégrité des données ni la cohérence des résultats. Une erreur qui empêche le moteur de fonctionner reste bloquante.

**Moteur générique, plugins intelligents :** le moteur orchestre les sessions, les participations, l’avancement et la distribution des informations. Les plugins définissent les règles de leurs activités, leurs interactions, leurs résultats et leurs panneaux. Les contrats précisent cette séparation des responsabilités.
