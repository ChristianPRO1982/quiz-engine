# Identifier un plugin

Statut : en cours de définition.

Décrire comment le moteur obtient l’identité, la famille et les capacités déclarées d’un plugin pour le découvrir et le rendre disponible.

Ce contrat spécifie la déclaration, le catalogue des familles et les règles de validation au démarrage. Il suit le [cadrage des échanges](CADRAGE_ECHANGES.md).

## Déclaration JSON

Le plugin fournit au moteur un objet JSON à l’identification. La déclaration réunit les propriétés communes ci-dessous et la description du paramétrage.

| Propriété | Type | Présence | Contenu |
| --- | --- | --- | --- |
| `id` | Chaîne | Obligatoire | Identifiant technique stable et unique du plugin. |
| `name` | Chaîne | Obligatoire | Nom affiché. |
| `version` | Chaîne | Obligatoire | Version déclarée du plugin. |
| `family` | Chaîne | Obligatoire | Identifiant de la famille dans le catalogue du moteur. |
| `subfamilies` | Tableau de chaînes | Facultative | Identifiants des sous-familles de la famille déclarée. L’omission équivaut à un tableau vide. |
| `short_description` | Chaîne | Facultative | Description courte. |
| `description` | Chaîne | Facultative | Description complète. |
| `configuration` | Objet | Obligatoire | Description des champs de l’éditeur selon le [contrat de configuration](engine-plugin_configure.md#interface-et-données-de-configuration). |

Le statut de validation par un modérateur relève du moteur. Le plugin ne le fournit pas dans sa déclaration.

## Installation et disponibilité

L’administrateur ajoute les plugins au déploiement Docker. Leur installation nécessite un nouveau déploiement. Au démarrage, le moteur découvre automatiquement les plugins présents dans le déploiement. Tout plugin nouvellement installé est dévalidé par défaut. Un modérateur peut ensuite le valider ou le dévalider, notamment lorsqu’il présente un défaut. Un plugin dévalidé ne peut pas être ajouté à un jeu. Un jeu existant peut conserver une étape dont le plugin a été dévalidé après sa création. Le jeu peut être sauvegardé, avec ❌ signalant son état, mais ne peut pas servir à lancer une nouvelle session. Les sessions déjà lancées continuent autant que possible. Dans l’éditeur de jeu, les plugins dévalidés restent visibles en fin de liste avec un indicateur clair de leur statut. Une mise à jour du code du plugin conserve son statut de validation existant. Si un plugin présent dans un précédent déploiement est supprimé, le moteur démarre. Les jeux qui l’utilisent sont bloqués pour le lancement de nouvelles sessions et signalés par ❌ avec un encadré rouge.

## Délai d’identification

Le moteur utilise le délai de réponse des plugins configuré par `plugin_response_seconds` dans `config.ini` (5 secondes par défaut). Si le plugin ne fournit pas sa déclaration dans ce délai, le moteur interrompt le démarrage de l’application et journalise l’échec en identifiant le plugin ou son point d’entrée.

## Identité

Chaque plugin possède un nom technique unique et stable, distinct de son nom affiché. Modifier cet identifiant constitue un changement incompatible signalé par `BREAKING CHANGE`. Si deux plugins déclarent le même identifiant technique, le moteur ne démarre pas. Une déclaration d’identification invalide, l’absence de réponse pendant son identification ou l’échec du démarrage d’un plugin empêche le démarrage du moteur. Le moteur inscrit dans les journaux le nom technique du plugin concerné et la raison de l’erreur, lorsque ces informations sont disponibles. Chaque caractère de l’identifiant technique appartient à l’une des trois catégories suivantes : lettres ASCII minuscules `a` à `z`, chiffres `0` à `9` ou underscore `_`. Par exemple : `multiple_choice` ou `quiz_2`. Il comporte au maximum 40 caractères et doit contenir au moins une lettre ou un chiffre. Il peut commencer par une lettre, un chiffre ou un underscore. Un identifiant composé uniquement d’underscores est invalide, tandis que `___________1` est valide.

Chaque plugin déclare obligatoirement un nom affiché de 200 caractères maximum. Il peut aussi fournir une description courte de 500 caractères maximum et une description complète sans limite de longueur définie. Les deux descriptions utilisent le [Markdown léger du projet](../MARKDOWN_LEGER.md).

## Version du plugin

Chaque plugin déclare une version textuelle libre, limitée à 12 caractères. Le moteur utilise l’identifiant technique et la version du plugin pour ses vérifications au redémarrage. Une version peut par exemple être `1.0.0` ou un libellé libre respectant cette limite. Si la version déclarée change, le moteur considère que le plugin a changé et marque les étapes de jeu qui l’utilisent pour vérification.

## Famille

Chaque plugin déclare obligatoirement une seule famille. Le moteur impose la liste des familles ainsi que leurs obligations canoniques et les données qu’il leur transmet. Par exemple, pour la famille présentation, le moteur ne transmet pas les données des utilisateurs. Un plugin de présentation peut présenter des slides, des sections, des images ou une vidéo YouTube en plein écran. Une famille inconnue rend la déclaration invalide et empêche le démarrage du moteur. Les obligations détaillées de chaque famille restent à définir.

La première formalisation des contrats prévoit plusieurs familles, sans se limiter à la famille présentation. Les obligations propres à chacune restent à préciser.

### Familles retenues

Les noms retenus pour convenir aux contextes éducatifs, professionnels et ludiques sont :

- **Présentation** (`presentation`) : contenu sans interaction avec le public, comme une slide, une section, une vidéo YouTube ou de la musique.
- **Activité interactive** (`interactive_activity`) : interaction avec le public, notamment pour un jeu ludique ou une évaluation.
- **Contribution** (`contribution`) : travail collectif, comme un brainstorming, et activités de collecte, notamment formulaires, sondages et votes ; l’activité peut être ludique, mais son objectif est le travail ou la collecte plutôt que le jeu.
- **Restitution** (`restitution`) : présentation de résultats, notamment des scores ou des graphiques.

### Catalogue initial des sous-familles

| Famille | Sous-famille | Identifiant |
| --- | --- | --- |
| Contribution | Collaboration | `collaboration` |
| Contribution | Formulaire | `form` |

Le catalogue initial ne contient pas de sous-famille pour les autres familles. Le moteur pourra enrichir le catalogue à mesure que de nouveaux plugins en auront besoin.

Une famille sert à classer les plugins et détermine aussi les fonctionnalités et règles du moteur applicables, notamment les données universelles transmises et les retours attendus des plugins ou des joueurs. Une sous-famille sert uniquement au classement et hérite des règles de sa famille ; elle ne définit pas de règles supplémentaires pour le moteur. Chaque plugin déclare exactement une famille et peut déclarer zéro, une ou plusieurs sous-familles appartenant à cette famille. Les identifiants techniques et les autres éléments de développement sont rédigés en anglais ; les noms affichés peuvent être en français. Le moteur impose les identifiants et les noms des familles et des sous-familles ; le plugin déclare les identifiants choisis dans ce catalogue. Lors des vérifications au démarrage du déploiement Docker, un identifiant inconnu ou une sous-famille qui ne relève pas de la famille déclarée rend la déclaration invalide et bloque le démarrage du moteur. Les règles propres à chaque famille restent à préciser.

Un plugin de la famille présentation peut fournir dans la vue de contrôle de l’animateur des commandes propres à son activité, par exemple pour lancer une vidéo ou demander son affichage en plein écran. Le moteur achemine les actions autorisées vers le plugin ; celui-ci définit leur comportement. L’animateur peut aussi demander au moteur le passage au panneau suivant selon les règles de transition. Les modalités techniques du plein écran restent à définir.

Pour une activité de présentation, le plugin fournit un panneau dédié à l’écran des joueurs. Les participants ne lui envoient aucune action. Le plugin peut demander au moteur un chronomètre (compte à rebours) pour limiter la durée d’affichage et faire avancer automatiquement le panneau ; le moteur en assure le fonctionnement selon le contrat de chronomètre. Cette durée peut notamment rythmer une animation, par exemple laisser 30 secondes pour observer une image. Le plugin se limite à présenter du contenu et ne produit pas de données destinées à une activité ultérieure.

Pour une activité interactive, la liste des participations est transmise au [premier panneau](engine-plugin_initialize.md) et à chaque [demande de panneau suivant](engine-plugin_next_panel.md). Un retrait pris en compte est communiqué à la demande suivante. Une modification quasiment simultanée à l’échange peut ne pas être propagée à temps. Une personne physiquement absente mais toujours présente informatiquement reste dans la liste.

Le [contrat de demande du chronomètre](plugin-engine_request_timer.md) décrit les réglages initiaux par famille et les règles de chronométrage selon la nature du panneau. La [nature](plugin-engine_publish_panel.md#nature-du-panneau) est déclarée pour chaque panneau transmis en session. Le [contrat de publication](plugin-engine_publish_data.md) définit les règles relatives aux notes et aux scores. Les familles qui acceptent des actions des participants peuvent proposer la [contestation](plugin-engine_publish_panel.md#contestation).
