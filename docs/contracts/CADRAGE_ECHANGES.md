# Cadrage des échanges moteur–plugin

Utiliser le [glossaire du projet](../VOCABULAIRE.md) pour les termes métier employés dans le cadrage et les futurs contrats.

Statut : document de travail pour les futurs contrats. Ce document ne définit pas encore de schéma exécutable.

## Frontière des données

Le moteur impose le format et comprend la signification des **données universelles**. Les plugins peuvent les utiliser selon les permissions accordées. Premiers éléments identifiés : liste des joueurs, scores et notes. La note mesure les bonnes réponses ou les compétences évaluées, indépendamment du temps de réaction ; le score peut répondre à une logique de jeu différente. Les formules restent propres aux plugins. Une activité peut ne produire ni score ni note.

Le **contenu opaque** a une structure et une signification propres au plugin. Le moteur peut le transporter et, lorsque les règles de conservation l'autorisent, le stocker puis le restituer au plugin, sans en interpréter le sens. Ainsi il peut transporter une réponse « B » sans savoir si elle est correcte, ou une réponse libre sans en comprendre le sens métier. Opaque ne signifie ni chiffré ni illisible techniquement : le moteur peut manipuler son enveloppe et valider sa structure sans interpréter son contenu.

L'enveloppe commune doit fournir au moteur les informations nécessaires au routage, aux permissions, à la conservation et à l'effacement. La conservation n'est pas systématique : les choix de session et les règles de clôture de la vision s'appliquent également aux contenus opaques.

## Exclusivité des échanges

Les contrats définissent le protocole entre le moteur et un plugin. Le moteur échange avec un seul plugin à la fois. Au sein d’une même session, les échanges simultanés avec plusieurs plugins et les échanges directs entre plugins sont interdits. Les sessions sont indépendantes et peuvent chacune échanger avec leur plugin simultanément. Un contenu opaque peut être transmis en deux échanges successifs : un plugin le confie au moteur, puis le moteur le transmet à un autre plugin autorisé. Les contrats doivent prévoir cette possibilité et son transport. La façon dont les plugins utilisent ce contenu relève de leur code et reste à définir. Les plugins peuvent aussi recevoir du moteur les données universelles auxquelles ils sont autorisés.

## Échanges à spécifier

1. **Moteur → plugin :** contexte et données universelles autorisées ; configuration propre au plugin et informations nécessaires à l'exécution ou à la reprise.
2. **Plugin → moteur :** données universelles produites, contenus opaques et métadonnées permettant de les gérer et de les distribuer.
3. **Moteur → plugin en cours d'activité :** actions des joueurs dans une enveloppe définie par le moteur, avec contenu propre au plugin ; événements de session et expiration de chronomètre. L'identité de l'acteur est établie par le moteur.
4. **Plugin → moteur en cours d'activité :** mises à jour pour les destinataires autorisés, demandes de chronomètre, signalement de conditions remplies et demandes de transition selon les règles à définir.

### Organisation des contrats

Les [fichiers de contrats](README.md) regroupent les échanges par mécanisme. Leur nom indique l’initiateur, le destinataire et l’objectif. Chaque fichier décrit aussi les réponses à l’échange.

```mermaid
sequenceDiagram

    actor Maitre du jeu
    actor Joueur
    participant Moteur@{ "type" : "control" }
    participant Plugin

    Maitre du jeu->>Moteur: lancement d'une session
    Moteur->>Plugin: appel
    Moteur-->>Plugin: + données universelles
    Moteur-->>Plugin: + payload opaque des paramètres du plugin
    Plugin-)Moteur: retour de confirmation
    Plugin->>Moteur: appel
    Plugin-->>Moteur: + interfaces
    Plugin-->>Moteur: + payload opaque ? pour les interfaces
    Moteur-)Plugin: retour de confirmation ?
    Moteur->>Joueur: interface
    Joueur->>Moteur: action (réponse)
    Joueur-->Joueur: [mise à jour de sa propre interface]
    Maitre du jeu->>Moteur: intervention dans une étape
    Moteur->>Plugin: actions
    Moteur-->>Plugin: + actions du moteur (timer, etc.)
    Moteur-->>Plugin: + actions des joueurs
    Plugin-)Moteur: retour de confirmation
    Plugin->>Moteur: appel
    Plugin-->>Moteur: + données universelles, dont la liste complète des résultats si publiée
    Plugin-->>Moteur: + contenu opaque destiné au moteur ou à un plugin via le moteur
    Plugin-->>Moteur: + interfaces
    Moteur-)Plugin: retour de confirmation ?
```

