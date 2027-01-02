# Instructions pour les agents

Lorsqu’une étape de la feuille de route progresse, mettre à jour ses cases et son indicateur selon les règles de [docs/ROADMAP.md](docs/ROADMAP.md).

Développer la refonte à partir de la documentation et des maquettes validées, sans réintroduire l’ancienne application ni raccorder son code à la refonte. Consulter l’historique Git pour retrouver l’ancien développement.

Avant toute intervention significative sur le moteur, les plugins, les contrats, les communications, le cycle de vie des sessions ou des plugins et les mécanismes universels, lire la [charte architecturale](docs/CHARTE_ARCHITECTURALE.md) et les [contrats applicables](docs/contracts/README.md).

Identifier le propriétaire de chaque responsabilité concernée et respecter les circuits d’échange. Garder la logique métier des activités dans les plugins, préserver leur liberté d’implémentation et traiter le socle graphique comme une recommandation pour leurs vues. Tout changement de responsabilité ou de contrat exige un arbitrage préalable. Signaler les contradictions, les références concernées et leurs conséquences avant de proposer une résolution.
