# Fournir un panneau et ses vues

Statut : en cours de définition.

## Échange

Le plugin fournit au moteur les panneaux de son activité et leurs vues. Le moteur utilise les mêmes règles de rendu pour l’[initialisation](engine-plugin_initialize.md) et les [panneaux suivants](engine-plugin_next_panel.md). Chaque vue s’adapte à son écran et peut contenir des sous-panneaux. Une vue et ses sous-panneaux forment une seule page HTML. Les sous-panneaux représentent des états de cette page.

Le plugin fournit le HTML, le CSS et le JavaScript de ses panneaux, séparément lorsque cela est possible. À chaque changement de panneau, il fournit à nouveau le HTML, le CSS et le JavaScript nécessaires au nouveau panneau. Un panneau peut utiliser le CSS et le JavaScript du site et ne pas nécessiter de CSS ou de JavaScript propre au plugin. Lors d’un changement de panneau, le moteur retire le CSS propre au panneau précédent et son JavaScript cesse de fonctionner. Les actions JavaScript encore en cours liées à ce panneau, notamment ses minuteurs et ses écoutes d’événements, sont arrêtées. Le mécanisme technique reste à définir. Le développement du plugin doit veiller à leur bon fonctionnement avec le moteur et les autres éléments de l’interface. Pour un même panneau de jeu, les participants reçoivent le rendu commun prévu par le plugin ; le moteur transmet à chaque participant uniquement les données individuelles qu’il est autorisé à recevoir. Le plugin peut calculer pour tous les joueurs des statistiques destinées à être partagées, y compris un affichage de tous les joueurs. Le moteur distribue ces informations selon les destinataires autorisés. Le plugin peut prévoir dans ses vues des emplacements pour afficher les données universelles autorisées.

La vue joueur peut évoluer localement sans changement du panneau commun, par exemple après une réponse définitive. Le moteur orchestre les transitions de panneaux et d’étapes. Le plugin peut aussi fournir le HTML des éléments propres au panneau pour le suivi de l’animateur.

## Nature du panneau

Chaque panneau déclare explicitement sa nature lorsqu’il est transmis au moteur, à l’initialisation comme lors d’une transition. La nature est indépendante de la famille et de la sous-famille du plugin, ainsi que du rôle éventuel du panneau dans la fin de l’étape.

| Propriété | Affichage simple | Interaction avec les joueurs | Restitution de résultats |
| --- | --- | --- | --- |
| Identifiant | `simple_display` | `player_interaction` | `results_display` |
| Chronomètre facultatif, en secondes entières | Oui | Oui | Oui, si le panneau est autorisé |
| Avancement manuel par l’animateur | Oui | Oui | Oui, si le panneau est autorisé |
| Avancement automatique à l’échéance | Oui | Oui | Oui, si le panneau est autorisé |
| Collecte des réponses | Non | Selon les droits et les paramètres du panneau | Non |
| Avancement après toutes les réponses attendues | Non | Sur demande du plugin et selon les règles de sa famille | Non |
| Délai tampon | Non | Selon le paramétrage | Non |
| Pré-chronomètre, sous-panneau de fin de temps et marge de réception | Non | Selon le contrat de chronométrage interactif | Non |
| Visibilité | Permissions ordinaires | Permissions ordinaires | Contrôle de la visibilité des résultats |
| Peut être le dernier panneau de l’étape | Oui | Oui | Oui |

Le [contrat de chronométrage](plugin-engine_request_timer.md) précise les règles applicables.

Le plugin est responsable de la déclaration. Le moteur applique les règles de la nature déclarée sans rechercher d’indices dans le HTML, le CSS, le JavaScript ou le contenu métier. Une restitution déclarée comme affichage simple constitue une erreur du plugin et reçoit le traitement de l’affichage simple.

## Visibilité des restitutions

Pour chaque panneau de nature « restitution de résultats », le plugin déclare aussi un type de restitution. Deux types sont possibles : **intermédiaire** pour les résultats affichés en cours de session et **finale** pour les résultats affichés à la fin de la session. Cette déclaration est distincte du statut de panneau de fin d’une étape. Ses identifiants techniques et sa représentation dans les échanges restent à préciser.

