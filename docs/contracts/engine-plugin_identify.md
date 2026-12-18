# Identifier un plugin

Statut : en cours de définition.

Décrire comment le moteur obtient l’identité, la famille et les capacités déclarées d’un plugin pour le découvrir et le rendre disponible.

Les données, les réponses, les erreurs et les conditions de cet échange restent à définir à partir du [cadrage des échanges](CADRAGE_ECHANGES.md).

## Déclaration JSON

Le plugin fournit une déclaration JSON contenant une partie canonique, lisible et exploitable par le moteur, et la description de son paramétrage. La partie canonique porte les informations d’identification et de famille. La structure exacte reste à définir avec le [contrat de configuration](engine-plugin_configure.md).

## Installation et disponibilité

L’administrateur ajoute les plugins au déploiement Docker. Leur installation nécessite un nouveau déploiement. Au démarrage, le moteur découvre automatiquement les plugins présents dans le déploiement. Tout plugin nouvellement installé est dévalidé par défaut. Un modérateur peut ensuite le valider ou le dévalider, notamment lorsqu’il présente un défaut. Un plugin dévalidé ne peut pas être ajouté à un jeu. Un jeu existant peut conserver une étape dont le plugin a été dévalidé après sa création. Le jeu peut être sauvegardé, avec ❌ signalant son état, mais ne peut pas servir à lancer une nouvelle session. Les sessions déjà lancées continuent autant que possible. Dans l’éditeur de jeu, les plugins dévalidés restent visibles en fin de liste avec un indicateur clair de leur statut. Une mise à jour du code du plugin conserve son statut de validation existant. Si un plugin présent dans un précédent déploiement est supprimé, le moteur démarre. Les jeux qui l’utilisent sont bloqués pour le lancement de nouvelles sessions et signalés par ❌ avec un encadré rouge.

## Identité

Chaque plugin possède un nom technique unique et stable, distinct de son nom affiché. Modifier cet identifiant constitue un changement incompatible signalé par `BREAKING CHANGE`. Si deux plugins déclarent le même identifiant technique, le moteur ne démarre pas. Une déclaration d’identification invalide, l’absence de réponse pendant son identification ou l’échec du démarrage d’un plugin empêche le démarrage du moteur. Le moteur inscrit dans les journaux le nom technique du plugin concerné et la raison de l’erreur, lorsque ces informations sont disponibles. Chaque caractère de l’identifiant technique appartient à l’une des trois catégories suivantes : lettres ASCII minuscules `a` à `z`, chiffres `0` à `9` ou underscore `_`. Par exemple : `multiple_choice` ou `quiz_2`. Il comporte au maximum 40 caractères et doit contenir au moins une lettre ou un chiffre. Il peut commencer par une lettre, un chiffre ou un underscore. Un identifiant composé uniquement d’underscores est invalide, tandis que `___________1` est valide. Les informations obligatoires restent à préciser.

Chaque plugin déclare obligatoirement un nom affiché de 200 caractères maximum. Il peut aussi fournir une description courte de 500 caractères maximum et une description complète sans limite de longueur définie. Les deux descriptions utilisent le [Markdown léger du projet](../MARKDOWN_LEGER.md).

## Version du plugin

Chaque plugin déclare une version textuelle libre, limitée à 12 caractères. Le moteur utilise l’identifiant technique et la version du plugin pour ses vérifications au redémarrage. Une version peut par exemple être `1.0.0` ou un libellé libre respectant cette limite. Si la version déclarée change, le moteur considère que le plugin a changé et marque les étapes de jeu qui l’utilisent pour vérification.

## Famille

Chaque plugin déclare obligatoirement une seule famille. Le moteur impose la liste des familles ainsi que leurs obligations canoniques et les données qu’il leur transmet. Par exemple, pour la famille lecture, le moteur ne transmet pas les données des utilisateurs. Un plugin de lecture peut présenter des slides, des sections, des images ou une vidéo YouTube en plein écran. Une famille inconnue rend la déclaration invalide et empêche le démarrage du moteur. Les obligations détaillées de chaque famille restent à définir.
