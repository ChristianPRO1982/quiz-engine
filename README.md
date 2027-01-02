# Quiz Engine

Quiz Engine permet de composer des jeux à partir d’activités et d’animer des sessions en direct. Le moteur gère les données, les droits et le déroulement des sessions. Les plugins apportent les règles des activités et leurs panneaux.

Les contrats définissent les responsabilités et les échanges. Chaque composant choisit son implémentation dans ce cadre. Le déploiement vérifie la conformité technique au démarrage et le moteur préserve la continuité des sessions autant que possible.

Le socle de la refonte contient un accueil, les contrats et services de préparation et les migrations Alembic. La préparation est la première phase du développement du moteur. Le premier plugin sera développé à l’étape suivante.

- [Démarrage rapide](docs/DEMARRAGE_RAPIDE.md)
- [Charte architecturale](docs/CHARTE_ARCHITECTURALE.md)
- [Vision](docs/VISION.md) et [vocabulaire](docs/VOCABULAIRE.md)
- [Feuille de route](docs/ROADMAP.md) et [stack technique](docs/STACK_TECHNIQUE.md)
- [Contrats moteur–plugin](docs/contracts/README.md)