Pour les restitutions intermédiaires comme finales, l’écran principal suit les mêmes règles d’affichage automatique que les joueurs selon le [tableau des cinq modes](../VISION.md#paramètres-de-score-du-jeu-et-de-la-session).

Dans les modes interrogation et examen, le moteur communique au plugin le mode de jeu de la session et refuse les scores transmis selon le [contrat de publication](plugin-engine_publish_data.md). Lorsqu’une restitution est autorisée aux joueurs et à l’écran principal, le plugin adapte ses vues au mode de jeu : un panneau qui présente habituellement des notes et des scores y présente uniquement les notes. Le moteur applique les permissions aux données universelles et aux vues distribuées sans interpréter le contenu métier ou graphique du plugin.

Le moteur utilise la nature et le type de restitution déclarés pour décider de l’affichage selon le mode de jeu, sans exiger une déclaration des catégories d’informations contenues dans chaque vue. Il contrôle la livraison des vues avant leur transmission, à toute position dans l’étape, et applique les [paramètres de score de la session et les droits de l’écran de contrôle](CADRAGE_ECHANGES.md#paramètres-universels-de-score). Si la restitution est autorisée aux joueurs et à l’écran principal, le moteur active le panneau, distribue les vues autorisées et applique son éventuel chronomètre. Si elle leur est interdite, il transmet la restitution à l’écran de contrôle puis [demande immédiatement le panneau suivant](engine-plugin_next_panel.md#restitution-ignorée). Le calcul et la validation des résultats suivent le [contrat de publication](plugin-engine_publish_data.md), indépendamment de leur affichage.

L’animateur reçoit toujours la restitution sur son écran de contrôle, y compris en mode examen. En mode examen, le panneau de restitution de l’écran de contrôle est replié à chaque nouveau panneau de chaque étape.

### À arbitrer

Les identifiants techniques et la représentation du type de restitution dans les échanges restent à préciser.

## Vues par défaut

Une réponse valide associe chaque template fourni à son écran : écran principal, écran de contrôle ou écran joueur. Le plugin fournit un dictionnaire de données pour le rendu Jinja des templates qu’il transmet.

- Lorsqu’un panneau est activé, le moteur affiche la vue par défaut sur chaque écran autorisé dont le template est omis. La vue joueur par défaut est une vue d’attente. L’omission suffit à sélectionner la vue par défaut. Le filtrage d’une vue fournie reste distinct de son omission.
- Lorsque la réponse valide ne fournit aucun des trois templates ni désignation de panneau de fin, le plugin signale la fin de l’étape.
- Un [panneau de fin désigné](engine-plugin_finalize.md#validation-des-résultats-et-relance) peut ne fournir aucun template. Le moteur valide ses résultats et applique les règles de visibilité et de transition. Si une restitution est interdite aux joueurs et à l’écran principal, il suit les règles de [restitution ignorée](engine-plugin_next_panel.md#restitution-ignorée).
- Une réponse mal formée ou un template invalide constitue une erreur de plugin. Le moteur signale l’erreur à l’animateur selon le contrat de l’échange concerné.

## Contestation

Les contestations relèvent des familles qui permettent des actions des participants. Le moteur désactive le bouton par défaut pour chaque panneau. Lors du développement du plugin, chaque panneau qui en a besoin doit en demander explicitement l’affichage au moteur. Pendant la session, le moteur l’affiche uniquement dans la vue joueur qui le demande et si l’option est activée pour l’étape. Cette règle s’applique aussi à un éventuel panneau de correction ajouté par le plugin.

Le bouton permet au participant de signaler une contestation pour l’étape sans saisir de motif. Il peut l’annuler tant qu’un panneau qui affiche le bouton est en cours. Le [contrat de configuration](engine-plugin_configure.md#option-de-contestation) définit le réglage de l’étape.

Pendant la session, l’animateur peut consulter depuis sa vue de contrôle la liste des joueurs ayant maintenu une contestation, avec leur nom. Le rapport général les indique également.

À la clôture de la session, lorsqu’une contrainte d’anonymisation s’applique, la contestation concernée est entièrement supprimée : il ne reste aucune indication de cette contestation. Les autres contestations de l’étape sont conservées selon leurs propres règles ; le rapport indique que l’étape est contestée tant qu’au moins une contestation subsiste. La contestation ne bloque pas l’avancement : elle sert de repère ou de support à une discussion orale. Le [contrat de transition](engine-plugin_next_panel.md#échange) décrit l’information transmise au plugin et les corrections qu’il peut proposer.

Les modalités techniques d’effacement restent à définir.

### Exemple de QCM

Avec l’option de contestation activée pour l’étape, le plugin déclare l’affichage du bouton pour chaque panneau.

| Panneau | Bouton de contestation |
| --- | --- |
| Accueil | Absent |
| Jeu (QCM) | Affiché |
| Résultats (FIN 1) | Affiché |
| Correction (FIN 2) | Absent |

Après FIN 1, le moteur transmet le booléen de contestation dans sa demande de panneau suivant. Si au moins une contestation reste active, le plugin fournit FIN 2. Sinon, il indique qu’il a terminé l’étape.

## Reconnexion

Après une reconnexion, le moteur renvoie le panneau en cours si le navigateur le demande. Un simple signal de présence d’un navigateur qui possède déjà le panneau actuel ne déclenche pas son téléchargement. Si la session est passée à un autre panneau, le navigateur reprend au panneau actuel.

Pendant la collecte, l’écran principal et l’écran de contrôle peuvent recevoir un rejeu ordonné de l’historique de l’étape dans le périmètre autorisé par le [contrat des événements](engine-plugin_handle_action.md#diffusion-par-écran). Les mêmes règles valent pour l’envoi initial et pour le rejeu, y compris les restrictions du mode examen et l’effacement après bannissement. Le moteur délimite la portion rejouée et reprend le flux avec les événements ultérieurs, y compris ceux reçus pendant la resynchronisation. La vue doit pouvoir reconstruire son état sans omission ni double application et sans prendre un événement d’un ancien panneau pour un événement du panneau courant. Le protocole de reprise et ses repères restent à formaliser.

Le JavaScript du plugin reconstruit sa représentation à partir des événements et de la vue du panneau en cours. Le moteur ne conserve aucun état graphique propre au plugin et la reconnexion ne demande aucun appel à son backend pour refabriquer cet état. La session continue pendant cette opération. La reprise de la vue joueur suit le [contrat des actions](engine-plugin_handle_action.md#retour-au-participant).

## Défaillance d’affichage

Une animation ou un JavaScript du plugin peut échouer sans bloquer la réception, l’enregistrement des réponses, le chronomètre ni la résolution. Les autres écrans continuent autant que possible et la session ne se met pas automatiquement en pause. Le moteur signale une défaillance détectable sur l’écran de contrôle pour permettre à l’animateur d’intervenir. Si l’écran principal ne transmet plus la consigne de transition, le [secours du chronomètre](engine-plugin_timer_expired.md) s’applique.

## À préciser

Le format des panneaux et de leurs sous-panneaux, la livraison du HTML et du JavaScript, le mécanisme de gabarit, les permissions, les confirmations et la restauration des vues restent à définir.
