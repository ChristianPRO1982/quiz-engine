# Initialiser une étape de session

Statut : introduction à compléter.

Décrire les échanges par lesquels le moteur initialise le plugin avec la configuration figée et le contexte autorisé de l’étape de session.

Les données, les réponses, les erreurs et les conditions de cet échange restent à définir à partir du [cadrage des échanges](CADRAGE_ECHANGES.md).

## Moment de l’initialisation

Le moteur initialise le plugin au moment où son étape de session commence. Il lui transmet toute la configuration figée de cette étape, ainsi que l’identifiant de la session et celui de l’étape de session. Il transmet aussi la liste des participations lorsque la famille du plugin est autorisée à la recevoir. Le plugin termine sa préparation et retourne les trois panneaux au moteur dans une réponse unique confirmant sa réussite. Le moteur vérifie la présence des trois panneaux avant de poursuivre l’étape. Si l’un des panneaux manque, l’initialisation échoue. Si le plugin rencontre une erreur, il retourne un échec avec une explication et le moteur affiche une erreur à l’animateur. Si le plugin ne répond pas dans le délai prévu, le moteur signale également une erreur à l’animateur. Le délai est configurable dans `config.ini` et vaut 5 secondes par défaut.

En cas d’échec, l’animateur peut rafraîchir pour tenter de relancer l’initialisation. Il peut aussi passer à l’étape suivante ou arrêter la session. Ces deux dernières actions sont disponibles à tout moment.

## Premiers panneaux

Dans sa réponse d’initialisation réussie, le plugin transmet les trois panneaux initiaux au moteur : le **panneau principal** pour l’écran principal, le **panneau de contrôle** pour l’animateur et le **panneau joueur** pour les participants. Chaque panneau est un ensemble complet qui peut contenir des sous-panneaux, par exemple pour faire évoluer localement la vue d’un QCM à réponse définitive. Tous les panneaux doivent être responsives et s’adapter à la taille de leur écran.

Les étapes internes de l’initialisation peuvent être inscrites dans un journal technique pour le débogage.

## Participations pendant l’étape

Une nouvelle participation arrivée pendant l’étape attend dans le sas jusqu’à l’étape suivante. Une simple déconnexion laisse la participation existante attendue. Si l’animateur retire une participation, le moteur cesse de l’attendre. Si elle a déjà répondu à l’étape, sa réponse reste prise en compte. Sinon, le moteur signale sa non-participation à l’étape : elle est représentée par `null`, distinct de zéro. Le moteur gère ces changements de participation sans notifier au plugin chaque arrivée ou départ. Le format précis et les données associées à cette indication restent à définir.
