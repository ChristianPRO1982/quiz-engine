# Demander le panneau suivant

Statut : en cours de définition.

## Échange

Lorsque l’animateur demande « suivant », le moteur transmet la demande au plugin de l’étape en cours. Le plugin indique le panneau à afficher ou signale qu’il n’a plus de panneau. Le moteur vérifie et effectue la transition. Si le plugin n’a plus de panneau, le moteur passe à l’étape de session suivante.

À chaque demande de panneau suivant, le moteur transmet automatiquement au plugin toutes les données universelles actualisées que sa famille est autorisée à recevoir. Le plugin suit l’état d’avancement de son activité afin de déterminer le panneau à proposer. Les modalités de conservation et de reprise de cet état restent à définir.

Lorsque la [contestation](plugin-engine_publish_panel.md#contestation) est proposée et activée, chaque demande de panneau suivant inclut un booléen indiquant si au moins une contestation de l’étape est active. Il vaut faux en l’absence de contestation active, y compris si toutes ont été rétractées. Le moteur transmet ce signal sans nom de joueur. Le plugin décide comment l’utiliser. Il peut, par exemple, proposer un panneau de correction à l’animateur et republier une [liste complète de résultats](plugin-engine_publish_data.md).

Le plugin définit le parcours de son activité. Le moteur reste responsable de l’état de la session et des transitions. L’animateur peut demander de passer à l’étape suivante ou d’arrêter la session à tout moment, y compris si le plugin rencontre une erreur.

Tous les participants d’une session partagent le même panneau de jeu. Une vue joueur peut évoluer localement sans déclencher de transition de panneau. Les panneaux et leurs vues sont décrits dans [la fourniture des panneaux](plugin-engine_publish_panel.md).

## Commande « suivant »

Après un clic, le bouton « suivant » est désactivé et grisé pendant une seconde par défaut. Cette durée est configurable dans `config.ini`. Le bouton redevient actif à l’expiration de ce délai même si le plugin n’a pas encore répondu. Une commande distincte permet de passer directement à l’étape suivante en cas de problème avec le plugin. Une fenêtre avertit l’animateur du risque de perte de données et lui demande de confirmer avant le passage direct à l’étape suivante. Le moteur finalise les résultats de l’étape selon le [contrat de finalisation](engine-plugin_finalize.md). Les données ou résultats non transmis risquent d’être perdus. Les deux commandes ne sont pas placées côte à côte.

## Délai de réponse

Si le plugin ne répond pas dans le délai prévu, le moteur affiche « délai de réponse trop long » et encourage l’animateur à passer au panneau suivant. Une réponse tardive reste prise en compte tant que l’animateur n’a pas effectué d’action. Le délai suit le fonctionnement de l’[initialisation](engine-plugin_initialize.md), avec 5 secondes par défaut et une configuration dans `config.ini`.

Une réponse du plugin reçue après que le moteur est passé à une autre étape est ignorée.

Si le plugin signale une erreur au lieu de fournir le panneau suivant, le moteur laisse le panneau actuel affiché pendant que l’animateur décide quoi faire.

Si le chronomètre expire au même moment que l’animateur clique sur « suivant », le moteur effectue une seule transition de panneau.

## À préciser

Le format de la demande et de la réponse, les erreurs, les commandes anticipées, ainsi que l’ordre et la déduplication des événements concurrents restent à définir.