Ces échanges couvrent aussi les actions de l’animateur. Les joueurs d’une même session partagent le même panneau de jeu. Chaque vue joueur peut évoluer localement selon le comportement défini par le plugin, sans transition de panneau.

## Réponses tardives des plugins

Si une réponse d’un plugin arrive après que le moteur est passé à une autre étape de session, le moteur l’ignore. Le rattachement et l’identification des échanges nécessaires à cette vérification restent à définir dans les contrats techniques.

## Jeu et session

Au lancement, la session utilise une copie figée du jeu sauvegardé, comprenant son parcours et ses configurations. Les modifications ultérieures du jeu n'affectent aucune session en cours ou passée ; elles ne s'appliquent qu'aux futures sessions lancées après leur sauvegarde. Les paramètres et configurations propres au lancement sont sauvegardés et figés pour la session. Le maintien simultané de plusieurs versions du code des plugins n’est pas requis. Une mise à jour du code peut influencer une session en cours et un recalcul ultérieur.

## Panneaux et commande suivante

Le plugin définit le nombre et l'ordre de ses panneaux ainsi que leurs vues animateur et joueur. Une question peut par exemple proposer un accueil, un panneau de réponse chronométré puis un panneau de fin affichant les scores ; d'autres activités peuvent avoir plus ou moins de panneaux.

Lorsque l’animateur demande « suivant », le moteur transmet la demande au plugin. Le plugin indique le panneau à afficher ou signale qu’il n’a plus de panneau. Le moteur vérifie et effectue la transition ; lorsque le plugin n’a plus de panneau, il passe à l’étape de session suivante. Le plugin définit le parcours de son activité sans modifier directement l’état de la session.

