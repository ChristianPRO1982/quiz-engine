# Configurer une étape de jeu

Statut : en cours de définition.

Décrire comment le moteur obtient les possibilités de configuration d’un plugin et lui soumet la configuration d’une étape de jeu pour vérification.

Les données, les réponses, les erreurs et les conditions de cet échange restent à définir à partir du [cadrage des échanges](CADRAGE_ECHANGES.md).

## Interface et données de configuration

Le plugin fournit une déclaration JSON qui comprend une partie canonique d’identification et une description permettant au moteur de créer l’interface de paramétrage de son étape. Les champs et la structure exacte restent à définir. Le JSON sert aussi à gérer la sauvegarde du paramétrage en base de données, dans une colonne PostgreSQL de type `jsonb`. Le stockage conserve les valeurs JSON, mais pas la mise en forme textuelle ni l’ordre des clés des objets. Les données propres au plugin constituent un contenu opaque pour le moteur.

Les vues de session de l’écran principal de l’animateur, de son poste de pilotage et des joueurs utilisent des templates fournis par le plugin. Le JSON de paramétrage ne sert pas à créer ces vues.

Le moteur construit l’interface à partir de la description JSON fournie par le plugin. À chaque ouverture d’une étape enregistrée, il transmet au plugin la configuration sauvegardée pour reconstruire l’interface de paramétrage. Les types de champs identifiés sont :

- Un champ texte limité à 300 caractères.
- Un champ numérique acceptant uniquement des nombres entiers négatifs, zéro ou positifs, avec un minimum et un maximum que le plugin peut définir.
- Une case à cocher pour une option propre au plugin.
- Un champ canonique pour une option commune, par exemple un chronomètre ou la conservation des données, selon les responsabilités et droits définis dans la vision. Le plugin déclare l’option qu’il souhaite utiliser. Le moteur impose et fournit le champ, son format et ses règles. Le plugin peut renseigner les paramètres prévus pour ce champ canonique, comme une valeur cochée ou non par défaut. Une option canonique inconnue du moteur rend la déclaration invalide et fait échouer l’identification du plugin au démarrage.
- Une zone de texte sans limite de longueur définie, acceptant le [Markdown léger](../MARKDOWN_LEGER.md).
- Une liste déroulante, alimentée par les valeurs prédéfinies du moteur lorsque prévues, ou par une liste définie lors de la création du plugin. Pour une liste définie par le plugin, les choix ne nécessitent pas de valeur technique distincte du texte affiché pour l’instant.

## Ordre des champs

Le plugin définit l’ordre des champs de l’éditeur dans une liste JSON. Le moteur affiche les champs dans l’ordre de cette liste. Utiliser une liste permet de préserver l’ordre avec le stockage PostgreSQL en `jsonb`, qui ne garantit pas l’ordre des clés d’un objet.

Modifier l’ordre des champs génère une nouvelle description JSON du plugin.

Chaque champ défini par le plugin possède un identifiant technique stable, distinct de son libellé affiché. Cet identifiant comporte de 1 à 40 caractères et utilise uniquement des lettres sans accent et des chiffres. Les underscores sont interdits. Toutes les combinaisons de majuscules et de minuscules sont autorisées. Il peut commencer par un chiffre et être composé uniquement de chiffres, comme `1`. Les exemples `helloworld`, `helloWorld`, `HelloWorld`, `HELLOWORLD` et `hELLOwORLD` sont valides. Le couple identifiant du plugin et identifiant du champ est unique. Pour vérifier cette unicité dans un plugin, le moteur compare les identifiants de champ sans tenir compte des majuscules et minuscules : `helloWorld` et `helloworld` désignent donc le même identifiant. L’écriture déclarée est conservée pour l’affichage et les échanges.

Le plugin peut déclarer un champ obligatoire. Le moteur affiche un astérisque à côté de son libellé.

La description JSON peut définir la valeur par défaut des champs et un texte indicatif (*placeholder*) lorsque cela convient au champ. À l’ouverture d’une nouvelle étape, le moteur applique les valeurs par défaut et affiche les placeholders fournis par le plugin. Un placeholder est une indication affichée et ne constitue pas une valeur renseignée.

Sans borne définie par le plugin, un champ numérique accepte tout entier que le système peut représenter et stocker. La représentation technique et ses limites pratiques restent à préciser.

## Option de contestation

Si le plugin prévoit au moins un panneau pouvant [afficher le bouton de contestation](plugin-engine_publish_panel.md#contestation), le moteur propose au créateur du jeu une option canonique dans le paramétrage de l’étape. Elle est cochée par défaut et le créateur peut la décocher. Si aucun panneau du plugin ne prévoit le bouton, l’option n’est pas affichée et sa valeur est désactivée.

## Vérification à la sauvegarde

Un jeu peut être sauvegardé même si une étape contient un champ obligatoire non renseigné. Il reste inutilisable tant que sa configuration est incomplète. À chaque sauvegarde du jeu, le moteur demande au plugin de vérifier les étapes nouvelles ou modifiées qui ne l’ont pas encore été. Modifier une étape ou changer la version déclarée de son plugin rend une nouvelle vérification nécessaire à la prochaine sauvegarde du jeu. Les étapes déjà vérifiées et non modifiées ne sont pas revérifiées. Le moteur tient également compte du statut des plugins pour déterminer l’état du jeu, qui est affiché : ✔️ si tout est valide ; ⚠️ avec un encadré orange si le jeu est « à vérifier » ou si des données sont incomplètes, notamment un champ obligatoire non renseigné ; ❌ avec un encadré rouge uniquement si le jeu utilise un plugin dévalidé ou supprimé. Un jeu existant peut conserver et sauvegarder une étape utilisant un plugin dévalidé après sa création. Il ne peut pas lancer de nouvelle session tant que ce plugin est dévalidé.

Pour vérifier une étape, le moteur transmet au plugin toute sa configuration.

Lorsqu’une étape échoue à la vérification, le plugin renvoie toutes les erreurs détectées en une fois. Chaque erreur explique ce qu’il faut corriger. Pour une erreur liée à un champ, le plugin renvoie son identifiant technique et le moteur construit l’ancre HTML permettant d’y accéder. Le moteur affiche une liste flottante des erreurs et leur explication au-dessus du champ concerné lorsque celui-ci peut être identifié.

Si un plugin ne répond pas pendant la vérification, la sauvegarde du jeu reste possible. Le délai de réponse est configurable dans `config.ini` et vaut 5 secondes par défaut. Le jeu est indiqué comme « à corriger » et ne peut pas servir à lancer une session. Au redémarrage du déploiement Docker, le moteur repère les plugins dont la version déclarée a changé et marque les étapes de jeu qui les utilisent comme nécessitant une vérification. Un modérateur peut consulter l’état des jeux et lancer une vérification en masse sur l’ensemble du site. Celle-ci traite les étapes marquées parce que leur plugin a changé, éventuellement par lots. Tant qu’une étape est marquée pour vérification, le jeu entier est « à vérifier » et ne peut pas lancer de nouvelle session. L’état du jeu dépend de chacune de ses étapes. Le mécanisme de comparaison et de conservation des versions reste à définir.

Si une configuration enregistrée n’est plus reconnue après une mise à jour du plugin, le moteur conserve les données enregistrées et affiche ⚠️. Il présente les erreurs disponibles dans la liste flottante afin d’aider à corriger l’étape.
