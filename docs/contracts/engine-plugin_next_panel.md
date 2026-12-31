# Demander le panneau suivant

Statut : en cours de définition.

## Échange

Le moteur transmet la demande de panneau suivant au plugin de l’étape en cours avec son motif. La réponse du plugin contient une liste de templates.

- Si la réponse valide fournit un panneau, elle déclare sa [nature](plugin-engine_publish_panel.md#nature-du-panneau) et ses paramètres effectifs. Le moteur applique les permissions, utilise les données de rendu Jinja et complète les écrans autorisés dont le template est omis avec leurs vues par défaut.
- Si le plugin désigne un panneau de fin, le moteur [valide les résultats](engine-plugin_finalize.md#validation-des-résultats-et-relance), y compris lorsqu’aucun template n’est fourni ou que la restitution est interdite aux joueurs et à l’écran principal. Les règles de visibilité et de transition restent applicables.
- Si la réponse valide ne contient aucun template ni désignation de panneau de fin, le plugin indique qu’il a terminé l’étape. Le moteur passe à l’étape suivante sans envoyer d’appel de finalisation au plugin.

Après la clôture de la collecte, la réponse peut aussi contenir une [liste complète de notes et scores](plugin-engine_publish_data.md). Une réponse qui ne contient pas cette liste conserve la dernière liste de résultats reçue pour l’étape.

À chaque demande de panneau suivant, le moteur transmet au plugin les données universelles actualisées que sa famille est autorisée à recevoir. Chaque transition qui ferme un panneau de réponse transmet en plus l’historique des tentatives enregistrées jusqu’à cette fermeture pour la [résolution](engine-plugin_finalize.md#déroulement-normal). Pendant l’ouverture d’un panneau de réponse, les tentatives en cours ne déclenchent pas d’évaluation. Le plugin suit l’état d’avancement de son activité afin de déterminer le panneau à proposer. Les modalités de conservation et de reprise de cet état restent à définir.

Lorsque la [contestation](plugin-engine_publish_panel.md#contestation) est proposée et activée, chaque demande de panneau suivant inclut un booléen indiquant si au moins une contestation de l’étape est active. Il vaut faux en l’absence de contestation active, y compris si toutes ont été rétractées. Le moteur transmet ce signal sans nom de joueur. Le plugin décide comment l’utiliser. Il peut, par exemple, proposer un panneau de correction à l’animateur et republier une [liste complète de résultats](plugin-engine_publish_data.md).

Le plugin détermine le parcours au fil des échanges. Il peut omettre un panneau facultatif ou choisir le suivant selon les résultats précédents. Le moteur découvre le nombre de panneaux, leur ordre et leurs embranchements au fil du parcours. Il reste responsable de l’état de la session et des transitions. L’animateur peut demander de passer à l’étape suivante ou d’arrêter la session à tout moment, y compris si le plugin rencontre une erreur.

Tous les participants d’une session partagent le même panneau de jeu. Une vue joueur peut évoluer localement sans déclencher de transition de panneau. Les panneaux et leurs vues sont décrits dans [la fourniture des panneaux](plugin-engine_publish_panel.md).

## Motif de la demande

Le moteur indique le déclencheur de la demande de panneau suivant.

| Motif | Déclencheur |
| --- | --- |
| Chronomètre terminé | La procédure de [fin du chronomètre](engine-plugin_timer_expired.md) déclenche la transition, y compris si le mécanisme de secours du moteur prend le relais de l’écran principal. |
| Toutes les réponses attendues ont été données | La condition d’avancement demandée par le plugin est remplie et le délai tampon éventuel est écoulé. |
| Panneau suivant demandé par l’animateur | L’animateur utilise la commande « suivant ». |
| Restitution ignorée | Le mode de jeu interdit la restitution aux joueurs et à l’écran principal. |

Si toutes les réponses attendues ont été réunies, la demande indique le moment où la condition a été satisfaite. Cette donnée reste distincte du motif de la transition. Le délai tampon n’est pas transmis au plugin. Par exemple, si toutes les réponses ont été réunies deux secondes avant l’échéance et que le délai tampon est de cinq secondes, le temps transmis pour la complétude est toujours celui correspondant à deux secondes avant l’échéance.

Le [saut d’étape](engine-plugin_finalize.md#saut-détape) est une commande distincte traitée directement par le moteur. Il ne déclenche aucune demande de panneau suivant auprès du plugin de l’étape sautée.

## Restitution ignorée

Lorsqu’une restitution est interdite aux joueurs et à l’écran principal, le moteur ne leur transmet pas ses vues. Il transmet la restitution à l’écran de contrôle, laisse son chronomètre inactif et demande immédiatement le panneau suivant au plugin, sans attendre que l’animateur ait eu le temps de la lire. Il traite successivement chaque réponse, y compris les résultats qu’elle publie selon le [contrat de publication](plugin-engine_publish_data.md). Il répète cet échange tant que les restitutions proposées sont interdites aux joueurs et à l’écran principal, sans délai d’affichage ni commande de l’animateur. Une réponse valide sans template ni désignation de panneau de fin met fin à l’étape, même si le dernier panneau proposé a été ignoré.

## Commande « suivant »

Après un clic, le bouton « suivant » est désactivé et grisé pendant une seconde par défaut. Cette durée est configurable dans `config.ini`. Le bouton redevient actif à l’expiration de ce délai même si le plugin n’a pas encore répondu. La commande de [saut d’étape](engine-plugin_finalize.md#saut-détape) est accessible séparément, notamment en cas de problème avec le plugin. Les deux commandes ne sont pas placées côte à côte.

## Navigation entre les étapes

Dans une étape, l’animateur peut seulement avancer d’un panneau à l’autre. Il peut avancer ou reculer entre les étapes. Lorsqu’il revient sur une étape dont les résultats sont validés, le moteur affiche son dernier panneau. Les notes et scores y suivent les [paramètres du jeu et de la session](../VISION.md#paramètres-de-score-du-jeu-et-de-la-session) et les règles du mode de jeu. La consultation ne rouvre pas la collecte. Une étape validée peut être relancée sur demande explicite de l’animateur.

La [relance d’une étape](engine-plugin_finalize.md#validation-des-résultats-et-relance) est une commande distincte de la navigation.

## Délai de réponse

Si le plugin ne répond pas dans le délai prévu, le moteur affiche « délai de réponse trop long » et encourage l’animateur à passer au panneau suivant. Une réponse tardive reste prise en compte tant qu’aucune intervention de l’animateur n’a remplacé ou annulé la demande. Le délai suit le fonctionnement de l’[initialisation](engine-plugin_initialize.md), avec 5 secondes par défaut et une configuration dans `config.ini`.

Le moteur ignore toute réponse devenue obsolète selon le [cadrage des réponses tardives](CADRAGE_ECHANGES.md#réponses-tardives-des-plugins).

Si le plugin signale une erreur ou renvoie une réponse invalide, le moteur signale l’erreur à l’animateur et laisse le panneau actuel affiché pendant que l’animateur décide quoi faire.

Si le chronomètre expire au même moment que l’animateur clique sur « suivant », le moteur effectue une seule transition de panneau.

## À préciser

Le format de la demande et de la réponse, les erreurs, les commandes anticipées, ainsi que l’ordre et la déduplication des événements concurrents restent à définir.
