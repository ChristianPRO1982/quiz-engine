# Initialiser une étape de session

Statut : en cours de définition.

Décrire les échanges par lesquels le moteur initialise le plugin avec la configuration figée et le contexte autorisé de l’étape de session.

Le déroulement et les règles de réponse suivent le [cadrage des échanges](CADRAGE_ECHANGES.md). Le format des messages sera précisé lors de l’intégration du moteur de session.

## Moment de l’initialisation

Le moteur initialise le plugin au moment où son étape de session commence. Il lui transmet toute la configuration figée de cette étape, ainsi que l’identifiant de la session et celui de l’étape de session. Pour la demande du premier panneau, il transmet toutes les données universelles autorisées pour la famille du plugin, dont la liste des participations lorsque cette famille y a droit. Chaque participation comprend son identifiant, son pseudo de session, son score total et sa note totale. Pour les plugins de question, le détail des scores et des notes n’est pas nécessaire. Le moteur transmet également le nombre de participants de la session et celui de l’étape. La sortie ou le retrait d’un participant ne diminue pas le nombre de la session. Le nombre de l’étape diminue, au plus tard à l’étape suivante. Un bannissement diminue immédiatement le nombre de participants de la session suivi par le moteur. Lorsqu’un nouveau participant est accepté pendant une étape, le moteur augmente immédiatement le nombre de participants de la session. Le plugin ne reçoit pas ce changement dans le panneau en cours. Le moteur peut prendre en compte en direct les changements de participation pour avancer lorsque tous les participants attendus ont répondu, si le plugin a demandé cette condition d’avancement. La demande de panneau suivant transmet les nombres actualisés et, lorsque la famille y a droit, la liste actualisée des participations. La fusion de deux participations diminue de un le nombre de participants de la session. Le plugin termine sa préparation et renvoie une réponse unique. Le moteur vérifie cette réponse avant de poursuivre l’étape. Une réponse invalide fait échouer l’initialisation. Si le plugin rencontre une erreur, il retourne un échec avec une explication et le moteur affiche une erreur à l’animateur. Si le plugin ne répond pas dans le délai prévu, le moteur affiche « délai de réponse trop long » et encourage l’animateur à passer au panneau suivant. Une réponse arrivée après ce délai reste prise en compte tant qu’aucune intervention de l’animateur n’a remplacé ou annulé la demande, selon le [cadrage des réponses tardives](CADRAGE_ECHANGES.md#réponses-tardives-des-plugins). Le délai est configurable dans `config.ini` et vaut 5 secondes par défaut.

En cas d’échec, l’animateur peut rafraîchir pour tenter de relancer l’initialisation. Il peut aussi passer à l’étape suivante ou arrêter la session. Ces deux dernières actions sont disponibles à tout moment.

## Premiers panneaux

Le plugin déclare ses besoins de diffusion des événements en direct avec les vues concernées. Le moteur applique les [règles de diffusion par écran](engine-plugin_handle_action.md#diffusion-par-écran). La forme de cette déclaration reste à préciser.

Dans sa réponse d’initialisation réussie, le plugin fournit les templates initiaux, les données de rendu Jinja et, si un panneau est fourni, sa [nature](plugin-engine_publish_panel.md#nature-du-panneau) et ses paramètres effectifs. Les règles de visibilité et de vues par défaut sont les mêmes que pour les panneaux suivants. Une restitution initiale interdite déclenche immédiatement une [demande de panneau suivant](engine-plugin_next_panel.md#restitution-ignorée). Si les trois templates sont absents et que la réponse ne désigne pas de panneau de fin, le moteur termine l’étape sans afficher de panneau. Chaque vue s’adapte à son écran et peut évoluer localement dans un sous-panneau, par exemple après une réponse définitive à un QCM.

Les étapes internes de l’initialisation peuvent être inscrites dans un journal technique pour le débogage.

## Participations pendant l’étape

Une nouvelle participation arrivée pendant l’étape attend dans le sas jusqu’à l’étape suivante. Une simple déconnexion laisse la participation existante attendue. Si l’animateur retire une participation, le moteur cesse de l’attendre. Si elle a déjà répondu à l’étape, sa réponse reste prise en compte. Sinon, le moteur signale sa non-participation à l’étape : elle est représentée par `null`, distinct de zéro. Le moteur gère ces changements de participation pendant le panneau en cours ; les nombres actualisés sont transmis dans la demande de panneau suivant. Le format précis et les données associées à cette indication restent à définir.
