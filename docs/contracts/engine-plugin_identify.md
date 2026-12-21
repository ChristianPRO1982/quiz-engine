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

Chaque plugin déclare obligatoirement une seule famille. Le moteur impose la liste des familles ainsi que leurs obligations canoniques et les données qu’il leur transmet. Par exemple, pour la famille présentation, le moteur ne transmet pas les données des utilisateurs. Un plugin de présentation peut présenter des slides, des sections, des images ou une vidéo YouTube en plein écran. Une famille inconnue rend la déclaration invalide et empêche le démarrage du moteur. Les obligations détaillées de chaque famille restent à définir.

La première formalisation des contrats prévoit plusieurs familles, sans se limiter à la famille présentation. Leur liste et les obligations propres à chacune restent à définir.

### Familles envisagées

Les noms retenus pour convenir aux contextes éducatifs, professionnels et ludiques sont :

- **Présentation** (`presentation`) : contenu sans interaction avec le public, comme une slide, une section, une vidéo YouTube ou de la musique.
- **Activité interactive** (`interactive_activity`) : interaction avec le public, notamment pour un jeu ludique ou une évaluation.
- **Contribution** (`contribution`) : travail collectif, comme un brainstorming, et activités de collecte, notamment formulaires, sondages et votes ; l’activité peut être ludique, mais son objectif est le travail ou la collecte plutôt que le jeu.
- **Restitution** (`restitution`) : présentation de résultats, notamment des scores ou des graphiques.

La famille contribution comprend notamment les sous-familles « collaboration » et « formulaire ». Les obligations techniques et les frontières entre familles restent à préciser.

Une famille sert à classer les plugins et détermine aussi les fonctionnalités et règles du moteur applicables, notamment les données universelles transmises et les retours attendus des plugins ou des joueurs. Une sous-famille sert uniquement au classement et hérite des règles de sa famille ; elle ne définit pas de règles supplémentaires pour le moteur. Chaque plugin déclare exactement une famille et peut déclarer zéro, une ou plusieurs sous-familles appartenant à cette famille. Les identifiants techniques et les autres éléments de développement sont rédigés en anglais ; les noms affichés peuvent être en français. Le moteur impose les identifiants et les noms des familles et des sous-familles ; le plugin déclare les identifiants choisis dans ce catalogue. Lors des vérifications au démarrage du déploiement Docker, un identifiant inconnu ou une sous-famille qui ne relève pas de la famille déclarée rend la déclaration invalide et bloque le démarrage du moteur. Le catalogue des sous-familles et les règles propres à chaque famille restent à définir.

Un plugin de la famille présentation peut fournir dans le panneau de contrôle de l’animateur des commandes propres à son activité, par exemple pour lancer une vidéo ou demander son affichage en plein écran. Le moteur achemine les actions autorisées vers le plugin ; celui-ci définit leur comportement. L’animateur peut aussi demander au moteur le passage au panneau suivant selon les règles de transition. Les modalités techniques du plein écran restent à définir.

Pour une activité de présentation, le plugin fournit un panneau dédié à l’écran des joueurs. Les participants ne lui envoient aucune action. Le plugin peut demander au moteur un chronomètre (compte à rebours) pour limiter la durée d’affichage et faire avancer automatiquement le panneau ; le moteur en assure le fonctionnement selon le contrat de chronomètre. Cette durée peut notamment rythmer une animation, par exemple laisser 30 secondes pour observer une image. Le plugin se limite à présenter du contenu et ne produit pas de données destinées à une activité ultérieure.

Un plugin d’activité interactive définit dans son code s’il produit une note ou un score. S’il ne transmet aucune information de note ou de score, le moteur ne modifie pas les totaux et ne journalise pas cette absence.

Pour une activité interactive, le moteur suit la complétude des réponses des joueurs attendus en vue du passage au panneau suivant. Il transmet au plugin la liste des participants lors de la demande du premier panneau et de chaque panneau suivant. Un retrait pris en compte est ainsi communiqué au plugin à la demande suivante. Une modification survenue quasiment en même temps que l’échange peut toutefois ne pas être propagée à temps ; une personne physiquement absente mais toujours présente informatiquement reste dans la liste.

Un plugin de la famille activité interactive ou contribution peut demander explicitement au moteur d’attendre les réponses de tous les joueurs en cours pour avancer. Le moteur suit les joueurs en cours, leurs réponses et leurs sorties connues ; lorsque tous ont répondu, il passe au panneau suivant, après le délai tampon si le plugin en a aussi déclaré un. Ces mécanismes sont fournis et exécutés par le moteur ; le plugin déclenche explicitement ceux qu’il utilise.

La présence du compte à rebours est cochée ou non par défaut selon la famille. Lorsque le paramétrage générique définit un examen, pour lequel le mode jeu ne peut pas être lancé, le compte à rebours est désactivé par défaut quelle que soit la famille. Il peut néanmoins être activé, notamment pour limiter le temps par question. Pour la famille activité interactive hors examen, le compte à rebours est activé par défaut. Pour les familles présentation, contribution et restitution, il est désactivé par défaut. Les modalités de configuration restent à préciser.

Les contestations relèvent des familles qui permettent des actions, plutôt que de la famille restitution. Le moteur fournit un bouton dédié que le plugin demande explicitement ; l’option correspondante est activée par défaut et le créateur du jeu peut la désactiver dans le paramétrage de l’étape lorsque le plugin propose la contestation. Il apparaît sur le dernier panneau de l’étape et permet au participant de signaler une contestation sans saisir de motif. Le participant peut annuler sa contestation tant que le dernier panneau est affiché. Pendant la session, l’animateur peut consulter depuis son panneau de contrôle la liste des joueurs ayant maintenu une contestation, avec leur nom. Le rapport général les indique également. À la clôture de la session, lorsqu’une contrainte d’anonymisation s’applique, la contestation concernée est entièrement supprimée : il ne reste aucune indication de cette contestation. Les autres contestations de l’étape sont conservées selon leurs propres règles ; le rapport indique que l’étape est contestée tant qu’au moins une contestation subsiste. La contestation ne bloque pas l’avancement : elle sert de repère ou de support à une discussion orale. À chaque demande de panneau suivant, le moteur transmet au plugin un booléen, sans nom de joueur, indiquant si au moins une contestation de l’étape est active. Il vaut faux si toutes les contestations ont été rétractées. Le plugin décide comment utiliser cette information. Le plugin peut alors proposer un fonctionnement adapté, éventuellement un nouveau panneau, et donner à l’animateur une gestion de l’étape permettant d’effectuer des corrections et de transmettre une nouvelle note et un nouveau score par joueur. Le calcul des résultats reste de la responsabilité du plugin. Les modalités de transmission, d’ajustement des résultats et d’effacement restent à définir.
