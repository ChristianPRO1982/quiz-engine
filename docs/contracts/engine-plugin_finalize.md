# Terminer une étape de session

Statut : en cours de définition.

## Responsabilités

Le plugin indique la fin de l’étape par une réponse valide qui ne fournit aucun template à l’[initialisation](engine-plugin_initialize.md#premiers-panneaux) ou à la [demande du panneau suivant](engine-plugin_next_panel.md#échange). Cette réponse indique la sortie de l’étape. Pour une étape à résultats, la validation a lieu dès l’entrée dans le panneau de fin déclaré par le plugin. Le plugin ne modifie pas directement l’état de la session.

L’animateur peut demander de passer directement à l’étape suivante ou d’arrêter la session à tout moment.

## Saut d’étape

Pour une étape non validée, avant le saut, le moteur avertit l’animateur que les notes et scores de l’étape seront perdus, y compris ceux déjà reçus, et lui demande de confirmer. Une fois la commande confirmée, le moteur :

1. Ferme la réception pour le panneau en cours et quitte l’étape sans dernier appel au plugin.
2. Écarte la liste provisoire de notes et scores. Aucun résultat de l’étape sautée n’est enregistré ni ajouté aux totaux.
3. Inscrit le saut dans le journal de l’animation.
4. Appelle le plugin de l’étape suivante pour [initialiser son premier panneau](engine-plugin_initialize.md). Si le parcours est terminé, le moteur applique les règles de clôture.

## Déroulement normal

<<<<<<< HEAD
Au passage d’un panneau de collecte au panneau suivant, le moteur transmet les données autorisées au plugin selon les [règles de traitement des tentatives](engine-plugin_handle_action.md). Le backend du plugin résout les réponses et publie les résultats aux moments prévus par son activité, y compris lors de la production ou de la sortie d’un panneau de fin. Le moteur traite les résultats publiés même si la restitution associée est ignorée. La validation et la conservation applicables suivent le [contrat de publication](plugin-engine_publish_data.md).

Le dernier panneau peut être quitté sur commande de l’animateur ou par transition automatique, selon sa nature et ses paramètres. Une restitution finale interdite suit la [transition d’une restitution ignorée](engine-plugin_next_panel.md#restitution-ignorée). Dès que le plugin signale la fin de l’étape, le moteur finalise les résultats et passe à l’étape suivante ou applique les règles de clôture si le parcours est terminé.
=======
Le moteur clôture la collecte selon les conditions autorisées : expiration du chronomètre et de sa marge de réception, commande normale de l’animateur ou arrêt anticipé selon le [contrat du chronomètre](plugin-engine_request_timer.md#arrêt-anticipé). À chaque fermeture d’un panneau de réponse dans le déroulement normal, il remet au backend du plugin l’[historique ordonné](engine-plugin_handle_action.md#collecte-et-historique) des tentatives enregistrées jusqu’à cette fermeture. Le plugin peut alors produire une liste provisoire de résultats. L’entrée dans le panneau de fin valide la dernière liste applicable.

Le backend du plugin interprète les tentatives, applique ses règles métier, dont la détection de triche éventuelle, et produit les notes et résultats autorisés. Le moteur enregistre ces résultats et applique les [règles universelles de totalisation](plugin-engine_publish_data.md). Une réponse valide sans template indique ensuite la fin de l’étape. Le [saut d’étape](#saut-détape) garde son traitement distinct.

## Validation des résultats et relance

Le plugin désigne chaque panneau qui peut terminer l’étape et fournit les résultats de la résolution. Un parcours à branches peut avoir plusieurs panneaux de fin possibles. Pour l’exécution en cours, c’est l’entrée dans le panneau de fin effectivement atteint qui déclenche la validation. À l’entrée dans ce panneau, le moteur enregistre et valide les notes et scores applicables et recalcule les totaux de la session. Une étape validée ne peut être relancée que sur demande explicite de l’animateur. Le panneau de fin reste actif même si les paramètres et le mode de jeu masquent les notes et scores sur tous les écrans. Quitter une étape déjà validée par une commande de navigation laisse ses résultats dans les totaux. Un retour sur une étape validée affiche son dernier panneau selon le [contrat de transition](engine-plugin_next_panel.md#navigation-entre-les-étapes).

La relance démarre une nouvelle exécution au premier panneau de l’étape, qu’elle ait été validée ou non. Un retour par navigation ne constitue pas à lui seul une relance. Le moteur conserve les notes et scores de l’exécution précédente dans le journal selon les règles de conservation de la session. Dès la relance, le moteur rend les anciens résultats caducs et recalcule les totaux à partir des résultats des autres exécutions encore applicables. Les nouveaux résultats prennent leur place dans les totaux à l’entrée dans le panneau de fin de la nouvelle exécution. Les valeurs archivées ne participent plus aux totaux, même si la nouvelle exécution ne produit aucun résultat.
>>>>>>> c0fa3f1d19c4960204ae4d5a378aceb93c28a590

## Résultats et historique

Une étape peut se terminer sans note ni score. La famille du plugin définit les résultats qu’il est autorisé à produire et le développeur du plugin respecte ces règles. Par exemple, la famille présentation ne permet pas à une slide de produire une note ou un score.

Le [contrat de publication](plugin-engine_publish_data.md) fait référence pour le format et le traitement des résultats. La dernière liste applicable est validée à l’entrée dans le panneau de fin.

L’historique des tentatives est distinct de l’historique de résultats. Le plugin peut fournir une note sous la forme d’une valeur obtenue et d’un maximum `<n>/<m>`, ainsi qu’un score d’étape. Le moteur gère ces données universelles et leurs totaux selon le contrat de publication.

L’historique détaillé comporte les informations d’audit utiles, notamment :

- Le timestamp.
- L’organisateur, si la session n’est pas anonyme.
- La version du jeu et celle du plugin.
- Le nombre de joueurs.
- Pour chaque joueur, son nom ou son pseudo si la session est anonyme, le temps, la note et le score.

La transmission, l’affichage et la conservation de ces informations suivent les permissions et les règles de la session. Le format précis et les champs d’audit complémentaires restent à définir.

Si l’animateur arrête la session, le moteur ferme la collecte en cours sans demander au plugin de produire des résultats pour une étape non validée. Les éventuels résultats provisoires de cette étape restent hors du bilan. Seules les réponses prises en compte dans les résultats validés et toujours applicables contribuent au bilan et aux totaux. Le saut d’une étape suit la règle ci-dessus, y compris si cette étape est la dernière du parcours.

La fin d’une étape est distincte de la clôture de la session. À la clôture, le moteur affiche l’écran commun de fin et applique les règles de conservation et d’effacement.

## Absence de réponse du plugin

Si le plugin ne répond pas lorsqu’il doit terminer son étape, l’animateur peut attendre, rafraîchir pour que le moteur renvoie au plugin la même demande de passage au panneau suivant ou passer directement à l’étape suivante après l’avertissement et la confirmation de perte de données. Le moteur affiche un message de délai de réponse trop long selon le fonctionnement défini pour la [demande de panneau suivant](engine-plugin_next_panel.md#délai-de-réponse), avec un délai de 5 secondes par défaut configurable dans `config.ini`.

## À préciser

Le format des résultats et de l’historique ainsi que les erreurs restent à définir.
