# Terminer une étape de session

Statut : en cours de définition.

## Responsabilités

Le plugin indique la fin de l’étape par une réponse valide qui ne fournit aucun template à l’[initialisation](engine-plugin_initialize.md#premiers-panneaux) ou à la [demande du panneau suivant](engine-plugin_next_panel.md#échange). Cette réponse suffit pour que le moteur finalise l’étape et effectue la transition vers l’étape de session suivante. Le plugin ne modifie pas directement l’état de la session.

L’animateur peut demander de passer directement à l’étape suivante ou d’arrêter la session à tout moment.

## Saut d’étape

Avant le saut, le moteur avertit l’animateur que les notes et scores de l’étape seront perdus, y compris ceux déjà reçus, et lui demande de confirmer. Une fois la commande confirmée, le moteur :

1. Ferme la réception pour le panneau en cours et quitte l’étape sans dernier appel au plugin.
2. Écarte la liste provisoire de notes et scores. Aucun résultat de l’étape sautée n’est enregistré ni ajouté aux totaux.
3. Inscrit le saut dans le journal de l’animation.
4. Appelle le plugin de l’étape suivante pour [initialiser son premier panneau](engine-plugin_initialize.md). Si le parcours est terminé, le moteur applique les règles de clôture.

## Déroulement normal

Au passage d’un panneau de collecte au panneau suivant, le moteur transmet les données autorisées au plugin selon les [règles de traitement des tentatives](engine-plugin_handle_action.md). Le backend du plugin résout les réponses et publie les résultats aux moments prévus par son activité, y compris lors de la production ou de la sortie d’un panneau de fin. Le moteur traite les résultats publiés même si la restitution associée est ignorée. La validation et la conservation applicables suivent le [contrat de publication](plugin-engine_publish_data.md).

Le dernier panneau peut être quitté sur commande de l’animateur ou par transition automatique, selon sa nature et ses paramètres. Une restitution finale interdite suit la [transition d’une restitution ignorée](engine-plugin_next_panel.md#restitution-ignorée). Dès que le plugin signale la fin de l’étape, le moteur finalise les résultats et passe à l’étape suivante ou applique les règles de clôture si le parcours est terminé.

## Résultats et historique

Une étape peut se terminer sans note ni score. La famille du plugin définit les résultats qu’il est autorisé à produire et le développeur du plugin respecte ces règles. Par exemple, la famille présentation ne permet pas à une slide de produire une note ou un score.

Le [contrat de publication](plugin-engine_publish_data.md) fait référence pour le format et le traitement des résultats. Le plugin peut les transmettre dans la réponse indiquant qu’il n’a plus de panneau.

Le moteur a déjà enregistré l’action du participant, sa réponse et le temps associé. Le plugin peut fournir une note sous la forme d’une valeur obtenue et d’un maximum `<n>/<m>`, ainsi qu’un score. Ces informations sont transmises comme données comprises par le moteur pour qu’il puisse les additionner aux totaux et les enregistrer dans l’historique détaillé.

L’historique détaillé comporte les informations d’audit utiles, notamment :

- Le timestamp.
- L’organisateur, si la session n’est pas anonyme.
- La version du jeu et celle du plugin.
- Le nombre de joueurs.
- Pour chaque joueur, son nom ou son pseudo si la session est anonyme, le temps, la note et le score.

La transmission, l’affichage et la conservation de ces informations suivent les permissions et les règles de la session. Le format précis et les champs d’audit complémentaires restent à définir.

Si la session se termine alors qu’une étape est encore en cours, le moteur enregistre ses résultats selon le [contrat de publication](plugin-engine_publish_data.md). Le saut d’une étape suit la règle ci-dessus, y compris si cette étape est la dernière du parcours.

La fin d’une étape est distincte de la clôture de la session. À la clôture, le moteur affiche l’écran commun de fin et applique les règles de conservation et d’effacement.

## Absence de réponse du plugin

Si le plugin ne répond pas lorsqu’il doit terminer son étape, l’animateur peut attendre, rafraîchir pour que le moteur renvoie au plugin la même demande de passage au panneau suivant ou passer directement à l’étape suivante après l’avertissement et la confirmation de perte de données. Le moteur affiche un message de délai de réponse trop long selon le fonctionnement défini pour la [demande de panneau suivant](engine-plugin_next_panel.md#délai-de-réponse), avec un délai de 5 secondes par défaut configurable dans `config.ini`.

## À préciser

Le format des résultats et de l’historique, ainsi que les erreurs et la gestion technique d’une interruption anticipée, restent à définir.
