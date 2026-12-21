# Terminer une étape de session

Statut : en cours de définition.

## Responsabilités

Le plugin indique au moteur lorsqu’il n’a plus de panneau. Le moteur vérifie et effectue la transition vers l’étape de session suivante. Le plugin ne modifie pas directement l’état de la session.

L’animateur peut passer à l’étape suivante ou arrêter la session à tout moment. Si l’animateur choisit de quitter directement l’étape pour passer à la suivante, la demande vise le passage à l’étape suivante. La dernière liste de résultats reçue pour l’étape est retenue et enregistrée lors du passage. Lorsque le moteur effectue le passage à l’étape suivante, il recalcule les notes et scores globaux à partir de cette dernière liste et des résultats des autres étapes. Les données ou résultats qui n’ont pas encore été transmis risquent d’être perdus. Une fenêtre avertit l’animateur du risque de perte de données et lui demande de confirmer avant le passage direct à l’étape suivante. Le moteur ferme la période de réception du panneau précédent selon les règles de chronomètre et de tolérance du [cadrage](CADRAGE_ECHANGES.md#ouverture-et-fermeture-des-réponses).

## Déroulement normal

Au passage du panneau de jeu au panneau suivant, le moteur transmet les données au plugin. Le panneau suivant, souvent un panneau de fin, calcule les résultats et les transmet au moteur. Lorsque l’animateur demande ensuite le panneau suivant, le moteur transmet cette demande au plugin. Si le plugin n’a plus de panneau, il indique qu’il a terminé son étape.

## Résultats et historique

Une étape peut se terminer sans note ni score. La famille du plugin définit les résultats qu’il est autorisé à produire et le développeur du plugin respecte ces règles. Par exemple, la famille présentation ne permet pas à une slide de produire une note ou un score.

Le plugin choisit quand il transmet ses résultats. Il peut les transmettre dans la réponse indiquant qu’il n’a plus de panneau, selon sa programmation. Le moteur n’impose pas ce moment.

Le moteur a déjà enregistré l’action du participant, sa réponse et le temps associé. Le plugin peut fournir une note sous la forme d’une valeur obtenue et d’un maximum `<n>/<m>`, ainsi qu’un score. Ces informations sont transmises comme données comprises par le moteur pour qu’il puisse les additionner aux totaux et les enregistrer dans l’historique détaillé.

L’historique détaillé comporte les informations d’audit utiles, notamment :

- Le timestamp.
- L’organisateur, si la session n’est pas anonyme.
- La version du jeu et celle du plugin.
- Le nombre de joueurs.
- Pour chaque joueur, son nom ou son pseudo si la session est anonyme, le temps, la note et le score.

La transmission, l’affichage et la conservation de ces informations suivent les permissions et les règles de la session. Le format précis et les champs d’audit complémentaires restent à définir.

À la fin de la session, le moteur enregistre aussi les résultats de l’étape en cours selon le [contrat de publication](plugin-engine_publish_data.md).

La fin d’une étape est distincte de la clôture de la session. À la clôture, le moteur affiche l’écran commun de fin et applique les règles de conservation et d’effacement.

## Absence de réponse du plugin

Si le plugin ne répond pas lorsqu’il doit terminer son étape, l’animateur peut attendre, rafraîchir pour que le moteur renvoie au plugin la même demande de passage au panneau suivant ou passer directement à l’étape suivante après l’avertissement et la confirmation de perte de données. Le moteur affiche un message de délai de réponse trop long selon le fonctionnement défini pour la [demande de panneau suivant](engine-plugin_next_panel.md#délai-de-réponse), avec un délai de 5 secondes par défaut configurable dans `config.ini`.

## À préciser

La nécessité d’un appel de clôture distinct, son contenu, le format des résultats et de l’historique, les erreurs et la gestion d’une interruption anticipée restent à définir. Le présent document ne présuppose pas de message technique supplémentaire.
