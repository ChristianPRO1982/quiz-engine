# Cadrage des échanges moteur–plugin

Statut : document de travail pour les futurs contrats. Les contrats historiques restent inchangés ; ce document ne définit pas encore de schéma exécutable.

## Frontière des données

Le moteur impose le format et comprend la signification des **données universelles**. Les plugins peuvent les utiliser selon les permissions accordées. Premiers éléments identifiés : liste des joueurs, scores et notes. La note mesure les bonnes réponses ou les compétences évaluées, indépendamment du temps de réaction ; le score peut répondre à une logique de jeu différente. Les formules restent propres aux plugins. Une activité peut ne produire ni score ni note.

Le **contenu opaque** a une structure et une signification propres au plugin. Le moteur peut le transporter et, lorsque les règles de conservation l'autorisent, le stocker puis le restituer au plugin, sans en interpréter le sens. Ainsi il peut transporter une réponse « B » sans savoir si elle est correcte, ou une réponse libre sans en comprendre le sens métier. Opaque ne signifie ni chiffré ni illisible techniquement : le moteur peut manipuler son enveloppe et valider sa structure sans interpréter son contenu.

L'enveloppe commune doit fournir au moteur les informations nécessaires au routage, aux permissions, à la conservation et à l'effacement. La conservation n'est pas systématique : les choix de session et les règles de clôture de la vision s'appliquent également aux contenus opaques.

## Échanges à spécifier

1. **Moteur → plugin :** contexte et données universelles autorisées ; configuration propre au plugin et informations nécessaires à l'exécution ou à la reprise.
2. **Plugin → moteur :** données universelles produites, contenus opaques et métadonnées permettant de les gérer et de les distribuer.
3. **Moteur → plugin en cours d'activité :** actions des joueurs dans une enveloppe définie par le moteur, avec contenu propre au plugin ; événements de session et expiration de chronomètre. L'identité de l'acteur est établie par le moteur.
4. **Plugin → moteur en cours d'activité :** mises à jour pour les destinataires autorisés, demandes de chronomètre, signalement de conditions remplies et demandes de transition selon les règles à définir.

Ces échanges doivent aussi couvrir les actions de l'hôte et l'avancement individuel, sans supposer que tous les participants partagent un même panneau.

## Chronomètre

Le moteur est responsable du fonctionnement du chronomètre pendant l'activité. Le plugin peut demander son déclenchement et définir sa durée et les conséquences de son expiration. Le moteur signale l'expiration au plugin et exécute les transitions autorisées. Conformément à la vision, l'expiration change le panneau sans changer l'étape. Le contrat devra préciser les identifiants, l'annulation, les reprises, les doublons et l'ordre des événements concurrents.

## Points à décider

- Définir précisément les champs, unités et règles d'agrégation des scores et des notes, notamment quand plusieurs plugins produisent des résultats qui ne sont pas directement comparables. La mesure des compétences ne se réduit pas nécessairement à un nombre de bonnes réponses : ses modalités restent à préciser.
- Définir les données de joueurs accessibles à chaque plugin et à chaque destinataire, selon le principe du besoin de connaître.
- Définir la granularité et les métadonnées des contenus opaques afin de permettre l'effacement ou la pseudonymisation d'une personne sans devoir interpréter un bloc regroupant plusieurs personnes.
- Préciser le partage des responsabilités pour les transitions de panneau et d'étape, y compris la commande anticipée de l'hôte.
- Définir la reprise après interruption, l'ordre et la déduplication des actions, ainsi que les garanties du chronomètre.
- Éprouver les futurs contrats sur une slide, une question avec correction et une restitution de scores globaux, puis sur une activité à rythme individuel.

## Inventaire proposé des données universelles

Cet inventaire décrit les informations à normaliser, pas encore leurs champs définitifs ni leur présence systématique dans chaque message. Leur accès dépend du contexte et des permissions.

- **Réponse :** capsule reconnue par le moteur, associée au joueur et au contexte de l'activité. Sa valeur est du JSON dont le sens relève du plugin : `2`, `[1, 3]` et `[1, "des pâtes"]` sont des exemples possibles. Le moteur sait qu'une réponse existe et peut manipuler sa valeur JSON, sans en déduire la signification métier ni sa validité. La capsule doit distinguer une réponse absente d'une valeur JSON `null` si celle-ci est autorisée.
- **Joueur :** identifiant et pseudo utilisés dans la session ; **joueurs :** liste des joueurs accessibles dans le contexte considéré. L'identifiant de session ne suppose pas un compte.
- **Temps de réception :** horodatage attribué par le serveur à la réception de l'action du joueur. Les règles de référence temporelle, de précision et de traitement aux limites d'un chronomètre restent à définir.
- **Scores :** liste des scores produits pendant la partie, reliés au joueur et à leur origine ; leur format et leur agrégation restent à définir.
- **Notes :** liste des notes avec leur joueur, le plugin utilisé et les informations de chronomètre pertinentes. Les données nécessaires pour comprendre ou recalculer une note restent à définir avec le contrat de chaque plugin.
- **Identifiants :** identifiant du jeu et identifiant de la session ; le contexte d'étape et de panneau doit également permettre de rattacher chaque action à la bonne activité.
- **Capsule opaque :** JSON défini par le plugin, notamment sa configuration. Le moteur assure son stockage et sa restitution selon les règles de conservation applicables ; le plugin n'accède pas directement à la base.

Une capsule de réponse est une enveloppe universelle contenant une valeur opaque ; une capsule opaque de configuration est un autre usage du même principe. Leur stockage doit permettre les suppressions individuelles requises, y compris si une valeur contient des données personnelles.

### Recalcul et conservation

La note, l'identité du plugin et le chronomètre ne suffisent pas forcément à recalculer un résultat : selon l'activité, il peut aussi falloir la configuration, les réponses, l'ordre des événements et la version exacte du plugin. Les informations nécessaires et la possibilité de les conserver doivent être définies explicitement. Les règles d'effacement et les choix de conservation de la vision peuvent rendre le recalcul impossible après clôture ou expiration ; le contrat ne doit pas promettre un recalcul permanent.
