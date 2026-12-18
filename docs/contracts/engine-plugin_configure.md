# Configurer une étape de jeu

Statut : introduction à compléter.

Décrire comment le moteur obtient les possibilités de configuration d’un plugin et lui soumet la configuration d’une étape de jeu pour vérification.

Les données, les réponses, les erreurs et les conditions de cet échange restent à définir à partir du [cadrage des échanges](CADRAGE_ECHANGES.md).

## Interface et données de configuration

Le plugin fournit une description JSON permettant au moteur de créer l’interface de paramétrage de son étape. Le JSON sert aussi à gérer la sauvegarde du paramétrage en base de données, dans un champ texte ou JSON dont le choix reste à préciser. Les données propres au plugin constituent un contenu opaque pour le moteur.

Les vues de session de l’écran principal de l’animateur, de son poste de pilotage et des joueurs utilisent des templates fournis par le plugin. Le JSON de paramétrage ne sert pas à créer ces vues.

Le moteur construit l’interface à partir de la description JSON fournie par le plugin. Les types de champs identifiés sont :

- Un champ texte de 300 caractères maximum.
- Un champ numérique acceptant les valeurs négatives, zéro et les valeurs positives, sans borne métier définie.
- Une case à cocher pour une option propre au plugin.
- Une case à cocher pour une option commune dont le moteur impose le format et les règles, par exemple un chronomètre ou la conservation des données, selon les responsabilités et droits définis dans la vision.
- Une zone de texte acceptant le [Markdown léger](../MARKDOWN_LEGER.md).
- Une liste déroulante, alimentée par les valeurs prédéfinies du moteur lorsque prévues, ou par une liste définie lors de la création du plugin.

Le plugin peut déclarer un champ obligatoire. Le moteur affiche un astérisque à côté de son libellé.

La description JSON peut définir la valeur par défaut des champs et un texte indicatif (*placeholder*) lorsque cela convient au champ.

La représentation technique et les éventuelles limites pratiques des nombres restent à préciser.

## Vérification à la sauvegarde

Un jeu peut être sauvegardé même si une étape contient un champ obligatoire non renseigné. Il reste inutilisable tant que sa configuration est incomplète. À chaque sauvegarde du jeu, le moteur demande au plugin de vérifier les étapes nouvelles ou modifiées qui ne l’ont pas encore été. Modifier une étape ou mettre à jour le code de son plugin rend une nouvelle vérification nécessaire à la prochaine sauvegarde du jeu. Les étapes déjà vérifiées et non modifiées ne sont pas revérifiées. Le moteur tient également compte du statut des plugins pour déterminer l’état du jeu, qui est affiché : ✔️ si tout est valide ; ⚠️ avec un encadré orange si le jeu est « à vérifier » ou si des données sont incomplètes, notamment un champ obligatoire non renseigné ; ❌ avec un encadré rouge uniquement si le jeu utilise un plugin dévalidé ou supprimé. Un jeu existant peut conserver et sauvegarder une étape utilisant un plugin dévalidé après sa création. Il ne peut pas lancer de nouvelle session tant que ce plugin est dévalidé.

Lorsqu’une étape échoue à la vérification, le plugin renvoie un message expliquant ce qu’il faut corriger, avec une ancre HTML permettant d’accéder à l’élément concerné.

Si un plugin ne répond pas pendant la vérification, la sauvegarde du jeu reste possible. Le jeu est indiqué comme « à corriger » et ne peut pas servir à lancer une session. Au redémarrage du déploiement Docker, le moteur repère les plugins dont le code a changé et marque les étapes de jeu qui les utilisent comme nécessitant une vérification. Un modérateur peut consulter l’état des jeux et lancer une vérification en masse sur l’ensemble du site. Celle-ci traite les étapes marquées parce que leur plugin a changé, éventuellement par lots. Tant qu’une étape est marquée pour vérification, le jeu entier est « à vérifier » et ne peut pas lancer de nouvelle session. L’état du jeu dépend de chacune de ses étapes. La méthode de détection des changements reste à définir.
