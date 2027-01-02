# Configurer une étape de jeu

Statut : en cours de définition.

Décrire comment le moteur obtient les possibilités de configuration d’un plugin et lui soumet la configuration d’une étape de jeu pour vérification.

Ce contrat spécifie la déclaration des champs, leur affichage, la vérification des valeurs et les corrections après une mise à jour. Il suit le [cadrage des échanges](CADRAGE_ECHANGES.md). Les interfaces et objets de préparation se trouvent dans [`preparation.py`](../../quiz_engine/contracts/preparation.py).

## Interface et données de configuration

Dans la [déclaration d’identification](engine-plugin_identify.md#déclaration-json), la propriété `configuration` contient un tableau `fields` qui décrit les champs de l’éditeur. Le tableau peut être vide si le plugin ne propose aucun champ. La description des champs est distincte des valeurs enregistrées pour une étape. Le JSON sert aussi à gérer la sauvegarde du paramétrage en base de données, dans une colonne PostgreSQL de type `jsonb`. Le stockage conserve les valeurs JSON, mais pas la mise en forme textuelle ni l’ordre des clés des objets. Les données propres au plugin constituent un contenu opaque pour le moteur.

Chaque plugin fournit ses traductions d’interface dans ses propres catalogues gettext, compilés dans son paquet Python sous `locales/<langue>/LC_MESSAGES/messages.mo`. Le moteur sélectionne le catalogue selon la langue du site pour les noms, descriptions, libellés, indications et messages d’erreur du plugin ; en l’absence de traduction, il conserve le texte fourni. Les identifiants, choix enregistrés et valeurs saisies restent inchangés. Le plugin prépare et livre ses fichiers `.mo` à partir de ses fichiers `.po` lors de sa construction.

Les vues de session de l’écran principal de l’animateur, de son poste de pilotage et des joueurs utilisent des templates fournis par le plugin. Le JSON de paramétrage ne sert pas à créer ces vues.

Le moteur construit l’interface à partir de la description JSON fournie par le plugin. À chaque ouverture d’une étape enregistrée, il transmet au plugin la configuration sauvegardée pour reconstruire l’interface de paramétrage.

### Format des champs

Chaque élément de `fields` est un objet avec `id`, `label` et `type`. Le moteur reconnaît les types suivants.

| `type` | Valeur | Propriétés propres au type |
| --- | --- | --- |
| `text` | Chaîne de 300 caractères maximum | `placeholder` facultatif. |
| `integer` | Entier JSON | Bornes inclusives `min` et `max` facultatives. |
| `checkbox` | Booléen JSON | Aucune. |
| `markdown` | Chaîne en [Markdown léger](../MARKDOWN_LEGER.md) | `placeholder` facultatif. Pas de limite de longueur propre à ce type. |
| `select` | Chaîne parmi les choix déclarés | `choices` est un tableau ordonné de chaînes distinctes. Si le moteur fournit une liste prédéfinie, `choice_source` la désigne à la place de `choices`. La source `session_labels` reprend les libellés de session configurés sur le site. |
| `canonical` | Valeur dont le format est défini par le moteur | `option` identifie une option du catalogue. Le catalogue comprend le chronomètre (`timer`), la contestation (`contest`) et le résultat final (`final_results`). |

Pour les champs propres au plugin, `required` est un booléen facultatif qui vaut faux par défaut. La valeur facultative `default` respecte le type et les contraintes du champ. La valeur sauvegardée est associée à l’identifiant du champ. Une clé absente représente une valeur non renseignée, ce qui est distinct de `false` ou de `0`.

Le moteur impose le format et les valeurs par défaut des champs canoniques. La contestation et le résultat final sont des booléens. Le champ `final_results` est déclaré dans le schéma du plugin et vaut `false` par défaut. Il désigne la restitution finale de la session. Quand il est activé, le moteur signale une incohérence si une étape suit cette restitution. Les panneaux de restitution intermédiaire propres à une activité, dont ses podiums intermédiaires, ne rendent pas cette étape finale. Le jeu reste sauvegardable. La valeur du chronomètre est un objet avec `enabled` (booléen), `duration_seconds` (entier strictement positif, obligatoire lorsqu’il est activé) et `buffer_seconds` (entier positif ou nul). Les valeurs par défaut de ce dernier suivent le [contrat de demande du chronomètre](plugin-engine_request_timer.md#paramètres-universels). Le plugin peut renseigner uniquement les paramètres autorisés pour chaque option. Une option canonique inconnue rend la déclaration invalide et fait échouer l’identification au démarrage.

La conservation des données relève des réglages généraux du jeu et de la session, conformément à la [vision](../VISION.md).

## Ordre des champs

Le plugin définit l’ordre des champs de l’éditeur dans une liste JSON. Le moteur affiche les champs dans l’ordre de cette liste. Utiliser une liste permet de préserver l’ordre avec le stockage PostgreSQL en `jsonb`, qui ne garantit pas l’ordre des clés d’un objet.

Modifier l’ordre des champs génère une nouvelle description JSON du plugin.

Chaque champ défini par le plugin possède un identifiant technique stable, distinct de son libellé affiché. Cet identifiant comporte de 1 à 40 caractères et utilise uniquement des lettres sans accent et des chiffres. Les underscores sont interdits. Toutes les combinaisons de majuscules et de minuscules sont autorisées. Il peut commencer par un chiffre et être composé uniquement de chiffres, comme `1`. Les exemples `helloworld`, `helloWorld`, `HelloWorld`, `HELLOWORLD` et `hELLOwORLD` sont valides. Le couple identifiant du plugin et identifiant du champ est unique. Pour vérifier cette unicité dans un plugin, le moteur compare les identifiants de champ sans tenir compte des majuscules et minuscules : `helloWorld` et `helloworld` désignent donc le même identifiant. L’écriture déclarée est conservée pour l’affichage et les échanges.

Le plugin peut déclarer un champ obligatoire. Le moteur affiche un astérisque à côté de son libellé.

La description JSON peut définir la valeur par défaut des champs et un texte indicatif (*placeholder*) lorsque cela convient au champ. À l’ouverture d’une nouvelle étape, le moteur applique les valeurs par défaut et affiche les placeholders fournis par le plugin. Un placeholder est une indication affichée et ne constitue pas une valeur renseignée.

Sans borne définie par le plugin, un champ numérique accepte tout entier que le système peut représenter et stocker. La représentation technique et ses limites pratiques restent à préciser.

## Affichage conditionnel des champs

### Champs canoniques du moteur

Le moteur définit les conditions d’affichage de ses champs canoniques. Lorsque l’option du chronomètre est cochée, il affiche la durée du compte à rebours et le délai tampon, en secondes. À la création du jeu, la durée prend par défaut la valeur prévue dans `config.ini`. Le moteur initialise le délai tampon selon le [contrat de demande du chronomètre](plugin-engine_request_timer.md#paramètres-universels) et conserve les valeurs déjà enregistrées. Lorsque l’option est décochée, ces deux champs sont masqués et leurs valeurs sont conservées. Si le créateur recoche l’option, il retrouve les durées qu’il avait saisies. Le [contrat de demande du chronomètre](plugin-engine_request_timer.md#paramètres-universels) définit la valeur initiale de la case selon la famille et le mode du jeu.

Le plugin peut déclarer plusieurs champs canoniques `timer`, chacun avec un identifiant stable et un libellé propre. Le moteur présente leurs réglages séparément et conserve chaque valeur sous l’identifiant du champ. En session, le plugin choisit le réglage associé à chaque panneau de son parcours, y compris lorsque celui-ci est dynamique. Chaque panneau peut demander une durée et des conditions de transition distinctes. Le délai tampon s’applique uniquement à un panneau d’interaction pour lequel le plugin demande l’avancement après toutes les réponses attendues. La forme exacte de l’association dans les échanges de session reste à préciser.

Pour chaque champ `timer`, le plugin peut déclarer les booléens `allows_answer_changes` et `advances_when_all_answered`, omis ou faux par défaut. Lorsque les deux sont vrais, le moteur initialise le délai tampon à 5 secondes ; sinon il l’initialise à zéro. Ces indications sont propres au réglage, pas à l’ensemble du plugin. Chaque panneau utilise au maximum un chronomètre officiel du moteur ; un plugin peut avoir d’autres mécanismes temporels internes. Les valeurs déjà enregistrées ne sont pas remplacées par ces valeurs initiales.

Par exemple, une étape peut proposer deux champs `timer` nommés « Durée de présentation » et « Durée de réponse ». Le créateur les règle séparément. Le plugin utilise ensuite le premier réglage pour son panneau de présentation et le second pour son panneau de réponse. Le dépôt fournira un exemple d’intégration de ces réglages et des libellés correspondants dans les vues. Cet exemple sera recommandé pour harmoniser les plugins et son utilisation sera facultative.

Le plugin peut demander un chronomètre officiel en choisissant une durée ou en utilisant la valeur par défaut du moteur. Il peut aussi déclarer ses propres champs pour paramétrer des chronomètres internes à son activité. Leur fonctionnement et leur affichage relèvent du plugin, conformément au [contrat de chronométrage](plugin-engine_request_timer.md#échange). L’affichage du chronomètre officiel utilise les éléments Jinja imposés par le moteur.

### Champs déclarés par le plugin

La description JSON peut conditionner la visibilité d’un champ à la valeur d’une case à cocher ou d’une liste déroulante. Seuls ces deux types de champs peuvent servir de condition. Le moteur évalue les conditions déclarées à l’ouverture de l’éditeur et lorsque le créateur modifie une valeur qui les commande. Un champ masqué à l’ouverture ou masqué à nouveau prend la valeur par défaut déclarée dans le JSON. S’il redevient visible, il affiche cette valeur plutôt que celle saisie avant son masquage.

Le champ facultatif `visible_if` contient une condition de la forme `{"field_id": "showHelp", "equals": true}`. Pour une liste déroulante, `equals` est une chaîne parmi ses choix. Le moteur vérifie à l’identification que le champ référencé existe, que le type de la valeur comparée est valide et que les dépendances ne forment pas de cycle. Lorsqu’un champ conditionnel n’a pas de valeur par défaut déclarée, le masquer remet sa valeur à l’état non renseigné.

## Option de contestation

Si le plugin prévoit au moins un panneau pouvant [afficher le bouton de contestation](plugin-engine_publish_panel.md#contestation), le moteur propose au créateur du jeu une option canonique dans le paramétrage de l’étape. Elle est cochée par défaut et le créateur peut la décocher. Si aucun panneau du plugin ne prévoit le bouton, l’option n’est pas affichée et sa valeur est désactivée.

## Vérification à la sauvegarde

Un jeu peut être sauvegardé même si une étape contient un champ obligatoire non renseigné. Il reste inutilisable tant que sa configuration est incomplète. À chaque sauvegarde du jeu, le moteur demande au plugin de vérifier les étapes nouvelles ou modifiées qui ne l’ont pas encore été. Modifier une étape ou changer la version déclarée de son plugin rend une nouvelle vérification nécessaire à la prochaine sauvegarde du jeu. Les étapes déjà vérifiées et non modifiées ne sont pas revérifiées.

Le moteur calcule l’état du jeu dans le catalogue à partir de ses étapes.

- **✔️ Valide** si toutes les étapes sont valides.
- **⚠️ Orange** si au moins une étape est à vérifier ou à corriger. Une vérification en attente après une mise à jour compatible peut être non bloquante selon les [règles de compatibilité](#compatibilité-après-un-changement-de-version). Un champ obligatoire manquant ou une configuration refusée bloque le lancement.
- **❌ Rouge** si le jeu utilise un plugin dévalidé ou supprimé. Cet état prime sur l’orange.

Un jeu existant peut conserver et sauvegarder une étape utilisant un plugin dévalidé après sa création. Il ne peut pas lancer de nouvelle session tant que ce plugin est dévalidé.

Pour vérifier une étape, le moteur transmet au plugin toute sa configuration. L’objet transmis contient une propriété `values` qui associe les identifiants de champ à leurs valeurs. Le moteur contrôle les types, les contraintes déclarées et les champs canoniques. Le plugin applique ses règles métier. Le résultat de vérification du plugin contient un tableau `errors`, vide si la configuration est acceptée. Une erreur contient un `code` technique stable en anglais et un `message` destiné au créateur. Elle peut aussi contenir un `field_id` pour identifier le champ concerné.

Lorsqu’une étape échoue à la vérification, le plugin renvoie toutes les erreurs détectées en une fois. Chaque erreur explique ce qu’il faut corriger. Pour une erreur liée à un champ, le plugin renvoie son identifiant technique et le moteur construit l’ancre HTML permettant d’y accéder. Le moteur affiche une liste flottante des erreurs et leur explication au-dessus du champ concerné lorsque celui-ci peut être identifié.

Si un plugin ne répond pas pendant la vérification, la sauvegarde du jeu reste possible. Le délai de réponse est configurable dans `config.ini` et vaut 5 secondes par défaut. Le jeu est indiqué comme « à corriger » et ne peut pas servir à lancer une session. Un modérateur peut consulter l’état des jeux et lancer une vérification en masse sur l’ensemble du site, éventuellement par lots.

## Compatibilité après un changement de version

Lors de la [reconstruction du registre](../MODELE_DONNEES.md#reconstruction-du-registre-au-démarrage), le moteur compare les versions selon le [contrat d’identification](engine-plugin_identify.md#version-du-plugin). Il conserve la version à laquelle la configuration correspond, la trace de sa dernière vérification et le caractère bloquant ou non de la vérification à effectuer.

| Évolution du plugin | Effet sur le lancement d’un jeu concerné |
| --- | --- |
| Version inchangée | Aucune nouvelle conséquence. Les vérifications et blocages en cours persistent. |
| Hausse mineure ou corrective dans la même version majeure | Avertissement avec vérification en attente. L’étape déjà vérifiée reste utilisable pendant l’attente si sa configuration n’a pas changé et si aucune autre règle ne bloque le lancement. |
| Changement de version majeure ou retour à une version antérieure | Avertissement et lancement bloqué jusqu’à une vérification réussie avec la version installée. |
| Transition d’une version libre non comparable vers le format actuel | Conservation du jeu et de sa configuration. Le lancement est bloqué jusqu’à une vérification réussie avec la version installée. |
| Plugin retiré ou dévalidé | Blocage selon les règles de disponibilité. L’entrée dans le registre technique et la décision du modérateur sont traitées séparément. |

Une mise à jour compatible ultérieure ne lève pas un blocage antérieur resté en attente. Un refus de configuration ou un échec de vérification applique les règles habituelles de correction. La vérification réussie de la configuration existante ou d’une correction proposée par le plugin lève le blocage de compatibilité. Le moteur applique ces règles à chaque étape et autorise le lancement du jeu lorsque toutes ses étapes satisfont les conditions requises.

L’API de préparation expose `plugin_compatibility_allows_launch` pour distinguer un avertissement compatible d’un blocage. Cette indication couvre la disponibilité et la compatibilité des plugins ainsi que l’ordre de la restitution finale ; elle ne remplace pas les autres contrôles nécessaires au lancement d’une session.

## Correction après mise à jour d’un plugin

Lorsqu’une configuration enregistrée devient incompatible avec une nouvelle version, le moteur peut demander au plugin une version corrigée automatiquement. Le moteur lui transmet un objet contenant la configuration sauvegardée dans `configuration` et la version du plugin à laquelle elle correspond dans `previous_version`. La conversion suit les règles du plugin. Le moteur vérifie la configuration proposée avec la nouvelle version avant de remplacer les données sauvegardées.

Si le plugin ne propose aucune correction ou si la correction échoue à la vérification, le moteur conserve la configuration sauvegardée. Le moteur indique l’étape en orange et y affiche les erreurs disponibles pour permettre au créateur de corriger les champs manuellement. Le jeu reste bloqué au lancement tant que sa configuration est incompatible.


## Portabilité des jeux et assistance à la préparation

### Responsabilités et contenu

Le moteur définit un format d’échange JSON commun, documenté, versionné et évolutif. Le format d’export est accepté par l’import pour une version et des plugins compatibles. Il décrit toutes les données nécessaires à la reconstruction fonctionnelle du jeu indépendamment de l’instance source : métadonnées et paramètres universels, étapes de jeu dans l’ordre, identifiants et versions des plugins utilisés, configurations et contenus propres à leurs activités. Les slides, questions, choix de réponse et règles de notation figurent dans les données du plugin concerné lorsque l’activité en a besoin. Les données propres aux plugins restent opaques pour le moteur.

L’export ne comprend ni données utilisateurs ou identité du propriétaire, ni droits d’accès, historiques de sessions ou résultats des participants. Les données produites par une session ne font pas partie du jeu exporté. Les contenus nécessaires à la reconstruction qui dépendent de ressources externes ou de fichiers doivent être traités par le format ; leur représentation et leur portabilité restent à définir.

Le moteur orchestre l’export et l’import, vérifie le format global et sa version, identifie les plugins requis et contrôle leur disponibilité et leur compatibilité. Chaque plugin fournit le contrat de ses données et vérifie leur validité métier. Le moteur ne déduit pas la signification d’une question ni ses règles de notation.

### Import et protection du jeu

L’import propose la création d’un jeu ou la mise à jour d’un jeu existant. L’utilisateur doit disposer des droits nécessaires à l’opération. La mise à jour respecte le verrou de modification du jeu. Le fichier ne transmet ni propriété ni droits : une mise à jour conserve ceux du jeu cible et les règles usuelles de propriété s’appliquent à une création.

Avant toute modification durable, le moteur vérifie la structure JSON, la version du format et les plugins requis, puis demande aux plugins concernés de valider leurs données. Les erreurs sont explicites et identifient le problème et, lorsque possible, l’étape ou le champ concerné. Si la lecture, une vérification, un plugin ou l’enregistrement échoue, aucune modification partielle du jeu existant ne subsiste. Les modalités de prise en charge d’un plugin indisponible ou dévalidé et des versions incompatibles restent à définir.

Cette validation préalable à l’import est distincte de la sauvegarde ordinaire d’un jeu incomplet dans l’éditeur. Un import ne remplace pas un jeu existant en cas d’échec. La façon de proposer une éventuelle correction avant une nouvelle tentative reste à définir.

### Prompt pour un LLM externe

Le moteur génère un prompt global à partir de la version du format, des contraintes et des plugins disponibles sur l’instance. Chaque plugin fournit les informations nécessaires à la compréhension et à la production de ses données, notamment leur structure, leurs contraintes et leurs règles métier utiles. Le mécanisme de fourniture, les versions compatibles et le contenu exact de ces informations restent à spécifier dans le contrat du plugin.

Pour créer un jeu, le prompt donne au LLM les éléments nécessaires à la production d’un JSON directement importable à partir des instructions de l’utilisateur. Pour modifier un jeu, l’utilisateur exporte son JSON, transmet le fichier et le prompt au LLM de son choix, formule ses demandes puis importe le JSON obtenu. Le moteur vérifie à nouveau tout fichier importé, quelle que soit son origine. La génération du prompt ne nécessite ni intégration à une API de LLM ni clé, abonnement ou fournisseur particulier.

### Décisions à préciser

- Structure exacte du fichier, version initiale, politique d’évolution et de migration entre versions.
- Représentation des ressources nécessaires au jeu, notamment fichiers et liens externes, et conditions de leur portabilité.
- Définition de la compatibilité des versions de plugins, traitement des plugins absents ou dévalidés et conversions possibles.
- Autorisations d’export et de création par import, ainsi que devenir des références entre étapes lors d’une mise à jour.
- Contrat précis des informations fournies par les plugins pour le prompt, et comportement lorsqu’elles sont absentes ou incomplètes.
- Messages d’erreur et parcours de correction, limites de taille, ainsi que coordination transactionnelle avec le verrou et les autres modifications.