Si le plugin demande explicitement l’avancement à la réception de toutes les réponses attendues, le moteur en vérifie la complétude. Il arrête alors le chronomètre et passe au panneau de fin indiqué par le plugin, sans afficher le panneau de fin de temps. Si le plugin demande aussi un délai tampon, le moteur attend l’intervalle sans nouvelle réponse défini dans le [contrat de demande du chronomètre](plugin-engine_request_timer.md#arrêt-anticipé), sauf avancement par l’animateur ou échéance du chronomètre. Si le panneau de score intermédiaire est désactivé, le plugin peut signaler qu’il n’a plus de panneau. L’ordre, la déduplication et la concurrence des événements restent à spécifier.

## Paramètres universels de score

Le jeu définit par défaut si les scores sont visibles. La session reprend ce choix et l’animateur peut le modifier au lancement, sauf si le jeu interdit la visualisation des scores pour ses sessions. Les réglages choisis au lancement restent figés pendant la session. La visibilité concerne le jeu en cours et la restitution finale : si l’affichage est permis pendant le jeu, il l’est aussi pour le final. Les scores peuvent être masqués pendant le jeu et affichés au final.

Le jeu prévoit également un paramètre concernant l’enregistrement du score ou l’utilisation de la seule note. Trois choix sont prévus : score par défaut, note seule par défaut, ou note seule obligatoire. Dans le dernier cas, la session ne peut pas modifier ce choix. En mode « note seule obligatoire », les scores sont également masqués pendant la session et au final. En mode « note seule par défaut », l’animateur peut choisir d’activer les scores au lancement de la session. Les effets techniques précis des deux autres choix restent à préciser.

Si un plugin est configuré pour afficher le résultat final, aucune étape ne peut être placée après lui. Une incohérence avec cette règle rend le jeu ⚠️ avec un encadré orange : il peut être sauvegardé, mais ne peut pas lancer de session tant que l’incohérence subsiste.


## Rendu des panneaux

Un panneau désigne un moment du déroulement d’une étape. Ses vues joueur et animateur sont les interfaces affichées à chaque rôle pour ce même panneau.

Le moteur [demande le panneau suivant](engine-plugin_next_panel.md#échange) au plugin avec toutes les données universelles actualisées que sa famille est autorisée à recevoir. Le plugin génère le HTML du panneau et le transmet au moteur. Pour un même panneau, tous les joueurs reçoivent le même rendu fourni par le plugin, notamment afin de préserver la cohérence avec l’écran de l’animateur. Le plugin conçoit entièrement le panneau et peut y prévoir des emplacements faisant référence à des données universelles, comme le score personnel. Le smartphone reçoit le HTML commun et uniquement les données universelles propres à ce joueur ; un langage de gabarit ou un autre mécanisme commun permet de les afficher. Les données individuelles pourront inclure des comparaisons propres au joueur, comme ses adversaires les plus proches et le meilleur joueur ou score. Leur contenu et leurs permissions restent à définir. Le choix du langage et les modalités exactes de rendu et de protection des données restent à définir. Le risque lié aux champs libres est présenté dans le panneau « cookies et avertissements » accessible au participant à tout moment. Pour un panneau commun, le plugin peut faire évoluer localement une vue joueur sans changer de panneau. Par exemple, après un clic définitif, la vue affiche immédiatement un état d’attente, transmet la réponse au moteur puis affiche « réponse prise en compte » lorsque le moteur confirme sa réception. Le passage à un autre panneau reste orchestré par le moteur. La restauration de cet état local après rechargement ou reconnexion reste à spécifier. La technique de livraison reste à spécifier.

## Suivi par l'animateur

Le moteur fournit une partie générale stable du suivi, indépendante des panneaux des plugins, avec les données universelles de la session, notamment la liste des joueurs en jeu et des joueurs retirés, ainsi que les notes totales et les scores totaux selon les règles de visibilité. Lorsque les scores sont masqués pour les participants, l’animateur peut les voir dans son panneau de contrôle, sauf si le jeu impose leur masquage. Dans ce cas, l’examinateur n’y a pas accès non plus. Les joueurs retirés et leurs données restent disponibles jusqu’à la fin de la session ; leur présentation reste à concevoir. Les joueurs bannis sont supprimés et ne sont plus comptabilisés. Aucun suivi périodique de l’état de connexion n’est imposé. Une partie variable présente les éléments propres au panneau ; ses interfaces doivent être aussi uniformes que possible pour préserver la fluidité de l’expérience. Pour chaque panneau, le plugin indique les éléments supplémentaires à afficher : le moteur sait présenter les données universelles demandées et intègre le HTML du plugin pour les réponses dont le contenu lui est opaque. Le suivi porte sur le panneau de l'étape en cours ; il ne permet pas de consulter les réponses des étapes précédentes.

Exemple de QCM : sur le panneau d'attente, le suivi montre les scores généraux si le plugin ne demande rien d'autre ; sur le panneau de réponse, le plugin peut demander au moteur d’afficher le nombre de joueurs ayant répondu sur le nombre attendu ; le chronomètre reste visible sur l’écran principal ; sur le panneau de fin, il peut fournir le HTML des réponses reçues. Sans panneau de fin, ces réponses ne sont pas affichées après le panneau de réponse. Le contenu dépend des consignes du plugin ; un plugin mal développé peut proposer un affichage inadapté. Les permissions restent appliquées par le moteur.

## Recalcul après bannissement

Un bannissement supprime immédiatement les données de participation du joueur, y compris pendant un panneau de réponse, et rend nécessaire un recalcul des résultats et agrégats affectés sans ces données. La suppression ne dépend pas du moment où le recalcul est effectué. Le moteur conserve un indicateur de recalcul en attente et affiche dans le suivi une note indiquant que le recalcul des scores dû au bannissement est en attente. Un seul recalcul traite ensemble tous les bannissements intervenus depuis le précédent recalcul. Pour une session donnée, un seul recalcul peut être exécuté à la fois. Au démarrage du recalcul, le moteur remet l’indicateur à faux. Un nouveau bannissement pendant le calcul le remet à vrai, tout comme un échec du calcul ; un nouveau recalcul reste alors nécessaire. Après un bannissement intervenu pendant un recalcul, aucun nouveau recalcul ne démarre automatiquement à la fin de celui-ci. L’indicateur reste à vrai jusqu’au prochain déclenchement prévu par les règles de la session. Dans ce cas, les résultats du calcul en cours ne sont pas publiés : le moteur attend le recalcul suivant pour afficher les résultats recalculés. Chaque panneau déclare s'il nécessite un recalcul potentiel, notamment les panneaux de fin ou de scores. Si le bannissement intervient pendant un panneau de fin concerné, le recalcul est effectué à ce moment ; sinon il est différé jusqu'au prochain panneau de fin ou autre panneau de calcul concerné. Un recalcul est également effectué avant la clôture de chaque session. Un recalcul peut aussi être relancé après clôture lorsque les données et éléments nécessaires sont encore disponibles et que les règles de conservation le permettent.

Le moteur orchestre le recalcul et fournit à chaque plugin concerné les résultats et paramètres de ce plugin figés pour la session. Le plugin expose une méthode de calcul et applique ses propres règles : par exemple, pour un QCM à réponses multiples, les points positifs et négatifs configurés pour les bonnes et mauvaises réponses. Le moteur ne déduit pas lui-même ces formules. En cas d’échec pendant la partie, une indication d’erreur et une commande de relance apparaissent dans le suivi de l’animateur ; l’indicateur reste actif afin de permettre une nouvelle tentative. Si un plugin nécessaire est indisponible, la partie continue avec les derniers scores disponibles et l’erreur est signalée à l’animateur. Les erreurs sont notifiées et doivent bloquer le moins possible le déroulement de la partie. Si le recalcul de fin échoue, la fin de partie ne doit pas être bloquée : les scores disponibles restent affichés avec une indication d’erreur et un bouton permettant de relancer le calcul avant la clôture. Une relance après clôture reste possible tant que les données et éléments nécessaires sont disponibles et que les règles de conservation le permettent. Les réponses, temps et paramètres nécessaires sont conservés pendant la session pour rejouer les calculs ; les données des joueurs bannis sont supprimées et exclues. La configuration et les paramètres de la session restent figés, et les données nécessaires sont conservées selon les règles de la session. Une mise à jour du code d’un plugin peut toutefois affecter une partie en cours : le maintien de la version de code utilisée au lancement n’est pas garanti. Si le recalcul échoue ou si le plugin est indisponible, les derniers scores disponibles restent affichés avec une erreur, et la partie peut continuer. Les entrées exactes et les garanties de synchronisation restent à spécifier.

## Chronomètre

Le moteur est responsable du fonctionnement du chronomètre pendant l'activité. Le plugin peut demander son déclenchement et définir sa durée et les conséquences de son expiration. Le chronomètre est visible sur l’écran principal. À zéro, cet écran change de sous-panneau. À la fin de la durée effective du sous-panneau de fin de temps, le JavaScript de l’écran principal envoie au moteur une consigne de passage à la suite, qui fait avancer l’étape au panneau suivant. Le contrat devra préciser les identifiants, l'annulation, les reprises, les doublons et l'ordre des événements concurrents.

### Arrivée en cours d'activité

Toute nouvelle arrivée en cours de partie doit être validée par l'animateur. Dans le sas, le joueur voit son pseudo et son statut : « demande de participation », puis, après validation, « participation à la prochaine question ». Il attend l'étape suivante et ne participe pas aux panneaux restants du plugin en cours.

### Reconnexion

Un joueur reconnu comme participant existant retrouve sa participation et le panneau correspondant à son état dans l'activité en cours, plutôt que le sas réservé aux nouvelles arrivées. Pour un joueur connecté, le lien avec son compte permet cette reprise même s'il refuse la conservation de résultats associés à son identité : ce choix n’entraîne pas la pseudonymisation des résultats pendant la session. Un invité reçoit à sa première connexion un jeton de reprise que le client conserve et réutilise après un rechargement ou une coupure réseau, y compris prolongée, pour retrouver sa participation tant que la session le permet. Si ce lien est perdu et ne permet plus de le reconnaître, il peut rejoindre comme nouveau joueur ; sa participation précédente reste distincte, inscrite et attendue aux étapes suivantes. Le stockage, la durée de validité et la protection du jeton restent à spécifier. Les règles de conservation et de suppression s'appliquent ensuite à la clôture.

### Réponses attendues et déconnexion

Si le plugin demande explicitement l’avancement à la réception de toutes les réponses attendues, le moteur en vérifie la complétude. Il arrête alors le chronomètre et passe au panneau indiqué par le plugin. Si le plugin demande aussi un délai tampon, le moteur attend l’intervalle sans nouvelle réponse défini dans le [contrat de demande du chronomètre](plugin-engine_request_timer.md#arrêt-anticipé), sauf avancement par l’animateur ou échéance du chronomètre. Un participant déclaré dans la session reste attendu même s'il est techniquement déconnecté : il peut revenir. En l'absence de sa réponse, le chronomètre continue jusqu'à son échéance, sauf intervention autorisée de l'animateur. L'animateur peut retirer ou bannir un joueur selon les règles ci-dessous. Sans chronomètre, si un joueur attendu ne répond pas, l'animateur fait avancer la partie.

### Retrait, bannissement et retour

L'animateur peut retirer une participation : la participation est désactivée, le participant ne peut plus répondre avec celle-ci et sa vue joueur est désactivée. Il cesse immédiatement d’être attendu pour la question en cours. Le moteur réévalue alors la condition d’avancement : le moteur applique les règles universelles et les paramètres de l’activité pour déterminer si les conditions d’avancement demandées par le plugin sont remplies après ce retrait. Son jeton de reprise reste valide et permet de réactiver sa participation existante sans nouvelle validation par l’animateur. Si une activité est en cours, le joueur attend dans le sas jusqu’à l’étape suivante. Ses réponses, notes et scores sont conservés pour les statistiques de la partie selon les règles de conservation de la session, sans que son absence bloque la progression. Le bannissement est une sanction : il retire la participation, invalide immédiatement son jeton de reprise et supprime toutes ses données de participation, notamment réponses, notes et scores.

Une personne bannie peut demander à rejoindre à nouveau ; si l’animateur accepte, elle reçoit une nouvelle participation sans ses anciennes réponses, notes ou scores. Une personne retirée peut réactiver sa participation existante sans validation, ou demander une nouvelle participation si elle a perdu son lien de reprise ; cette nouvelle demande est soumise à la validation de l’animateur. Une marque signale le retour d'un participant retiré et une marque plus visible celui d'un joueur banni. La reconnaissance reste limitée : pour un invité, elle repose sur le pseudonyme disponible et un changement de pseudo peut empêcher toute détection. Pour signaler un retour possible après bannissement, le moteur conserve pendant cette session le pseudo et, si disponible, l’identifiant du compte connecté. Ces repères sont limités à la session : ce ne sont ni un mécanisme infaillible ni un système d’alerte pour la modération. À la clôture, ces repères et toute trace de bannissement sont supprimés et ne peuvent pas être réutilisés ; aucun journal de bannissement ni marque sur le compte ne subsiste. Les autres mécanismes de rapprochement restent à préciser.

### Absences et statistiques

Autant que possible, conserver les périodes où un joueur retiré était absent puis est revenu, afin de distinguer les questions auxquelles il ne pouvait pas participer de celles auxquelles il pouvait répondre. Les statistiques individuelles et générales doivent pouvoir exclure les périodes d'absence enregistrées. Une simple déconnexion ne retire pas automatiquement le joueur : l'animateur doit le retirer puis, si nécessaire, rattacher ses participations. Si ces opérations ne sont pas faites à temps, les données peuvent ne pas refléter l'absence réelle et les statistiques peuvent en être affectées. Les événements de retrait nécessaires au calcul des périodes d'absence sont conservés selon les règles de conservation de la session. Dans une session sans conservation des résultats, ces événements et les périodes d'absence sont effacés à la clôture. Avec conservation des résultats, les périodes d'absence sont conservées jusqu'à l'expiration des résultats sauvegardés, puis effacées. Si le joueur refuse l'association du résultat à son identité, ses réponses et périodes d’absence sont conservées sous le même pseudonyme technique que son score, sans lien conservé avec son identité dans les données universelles. Une réponse libre opaque peut néanmoins contenir des informations identifiantes fournies par le joueur ; le moteur ne peut pas garantir leur détection ou leur suppression. La réponse est conservée telle quelle sous le pseudonyme technique, même si son contenu identifie le joueur. Cela peut notamment permettre à un organisateur de demander une information identifiante dans un champ libre. Le système signale ce risque au participant ; la détection et la suppression de toutes les informations identifiantes dans la réponse ne sont pas garanties. Le participant est informé de ce risque dans un panneau « cookies et avertissements », présenté avant de rejoindre la session et accessible à tout moment. Cet avertissement concerne les champs libres et précise que leurs réponses peuvent contenir des informations identifiantes, y compris lorsque les résultats sont conservés sous un pseudonyme technique. Le texte doit refléter les règles de conservation effectives de la session ; sa formulation définitive reste à définir. Leur représentation et le calcul des statistiques restent à définir.

### Fusion de participations

L'animateur peut rattacher deux participations à un même participant, par exemple lorsqu'un invité a perdu son jeton et rejoint à nouveau. La fusion est interdite pendant un panneau de réponse. La participation fusionnée utilise le pseudo le plus récent ; pour un invité, le rapprochement repose sur le même pseudo, tandis que pour un joueur connecté le dernier pseudo est retenu. Le moteur refuse la fusion en cas de collision : les deux participations ne doivent avoir de réponse en commun pour aucune question, même si le sas devrait normalement empêcher ce cas. Le joueur arrivé en cours d'activité attend dans le sas, ce qui évite qu'il réponde à nouveau à cette activité après avoir perdu sa connexion. La fusion conserve la dernière participation créée du participant, même si elle n’a pas encore répondu, et lui rattache les réponses et résultats des deux participations ainsi que les périodes d’absence enregistrées. Le jeton de reprise de l’ancienne participation est invalidé ; seule la dernière participation reste utilisable. Les modalités de fusion des autres données restent à préciser.

### Ouverture et fermeture des réponses

Un panneau de réponse ouvre la période pendant laquelle le moteur reçoit les tentatives. Le passage à un autre panneau ferme cette acceptation, y compris si l'animateur avance avant la fin du chronomètre : aucune nouvelle réponse n'est alors acceptée pour le panneau précédent. Le sous-panneau de fin de temps ne ferme pas la période de réception, qui reste régie par la marge de tolérance configurée.

### Tolérance et panneau de fin de temps

La période d’acceptation après l’échéance est une marge destinée à absorber la latence réseau ; le joueur doit donner sa réponse avant la fin du chronomètre. Deux paramètres du moteur, configurables avant le lancement de Docker dans un fichier de configuration, sont exprimés en dixièmes de seconde : la durée de réception des réponses après l'échéance et la durée d'affichage du panneau de fin de temps. Les valeurs initialement envisagées sont de 20 dixièmes chacune. La durée effective d’affichage du sous-panneau est la plus longue des deux durées configurées. La réception des réponses s’arrête à la fin de la marge de réception, même si l’affichage continue. La marge de secours du moteur commence à la fin de la durée effective d’affichage.

À l’expiration du chronomètre, l’écran principal affiche le sous-panneau de fin de temps pendant sa durée effective. Les joueurs disposent d’écrans distincts : cet affichage ne détermine pas à lui seul si une réponse est acceptée. Le moteur reçoit les tentatives parvenues au serveur jusqu'à la fin de la durée effective d'acceptation, borne incluse. Il conserve le temps réel de réception et transmet aussi un temps retenu pour l'évaluation : temps écoulé plafonné à la durée du chronomètre. Avec un chronomètre de 10 secondes et une tolérance de 2 secondes, une réponse reçue à 9,9 s est retenue à 9,9 s ; celles reçues de 10 s à 12 s inclus sont retenues à 10 s.

Chaque tentative reçue est examinée individuellement au regard de son temps de réception, y compris si elle est envoyée après l’affichage du panneau de fin de temps. Le moteur confirme la réception d’une tentative dans les délais ou informe le joueur qu’elle est arrivée trop tard. Le plugin interprète les tentatives reçues dans les délais. Après la limite d’acceptation, la réponse est refusée et signalée trop tard au joueur. Elle ne fait pas partie des tentatives transmises pour l’évaluation, même si le retard est dû au réseau. La représentation exacte du temps retenu absent et le traitement de la réponse hors délai restent à définir. Les temps sont mesurés à partir des références serveur ; leur précision et les règles de concurrence restent à spécifier.

## Points à décider

- Définir les champs et unités des scores et des notes ainsi que les règles d’agrégation des scores, notamment quand plusieurs plugins produisent des résultats qui ne sont pas directement comparables. La mesure des compétences ne se réduit pas nécessairement à un nombre de bonnes réponses : ses modalités restent à préciser.
- Définir les données de joueurs accessibles à chaque plugin et à chaque destinataire, selon le principe du besoin de connaître.
- Définir la granularité et les métadonnées des contenus opaques afin de permettre l'effacement ou la pseudonymisation d'une personne sans devoir interpréter un bloc regroupant plusieurs personnes.
- Préciser le partage des responsabilités pour les transitions de panneau et d'étape, y compris la commande anticipée de l'animateur.
- Définir la reprise après interruption, l'ordre et la déduplication des actions, ainsi que les garanties du chronomètre.
- Éprouver les futurs contrats sur une slide, une question avec correction et une restitution de scores globaux, en tenant compte du panneau de jeu commun.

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

### Tentatives de réponse

Le moteur reçoit les tentatives dans la période prévue et les transmet au plugin. Leur ordre et leurs temps de réception doivent être disponibles conformément aux règles de conservation de la session. Le moteur établit l’identité de la participation et applique les limites temporelles de réception. Il ne décide pas si une seconde tentative est une réponse valide, une modification ou une triche. Le plugin interprète les tentatives et définit la réponse métier retenue.

Le comportement « un clic définitif » relève du plugin. À titre d’exemple, un plugin peut retenir deux tentatives identiques avec le temps le moins favorable et considérer une seconde réponse différente comme une triche. Le traitement et une éventuelle sanction relèvent de ce plugin. Ce comportement ne s’impose pas aux autres plugins.

En cas de rechargement ou de reconnexion, le participant doit retrouver sa participation et l’état correspondant à l’activité en cours. Les modalités de restauration de l’état local de la vue restent à définir.

## Notes et scores

Pour chaque résultat noté, le plugin calcule et transmet une note obtenue entière et un maximum entier paramétré pour l’activité. Le moteur calcule la note globale en additionnant séparément les notes obtenues et les maximums. Un maximum nul est permis. Par exemple, `1/1 + 3/5 + 0/0 = 4/6` et `3/3 + 4/4 + 3/3 + 1/0 = 11/10`. Le moteur ne plafonne pas le total et ne suppose pas que la note obtenue est inférieure ou égale au maximum. Un QCM peut par exemple utiliser `1/1` et `0/1`, avec un autre barème si le créateur le choisit.

Une activité peut ne pas être notée. `0/0` peut le représenter et `1/0` peut représenter un bonus. Le type de réponse ne détermine pas automatiquement la notation : une réponse textuelle peut être évaluée ou non par le plugin. Le créateur choisit et équilibre les barèmes. Un assistant qui signalerait des déséquilibres reste une piste future.

Le plugin définit le calcul métier du score. La valeur utilisée pour le calcul lié au temps et le score résultant sont entiers. Le moteur peut mesurer le temps avec la précision prévue par les contrats ; aucune formule universelle ni méthode d’arrondi n’est imposée.

## Données individuelles et recalcul

Chaque donnée individuelle confiée au moteur est rattachée à la participation concernée afin que le moteur puisse la retrouver et la supprimer lors d’un bannissement sans interpréter son contenu opaque. Les données de plusieurs participations peuvent alimenter des statistiques globales selon les permissions applicables. Après un bannissement, les résultats et statistiques concernés doivent pouvoir être recalculés sans les données supprimées. Le moteur orchestre le recalcul et les plugins réalisent leurs calculs propres. Un total agrégé ne suffit pas nécessairement : les entrées requises dépendent de l’activité.

Le déroulement et l’affichage ne sont pas bloqués inutilement par un échec. Les derniers résultats disponibles peuvent rester affichés avec une erreur, pendant que la session continue ou se termine lorsque cela est possible. Une correction du code d’un plugin peut permettre un recalcul ultérieur. Celui-ci peut être relancé après clôture tant que les données et éléments nécessaires restent disponibles et que les règles de conservation le permettent. Les données ne sont pas conservées plus longtemps pour permettre un recalcul. Une fois les données nécessaires supprimées, ce recalcul n’est plus possible à partir de celles-ci. Une mise à jour du code du plugin peut changer le résultat du recalcul.

Lorsqu’un recalcul réussit, les résultats corrigés remplacent les précédents et l’indication d’erreur disparaît. Aucune mention particulière du recalcul n’est exigée. Une date de dernier enregistrement ou de dernière mise à jour est une piste à étudier, sans obligation décidée.
