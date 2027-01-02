# Charte graphique et templates génériques

Pour les plugins, cette charte est indicative. Les ressources et composants communs sont recommandés et leur utilisation est facultative, y compris pour les boutons et les formulaires. Les plugins peuvent créer leurs propres vues, styles et animations sans dérogation. Le moteur ne vérifie pas l’adhésion graphique au démarrage. Les exigences techniques et de sécurité des ressources restent applicables selon la [charte architecturale](CHARTE_ARCHITECTURALE.md#dix-principes).

Quiz-Engine reprend les principes d’interface de Lyrics Slide Show et d’Animation Messe. Les deux projets servent de référence pour la barre verticale à gauche, le menu hamburger, la boîte de dialogue et l’organisation des thèmes. Les templates génériques de Quiz-Engine utilisent Jinja conformément à la [stack technique](STACK_TECHNIQUE.md).

## Maquettes consultables

Les maquettes HTML illustrent les choix de cette charte avec des données d’exemple. Ouvrir un fichier dans un navigateur permet de consulter son rendu. Le bouton **Explorer les maquettes**, placé en bas à droite, relie les six pages. Il est réservé à la démonstration et ne fait pas partie des interfaces prévues pour le site.

| Maquette | Ce qu’elle illustre |
| --- | --- |
| [Sessions](models/normal/sessions.html) | Page d’entrée et accès pour rejoindre ou animer une session. |
| [Jeux](models/normal/jeux.html) | Liste, recherche et dialogue de création d’un jeu. |
| [Éditeur de jeu](models/normal/editeur.html) | Colonne d’étapes défilante, paramètres d’une étape et vue d’ensemble du jeu. |
| [Écran d’animation](models/session/principal.html) | Écran principal projeté, avec la question, les réponses, le chronomètre et la section courante. |
| [Écran de contrôle](models/session/controle.html) | Suivi de la session, sections, participants, contestations et commandes de l’animateur. |
| [Écran joueur](models/session/joueur.html) | Panneau de QCM, barre de notifications, menu de participation et contestation. |

Les pages de site et l’écran de contrôle utilisent les ressources du thème Normal. Les écrans principal et joueur appliquent le cadre simplifié décrit ci-dessous. Les exemples de sections des écrans principal et joueur se réduisent après une seconde, comme prévu pour la session. En mode portrait sur un smartphone, leur disposition initiale devient verticale.

Les interactions sont locales à la maquette. La recherche, l’édition des exemples et les dialogues servent à parcourir les interfaces. Aucun jeu ni aucune session réelle ne sont créés ou modifiés. Le choix clair ou sombre de la maquette joueur est conservé par le navigateur lorsque son stockage local est disponible. Les changements apportés aux exemples de jeu ne sont pas conservés après rechargement.

## Navigation

La page d’accueil `/` est distincte de la page Jeux. Elle présente un mot de bienvenue, une explication simple de l’objectif du site et des liens vers les pages Jeux et Sessions. Elle reprend la charte et la structure visuelle de la maquette Jeux. Les liens Jeux et Sessions sont visibles avec ou sans connexion. Les invités consultent les jeux en lecture seule selon leurs paramètres de confidentialité et peuvent rejoindre une session ; son lancement nécessite un compte connecté.

Les pages de préparation utilisent une barre verticale à gauche pour les accès directs. Le bouton hamburger de la barre ouvre le menu complet, qui affiche les libellés des entrées. Les icônes de la barre ont un libellé accessible. L’entrée active reste identifiable dans les deux présentations. Sur un écran étroit, le menu complet s’ouvre par-dessus le contenu.

Sur les pages du site, le menu hamburger présente les entrées Accueil, Sessions, Jeux et Groupes, puis un séparateur horizontal `<hr>` et les éléments de connexion et de compte selon l’état de connexion, comme dans LSS : connexion et inscription pour un invité, déconnexion puis profil pour un utilisateur connecté.

**Sessions** précède **Jeux** dans la navigation. L’accès direct de la barre verticale ouvre la page **Sessions**, qui propose les actions **Rejoindre une session** et **Animer une session**. Le menu hamburger propose aussi ces deux accès directs dans la section **Sessions**. L’entrée **Jeux** donne accès à la création et à la préparation des jeux. Les noms des icônes suivent ces usages dans Quiz-Engine.

Le template de page fournit la navigation, le titre, une zone de contenu, un emplacement pour les actions de la page et une zone pour les messages généraux. Les mêmes composants servent à construire la liste des jeux et l’éditeur. Le formulaire de configuration d’une étape affiche les champs déclarés par le plugin et les options canoniques fournies par le moteur, selon le [contrat de configuration](contracts/engine-plugin_configure.md).

### Éditeur de jeu

À gauche de la zone de paramétrage, une colonne étroite affiche la liste des étapes dans l’ordre du jeu. La colonne a son propre défilement. Sélectionner une étape ouvre ses paramètres dans la zone principale de l’éditeur sans quitter la page.

Un bouton en haut de la colonne ouvre une page d’ensemble. Cette page affiche la liste des étapes en grand et donne accès aux paramètres globaux du jeu. Le paramétrage individuel des étapes se fait dans l’éditeur.

### Sauvegarde de l’éditeur

L’utilisateur choisit dans ce navigateur entre la sauvegarde automatique et la sauvegarde explicite au moyen d’un interrupteur. Ce choix est une préférence propre au navigateur.

Quel que soit le mode choisi, si des modifications ne sont pas encore sauvegardées, une tentative de navigation est interrompue et l’utilisateur est averti du risque de perte d’informations. Il peut revenir à l’éditeur ou confirmer son départ. En mode automatique, une sauvegarde encore en cours ou en échec ne doit pas être présentée comme achevée.

### Modification simultanée d’un jeu

Un verrou réserve la modification d’un jeu à un seul éditeur à la fois. Sa durée d’inactivité est configurable dans `config.ini` et vaut dix minutes par défaut. Toute activité sur les écrans de modification du jeu renouvelle le verrou, y compris la consultation, les clics, les modifications et les sauvegardes. Après cette durée sans activité, le verrou expire. Lorsque l’éditeur quitte volontairement les écrans de modification du jeu, le moteur libère immédiatement son verrou.

Lorsqu’une personne demande à modifier le jeu, le moteur vérifie le verrou et peut libérer un verrou expiré à cette occasion. Aucune tâche planifiée n’est nécessaire pour cette vérification. Si un verrou actif empêche la modification, l’interface indique le temps restant avant son expiration.

## Thèmes

La charte prévoit quatre thèmes, chacun en version claire et sombre, avec des styles CSS et des images dédiées. Les thèmes de référence dans les deux projets sont `normal`, `scout`, `taize` et `me†al`. Quiz-Engine reprend leurs couleurs et leurs icônes comme base. Les [feuilles CSS de référence](../quiz_engine/static/css/charter) et les [icônes](../quiz_engine/static/icons/ui) sont conservées dans le dépôt. Les icônes de navigation sont disponibles en 64 et 128 pixels dans les deux variantes. Pour **Sessions**, `animations.png` devient `sessions.png`. Pour **Jeux**, `songs.png` devient `games.png`. Ces icônes pourront être remplacées en gardant leurs noms.

Les templates du site et de l’écran de contrôle s’appuient sur les mêmes variables CSS pour les couleurs et les états des composants. Le thème actif fournit leurs valeurs ainsi que les ressources de navigation et de dialogue pour la variante claire ou sombre. Les éléments d’identité propres à un déploiement s’inscrivent dans cette structure.

En session, l’écran de contrôle utilise le thème complet du site. L’écran principal et l’écran joueur reprennent quatre éléments du thème dans leur propre cadre :

- La couleur de fond.
- La couleur du texte.
- La couleur des bordures et des séparateurs, notamment les contours de boutons et les lignes horizontales.
- Un rayon de bordure nul ou léger.

Le joueur choisit la variante du thème dans son menu entre **Défaut**, qui suit la préférence claire ou sombre indiquée par le navigateur, **Clair** et **Sombre**. Cette préférence s’applique à son interface joueur pour le jeu en cours et les autres jeux. Le site et l’écran de contrôle conservent leurs propres réglages d’apparence.

Le thème fournit les couleurs par défaut. Un plugin peut les surcharger dans son panneau. Par exemple, un QCM peut donner une couleur différente à chacune de ses quatre réponses.

## Boîte de dialogue

Une boîte de dialogue commune sert aux situations qui demandent une réponse, une confirmation ou une saisie courte. Les erreurs associées à un champ apparaissent près du champ, y compris dans une boîte de dialogue. Les messages qui permettent de poursuivre la tâche peuvent être affichés dans la page.

Sur les pages du site, la déconnexion demande une confirmation dans cette boîte de dialogue, comme dans LSS.

Le composant suit les principes de `lyrics-slide-show/docs/popup_messagebox.md`. Une seule boîte est visible à la fois. Elle utilise les couleurs et l’icône de fermeture de l’interface qui l’ouvre, possède un titre accessible et garde le focus jusqu’à la fermeture. Le clavier permet de parcourir les commandes et de fermer une boîte annulable avec Échap. À la fermeture, le focus retourne à l’élément d’origine lorsqu’il est encore disponible.

## Templates de préparation

| Template générique | Composition |
| --- | --- |
| Page du site | Barre verticale, menu hamburger, titre, messages, actions de page et contenu principal. |
| Page Sessions | Deux accès mis en évidence pour rejoindre ou animer une session. |
| Page Jeux | Liste des jeux accessibles et action de création selon les droits de l’utilisateur. |
| Éditeur de jeu | Colonne d’étapes défilante, accès à la vue d’ensemble et formulaire de l’étape sélectionnée. |
| Vue d’ensemble du jeu | Liste des étapes en grand et formulaire des paramètres globaux. |
| Boîte de dialogue | Titre, zone de contenu ou de saisie, actions et éventuelles erreurs de champ. |

## Écrans de session

| Écran | Cadre de la vue |
| --- | --- |
| Principal | Le template du plugin occupe presque tout l’écran. Le moteur réserve uniquement les éléments nécessaires à l’affichage partagé, dont le chronomètre lorsqu’il est prévu. |
| De contrôle | La barre latérale et le menu hamburger du site restent disponibles. Le cadre de session permet à l’animateur de suivre le jeu et d’utiliser les commandes du moteur. |
| Joueur | Une barre supérieure du moteur surplombe la zone réservée au template du plugin. Cette zone utilise le reste de l’espace disponible. |

Les propositions d’animation et de joueur utilisent des aplats unis, des bordures fines et une typographie lisible. Dans l’exemple de QCM, les lettres distinguent les réponses et le joueur voit sa sélection par inversion des couleurs. L’écran de contrôle reprend le menu coulissant du site et conserve ses commandes et panneaux de suivi.

Sur l’écran de contrôle en mode examen, les réponses reçues sont masquées par défaut. Une commande à bascule accessible permet de les afficher ou de les masquer pour l’étape, avec un état annoncé. Ce choix n’agit que sur cet écran. La vue joueur garde ses retours techniques pendant la collecte. Les règles serveur de [diffusion par écran](contracts/engine-plugin_handle_action.md#diffusion-par-écran) font référence.

### Sections pendant la session

Au début de l’affichage, les écrans principal et joueur montrent en grand les sections précédentes et la section courante dans des rectangles. Les rectangles s’organisent de gauche à droite et passent à la ligne si nécessaire. Sur un smartphone en portrait, ils s’organisent verticalement à gauche et passent en colonnes si nécessaire.

Après une seconde, une courte animation réduit l’affichage à la section courante en haut à gauche. Sur l’écran joueur, elle est placée sous la barre du moteur et son texte est réduit aux cinq premiers caractères. Sur l’écran principal, elle reste un peu plus grande et son texte est complet. L’écran de contrôle présente en permanence une barre de toutes les sections au-dessus des informations de session, avec les sections passées plus foncées, la section courante et les suivantes grisées.

### Vue joueur

La barre supérieure utilise une grille CSS responsive. Le centre peut se réduire pendant que les commandes latérales restent accessibles sur un écran étroit. Le template du plugin se trouve dans une zone principale indépendante de cette barre.

| Position | Contenu |
| --- | --- |
| Gauche | Un bouton hamburger ouvre le menu du joueur. Il donne accès aux réglages d’interface, au pseudonyme, aux règles et choix de pseudonymisation applicables, et au retour au site principal. Le retour demande deux validations successives et explique le risque de perdre la partie en cours. |
| Centre | La dernière notification s’affiche en version compacte. Un clic ou une activation au clavier ouvre une vue agrandie avec l’historique des notifications. |
| Droite | Le bouton de contestation apparaît lorsque le panneau et la configuration autorisent cette action. |

Le menu joueur donne accès aux réglages de la participation. Le menu de navigation générale de la session se trouve sur l’écran de contrôle. Les boutons de la barre ont un libellé accessible et les commandes qui ouvrent un panneau exposent leur état ouvert ou fermé.

Le moteur fournit les éléments communs et les vues par défaut. Les plugins restent responsables des vues qu’ils fournissent. Les règles de rendu et de remplacement figurent dans le [contrat des panneaux](contracts/plugin-engine_publish_panel.md).

### Navigation commune

La barre latérale place le lien Profil après Déconnexion pour les comptes connectés. Le menu hamburger présente Accueil, Sessions, Jeux et Groupes, les liens de compte, puis les liens Thèmes, Langues et Cookies et politique de confidentialité. En pied de menu, le logo cARThographie mène au site de l’association et le badge de version mène au journal des versions de quiz-engine. Dans `config.ini`, `[site] show_carthographie_link = false` masque le logo et son lien.

En bas à droite, le bouton flottant ❓ laisse place aux liens vers la confidentialité et le Wiki, puis réapparaît après trois secondes. Le délai est suspendu lorsque le pointeur survole les liens et reprend lorsqu’il les quitte. Le panneau se referme aussi avec Échap ou un clic à l’extérieur. Le bouton ⬆️ ramène en haut de la page. Les boutons et leurs espacements s’adaptent aux écrans mobiles. La section facultative `[wiki]` de `config.ini` associe une clé de page (`home`, `sessions`, `games`, `groups`, `account`, `themes`, `language`, `privacy`) au nom de sa page Wiki. Sans association, le bouton d’aide ouvre le lien vers l’accueil du Wiki.

Le thème initial est défini par `[site] default_theme` dans `config.ini` et vaut `normal` si le paramètre est absent ou invalide. Le choix enregistré dans le navigateur reste prioritaire.

La page Jeux affiche 50 résultats au maximum par page. Le champ de recherche couvre le titre et la description. Le tri mémorisé par le navigateur propose les likes décroissants puis le titre alphabétique, ou le titre alphabétique puis les likes décroissants. Les filtres passent sur plusieurs lignes si nécessaire. Un visiteur ouvre Tous. Un membre arrive sur Favoris et peut choisir Tous ou un groupe dont il fait partie.

La page Jeux regroupe le catalogue et l’éditeur. Les formulaires de connexion, d’inscription et de profil se trouvent sur la page Compte. L’accueil des modérateurs affiche un encadré sur toute la largeur avec les indicateurs et les actions de modération. La page Groupes réunit les groupes du membre et leurs actions de gestion.

## Confidentialité, partage et validation éditoriale

La vue d’ensemble du jeu indique sa confidentialité et sa validation éditoriale à côté de son état technique. La consultation est possible en lecture seule. La zone « Droits et propriété » affiche les commandes autorisées et le type de destinataire correspondant à la propriété du jeu. Le transfert annonce les droits supprimés définitivement avant la demande et avertit à nouveau le destinataire avant l’acceptation. La suppression du jeu demande une confirmation qui explique ses effets. Les [règles et permissions](VISION.md#propriété-et-modification-des-jeux) sont appliquées côté serveur.
