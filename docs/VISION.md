# Vision de quiz-engine

Utilise le [glossaire du projet](VOCABULAIRE.md) pour employer les termes métier retenus. Ce document cadre le produit avant toute reprise du développement. « Moteur générique » désigne le *dumb engine*. Le projet doit pouvoir accueillir des expériences aussi différentes qu’un quiz compétitif en direct, une évaluation en classe, un formulaire à compléter à son rythme ou un sondage collectif. Ces usages servent à éprouver les frontières du moteur.

## Le moteur orchestre, les plugins définissent l’expérience

| Responsabilité | Moteur | Plugins |
| --- | --- | --- |
| Sessions | Créer, démarrer, isoler et clôturer les sessions. Maintenir leur état et synchroniser les écrans. | Recevoir le contexte autorisé de l’activité. |
| Participants | Gérer les arrivées, départs, déconnexions, reprises et fusions de participations selon les permissions. | Recevoir le contexte de participation nécessaire à l’activité. |
| Avancement | Suivre l’état des participations, les sections, les étapes et les panneaux. Exécuter les transitions et faire fonctionner les chronomètres. | Définir les conditions d’avancement propres à l’activité et signaler quand elles sont remplies. |
| Distribution | Recevoir, identifier, horodater, enregistrer et diffuser les événements en direct aux écrans autorisés. Fournir l’historique à la résolution. | Déclarer les besoins de diffusion. Interpréter les événements dans les vues et traiter les réponses côté serveur à la résolution. |
| Données | Gérer les données universelles, leurs accès, leur conservation et les totaux de notes et de scores. | Déclarer les données nécessaires et donner un sens aux réponses, résultats et autres sorties de l’activité. |
| Interfaces | Fournir le sas technique, la gestion du sous-panneau de fin de temps et l’écran générique de fin de session. | Fournir les panneaux propres à leurs activités, avec les vues principale, de contrôle et joueur propres à l’activité. |

Le moteur connaît le déroulement de la session. Le plugin définit les règles de son activité, les bonnes réponses, la victoire, la détection métier de la triche et les représentations graphiques. Les classements, podiums et statistiques métier relèvent des plugins. Une activité peut se dérouler sans score.

## Principes de fonctionnement

La [charte architecturale](CHARTE_ARCHITECTURALE.md) fait référence pour la répartition des responsabilités, la liberté d’implémentation et la conformité aux contrats.

### Continuer autant que possible

« Show must go on » guide le déroulement des sessions. Lorsqu’une erreur touche une partie des participants ou une partie du jeu, le moteur privilégie la poursuite de ce qui peut encore fonctionner. Les erreurs qui affectent le déroulement ou les résultats restent visibles et sont affichées clairement, pour que les personnes concernées puissent comprendre ce qui s’est produit. Une défaillance graphique laisse la collecte, le chronométrage et la clôture se poursuivre. Le moteur informe l’animateur lorsque la défaillance peut être détectée. Les [contrats de rendu](contracts/plugin-engine_publish_panel.md#défaillance-daffichage) précisent la reprise.

Au démarrage, un échec obligatoire empêche la mise en service après le bilan des vérifications réalisables. Le [contrat d’identification](contracts/engine-plugin_identify.md#contrôles-au-démarrage) définit ces contrôles.

### Moteur générique et plugins intelligents

Le moteur assure les fonctions techniques et universelles qui lui appartiennent, notamment les sessions, les participations, la distribution et l’affichage, les chronomètres, les permissions et la gestion des données universelles. Il applique les règles de fonctionnement qui relèvent de ces responsabilités.

Les plugins apportent les règles propres à leurs activités : ils interprètent les actions, définissent leurs panneaux et calculent leurs résultats selon leur famille. Les contrats définissent les échanges entre le moteur et un plugin ainsi que les limites de responsabilité de chacun.

## Frontière des échanges avec les plugins

Le moteur assure les responsabilités transversales définies pour le projet. Les plugins portent la logique propre aux activités. Les contrats définissent le protocole permettant au moteur et au plugin de communiquer et précisent les responsabilités de chacun.

Un échange implique le moteur et un seul plugin à la fois. Au sein d’une même session, les échanges simultanés du moteur avec plusieurs plugins et les échanges directs entre plugins sont interdits. Les sessions sont indépendantes : chacune peut échanger avec son plugin en même temps qu’une autre session. Les contrats prévoient la possibilité de transmettre un contenu opaque d’un plugin à un autre en deux échanges successifs via le moteur. Le moteur fournit aussi au plugin les données universelles autorisées selon les contrats.

## Avancer dans une partie

Le plugin définit les conditions normales d’avancement. Lorsqu’il demande une condition universelle comme la réception de toutes les réponses attendues, le moteur la vérifie et effectue la transition. Dans un QCM en direct, les joueurs attendus sont ceux qui participent à l’ouverture du panneau de question. Un joueur qui arrive pendant l’exécution du plugin attend dans un sas jusqu’à l’étape suivante ; il ne participe pas aux panneaux restants du plugin en cours. Un joueur attendu qui se déconnecte sans avoir répondu reste attendu. Si sa réponse manque, le chronomètre ou une commande de l’animateur permet de quitter le panneau. Sans chronomètre, l’animateur peut intervenir.

Un plugin peut fournir plusieurs panneaux pour une même étape. Une slide peut en avoir un seul ou plusieurs. Une question peut, par exemple, avoir un panneau d’accueil, un panneau de réponse et un panneau de correction. Le plugin choisit le parcours et déclare la [nature et les paramètres de chaque panneau](contracts/plugin-engine_publish_panel.md#nature-du-panneau). Le moteur applique les conditions universelles, assure le chronométrage et peut faire avancer la session sur une commande autorisée de l’animateur.

Un affichage simple ou une restitution autorisée peut avancer automatiquement à l’échéance de son chronomètre. Les phases liées à la réception des réponses sont propres aux panneaux d’interaction. Le moteur applique les [règles de visibilité des restitutions](contracts/plugin-engine_publish_panel.md#visibilité-des-restitutions) et poursuit le parcours lorsqu’une restitution doit être ignorée. Si les conditions automatiques de transition se réalisent pour tous les panneaux activés, la session peut se dérouler sans intervention de l’animateur, jusqu’à sa clôture.

L’animateur peut avancer dans les panneaux et naviguer dans les deux sens entre les étapes. Le passage au panneau de fin désigné par le plugin valide les résultats, même si les réglages en masquent la restitution. Une étape dont les résultats sont validés affiche ce panneau lorsqu’on y revient, selon les règles de visibilité. La [relance](contracts/engine-plugin_finalize.md#validation-des-résultats-et-relance) repart du début et, pour une étape validée, exige une demande explicite de l’animateur. À chaque fermeture d’un panneau de réponse, le plugin interprète l’historique des tentatives enregistrées.

Kahoot fournit un exemple de rythme pour un quiz animé. Sa documentation indique que les résultats d’une question apparaissent quand tous les joueurs ont répondu ou quand le chronomètre expire. Elle documente aussi, pour les questions ouvertes, le choix de l’hôte d’afficher les réponses ou de passer à la suite. Pour quiz-engine, la commande d’avancement anticipé de l’animateur est une règle explicite du moteur. [Résultats des questions dans Kahoot](https://support.kahoot.com/hc/en-us/articles/360039900153-Tips-for-hosting-a-live-game), [Questions ouvertes dans Kahoot](https://support.kahoot.com/hc/en-us/articles/26630693428883-Kahoot-questions-How-to-use-open-ended-questions)

## Entrer dans la partie et en sortir

Le moteur fournit le sas technique pour connecter un joueur à une partie en préparation ou déjà lancée, selon ses règles d’accès. Une fois la partie terminée, le lien de participation mène directement à l’écran générique « Partie terminée », y compris pour quelqu’un qui arrive après la clôture. Cet écran est commun à toutes les parties et ferme le parcours de jeu. Un podium, une correction ou un récapitulatif restent des panneaux de restitution fournis par des plugins.

## Rôles et accès

| Rôle | Connexion au site | Droits |
| --- | --- | --- |
| Administrateur | Intervient hors de l’application | Développe, déploie et configure le site, notamment via le fichier `.env`. |
| Modérateur | Compte connecté | Gère le site et peut débloquer une situation, par exemple en donnant le droit d’écriture sur un jeu à une personne connectée. Son rôle de modération ne lui donne aucun accès aux réponses, scores ou résultats des participants. |
| Utilisateur | Compte connecté | Peut jouer, créer des jeux et lancer des parties. Si la conservation des résultats est activée, les sessions qu’il lance sont enregistrées dans son espace. |
| Invité | Sans compte connecté | Peut rejoindre une session et consulter en lecture seule les jeux dont les paramètres de confidentialité l’autorisent. |

L’animateur est la personne qui lance et pilote une partie. Le lancement d’une session nécessite un utilisateur connecté disposant des droits nécessaires. Les droits d’écriture sur un jeu et l’accès aux résultats d’une partie sont distincts.

### Création et récupération d’un compte autonome

En mode autonome, une personne peut créer son compte elle-même. Son profil comporte un pseudo unique sur le site, un nom et un prénom. Elle se connecte avec son pseudo ou son adresse e-mail si elle en a renseigné une. L’adresse e-mail est facultative et, lorsqu’elle est renseignée, unique sur le site. Elle n’est pas vérifiée par l’envoi d’un lien. Pour l’affichage dans les journaux et les sessions, la personne choisit entre son pseudo, son prénom, son prénom suivi de son nom, ou son nom suivi de son prénom. À la création, elle choisit une question secrète parmi cinq questions proposées et définit sa réponse. Au moment d’enregistrer le compte, une fenêtre de dialogue lui demande de confirmer sa question.

Les cinq questions secrètes sont communes à toutes les installations et traduisibles :

- Quel est le nom du sport ou de l’activité que tu préfères ?
- Dans quelle ville es-tu né ?
- Quel est le prénom de ton ami d’enfance ?
- Quel était le nom de ton école primaire ?
- Quel est le titre de ton livre préféré ?

Une personne connectée peut modifier sa question secrète et sa réponse depuis son profil. Pour enregistrer ce changement, elle confirme la nouvelle réponse secrète.

Une personne connectée peut supprimer elle-même son compte depuis son profil. Cette suppression entraîne celle des jeux dont elle est propriétaire, de leurs sessions et des données associées. Avant la suppression, l’interface présente ces conséquences et demande confirmation.

En cas d’oubli du mot de passe, la récupération par la question secrète est privilégiée. Une réponse correcte permet de définir immédiatement un nouveau mot de passe. Sans être connectée, une personne peut aussi signaler sa demande à l’aide d’un bouton. La demande apparaît sur la page d’accueil des modérateurs, qui peuvent essayer de contacter la personne s’ils la connaissent, ou par e-mail si une adresse est renseignée. Ce recours est prévu pour les cas extrêmes. Les autres modalités de ces parcours et leur vérification restent à préciser.

Pour la récupération par question secrète, deux réponses incorrectes entraînent une pause de cinq minutes. Une nouvelle réponse incorrecte entraîne ensuite une pause de quinze minutes. Une autre réponse incorrecte entraîne le blocage du compte et son signalement pour modération. Pendant ce blocage, son propriétaire ne peut pas se connecter, même avec son mot de passe habituel. Si le compte reste bloqué pendant le délai configuré par `accounts.blocked_retention_days` dans `config.ini` (62 jours par défaut), il est supprimé définitivement avec ses jeux et leurs sessions. La prise en charge d’une demande ne suffit pas à arrêter ce délai : une action de modération consiste à débloquer le compte, avec ou sans mot de passe provisoire. Un tiers connaissant son identifiant peut provoquer ce blocage par des tentatives incorrectes : la modération doit donc surveiller les comptes signalés avant leur échéance.

En installation autonome uniquement, la suppression à l’expiration de ce délai est effectuée automatiquement dès que possible, sans intervention d’un modérateur. Si l’application est arrêtée à l’échéance, elle effectue la suppression à son prochain démarrage. Pour les comptes gérés par un système externe, leurs règles et décisions de suppression relèvent de ce système ; Quiz Engine n’applique pas ce délai à ces comptes.

Une connexion réussie avec le mot de passe habituel, une récupération réussie par question secrète ou un déblocage par un modérateur remet à zéro le compteur des réponses secrètes incorrectes.

Pour la connexion directe par pseudo ou e-mail et mot de passe, cinq mots de passe incorrects entraînent une pause de cinq minutes, puis cinq nouvelles erreurs entraînent une pause de quinze minutes. Après cinq erreurs supplémentaires, le compte est bloqué et signalé pour modération, selon les mêmes règles de déblocage et de suppression après le délai configuré. La récupération par question secrète est indisponible pendant ce blocage.

Une connexion réussie, une récupération réussie par question secrète ou un déblocage par un modérateur remet à zéro le compteur des mots de passe incorrects.

Après vérification de l’identité du propriétaire, un modérateur peut débloquer le compte en le remettant à l’état normal ou en lui attribuant un mot de passe provisoire. Dans ce dernier cas, son remplacement est obligatoire à la prochaine connexion.

Avant le déblocage, une fenêtre de dialogue demande au modérateur de confirmer son action.

Le site génère le mot de passe provisoire dans un format facile à retaper, par exemple une suite de lettres majuscules comme `ADPQDMNE`. Il expire 24 heures après sa génération. Le choix précis de sa longueur et de son alphabet reste à définir. Le modérateur le transmet par ses propres moyens, notamment par e-mail s’il dispose d’une adresse ou directement à la personne qu’il connaît.

À l’expiration du mot de passe provisoire, un compte qui était bloqué avant sa génération est de nouveau bloqué et le délai configuré repart de zéro. Pour une demande d’aide au modérateur concernant un compte qui n’était pas bloqué, l’expiration ne bloque pas le compte et l’ancien mot de passe reste utilisable.

Tant qu’un mot de passe provisoire est actif, la page de connexion indique explicitement qu’il est attendu et propose un lien pour utiliser le mot de passe actuel. Les deux parcours utilisent la même page et le même backend. Si le mot de passe provisoire est accepté, la personne doit définir un nouveau mot de passe ; après ce changement, seul le nouveau mot de passe fonctionne. Si elle choisit le lien vers le mot de passe actuel, l’interface demande l’identifiant et ce mot de passe, en expliquant la procédure en cours et en précisant qu’il ne faut saisir ni le mot de passe provisoire ni le futur mot de passe. Une connexion réussie avec le mot de passe actuel supprime le mot de passe provisoire. Après un échec avec le mot de passe actuel, la prochaine tentative présente à nouveau le parcours du mot de passe provisoire.

La connexion se déroule en plusieurs temps sur la même page. Le premier demande uniquement le pseudo ou l’adresse e-mail. Les temps suivants demandent le mot de passe selon l’état du compte. Des textes explicites distinguent le parcours du mot de passe provisoire et celui du mot de passe actuel pendant qu’un mot de passe provisoire est actif.

Si le pseudo ou l’adresse e-mail saisi ne correspond à aucun compte, une erreur est affichée dès cette première étape. La personne peut revenir à l’étape de l’identifiant pour changer de compte pendant la connexion.

Le site conserve pendant trois mois une trace du déblocage indiquant le modérateur qui l’a effectué, le moment de l’action et si un mot de passe provisoire a été attribué.

En mode autonome, le modérateur doit connaître la personne pour vérifier son identité. Une adresse e-mail, si elle existe, peut faciliter les échanges. Ce mode convient principalement à une petite communauté dont les membres peuvent se reconnaître.

La page d’accueil des modérateurs affiche le nombre de comptes bloqués. Leur liste est accessible sur une page dédiée. Pour chaque compte, elle présente le pseudo, le nom, le prénom et le motif du blocage, ainsi qu’un bouton permettant d’afficher l’adresse e-mail dans une fenêtre de dialogue lorsqu’elle existe.

Chaque compte bloqué comporte aussi un encadré rectangulaire indiquant la date limite de suppression et le temps restant. La partie gauche de l’encadré est remplie proportionnellement au temps écoulé depuis le blocage ; le reste est transparent. Par exemple, lorsque 40 % du délai configuré se sont écoulés, 40 % de la largeur est remplie.

En mode autonome, la récupération d’un compte est le seul cas dans lequel un modérateur peut voir l’adresse e-mail d’une autre personne. Cet accès lui permet de traiter la demande de récupération lorsque l’adresse est renseignée.

Une connexion déléguée à un fournisseur comme Keycloak, avec gestion des e-mails, est préférable lorsqu’un tel service est disponible. Le mode autonome reste disponible.

Le premier rôle de modérateur est attribué directement en SQL dans la base de données, aussi bien en local qu’en production. Un modérateur peut ensuite attribuer ce rôle à une autre personne disposant d’un compte connecté. Une attribution directe en base reste également possible.

### Catalogue des jeux

La liste publique affiche les jeux publics des membres et des groupes ouverts. La publication est encouragée et proposée par défaut à la création. Un membre retrouve aussi les jeux accessibles par propriété, appartenance ou partage. Un favori est personnel et reste enregistré si le jeu cesse d’être accessible. À la fin d’une session, le moteur pourra enregistrer un like par joueur pour cette session.

### Propriété et modification des jeux

Un jeu appartient soit à une personne, soit à un groupe. Il figure dans le catalogue de son unique propriétaire. Les membres d’un groupe peuvent y créer des jeux collectifs. La personne qui crée un jeu collectif dispose des droits liés à son appartenance. Un membre ordinaire crée le jeu avec la confidentialité par défaut. Les responsables du groupe propriétaire administrent les jeux du groupe quel que soit leur état de validation. Ces droits sont attachés à chaque appartenance qui porte cette responsabilité.

La confidentialité, les partages et la validation éditoriale se règlent indépendamment. L’état technique du jeu dépend de la disponibilité des plugins et de la vérification des étapes.

- **Confidentialité.** Un jeu public se consulte en lecture seule selon les règles du catalogue. Un jeu privé se consulte avec une autorisation, notamment par le propriétaire individuel, les personnes invitées sur un jeu individuel, les membres du groupe propriétaire ou invité sur un jeu collectif et les modérateurs. Tous les membres du groupe propriétaire peuvent consulter ses jeux privés. L’accès à une session, y compris celle d’un jeu privé, suit les règles de la session indépendamment de l’accès au contenu de préparation.
- **Partage.** Le propriétaire individuel peut partager un jeu avec des personnes. Les responsables du groupe propriétaire peuvent partager un jeu collectif avec d’autres groupes, qu’il soit validé ou non. Chaque partage porte sur un jeu précis. La lecture seule autorise la consultation. La modification inclut la consultation et s’applique tant que les règles de validation l’autorisent. Les membres héritent des droits accordés à leur groupe. Les responsables des groupes invités disposent des mêmes droits que leurs autres membres pour ce partage. Si plusieurs autorisations s’appliquent, le moteur retient la plus permissive dans les limites de la validation.
- **Validation éditoriale.** Le propriétaire individuel ou les responsables du groupe propriétaire peuvent valider ou dévalider le jeu. La validation réserve la modification au propriétaire individuel ou aux responsables du groupe propriétaire, avec les prérogatives de modification des modérateurs du site. Les droits de modification des collaborateurs sont conservés et s’appliquent à nouveau après dévalidation. Une modification autorisée laisse la validation en place. La validation éditoriale exprime le choix de protéger un contenu jugé abouti. La certification, la vérification des étapes et la validation des plugins suivent leurs propres règles.

L’administration couvre la confidentialité, l’octroi et le retrait des partages, la validation éditoriale, le transfert et la suppression du jeu. Elle relève du propriétaire individuel ou des responsables du groupe propriétaire. Les modérateurs du site peuvent intervenir sur le contenu et gérer les droits individuels dans le cadre de la modération. Le partage d’un jeu collectif relève exclusivement des responsables du groupe propriétaire.

| Rôle | Lecture privée | Modification d’un jeu non validé | Modification d’un jeu validé | Administration |
| --- | --- | --- | --- | --- |
| Propriétaire individuel | Oui | Oui | Oui | Oui |
| Personne invitée en lecture | Oui | Non | Non | Non |
| Personne invitée en modification | Oui | Oui | Non | Non |
| Responsables du groupe propriétaire | Oui | Oui | Oui | Oui |
| Membres ordinaires du groupe propriétaire | Oui | Oui | Non | Non |
| Membres d’un groupe invité en lecture | Oui | Non | Non | Non |
| Membres d’un groupe invité en modification | Oui | Oui | Non | Non |
| Modérateurs du site | Oui | Oui | Oui | Selon leurs prérogatives de modération |

Le propriétaire individuel ou les responsables du groupe propriétaire peuvent demander un transfert à une personne ou à un groupe. La demande reste en attente sans échéance. Le propriétaire individuel ou les responsables du groupe propriétaire peuvent l’annuler tant qu’elle n’a pas été acceptée. La personne destinataire ou les responsables du groupe destinataire peuvent l’accepter. Jusque-là, le jeu reste dans le catalogue de son propriétaire actuel avec ses droits. L’acceptation est irrévocable et intègre le jeu au catalogue du nouveau propriétaire. Avant la demande, l’interface annonce la fin des droits liés à la propriété actuelle et liste les partages qui seront supprimés définitivement. Le destinataire est également averti avant d’accepter. La suppression des partages et le changement de propriétaire prennent effet dans la même opération, à l’acceptation. L’annulation préserve les droits existants. Si les partages concernés ont changé depuis la demande, le propriétaire actuel doit annuler la demande et en confirmer une nouvelle.

La suppression du compte ou du groupe propriétaire entraîne la suppression de tous les jeux qui lui appartiennent, y compris ceux que d’autres personnes peuvent modifier. La suppression d’un jeu entraîne celle de toutes ses sessions, de leurs résultats conservés et des données associées.

Les [exemples d’utilisation](WORKFLOWS.md) montrent comment combiner ces règles.

## Participation

Un **participant** est une personne qui prend part à une session, avec ou sans compte. Dans une interface ludique, il peut être appelé « joueur ».

Une **participation** représente l’inscription d’une personne dans une session et les données associées, comme son pseudo, son état, ses réponses et ses résultats. Une personne peut avoir plusieurs participations dans la même session, notamment si elle perd son lien de reprise et rejoint à nouveau. L’animateur peut ensuite les fusionner selon les règles de la session.

## Participer avec ou sans compte

| Mode | Ce que cela signifie |
| --- | --- |
| Avec compte | Un participant authentifié peut être relié à son compte pour un usage défini, comme retrouver ses résultats ou suivre un parcours. Le lien avec le compte et l’historique conservé dépendent de la finalité du traitement. |
| Invité | Un participant peut rejoindre une partie ouverte sans créer de compte. Le moteur peut le reconnaître dans la session pour lui permettre de reprendre sa participation. L’usage d’un pseudo ou d’un identifiant temporaire peut toujours impliquer des données personnelles. |

Le mode d’accès et la conservation sont deux décisions distinctes. Les données nécessaires pendant une session peuvent être utilisées temporairement. Si des données personnelles sont traitées, avec ou sans compte, il faut définir la finalité, la base légale, les données nécessaires, les accès et la durée de conservation. L’information est due dès la collecte et l’exercice des droits doit être prévu selon le traitement. Cela couvre aussi les réponses, exports et journaux qui contiennent des données personnelles. [Principes du RGPD, CNIL](https://www.cnil.fr/fr/comprendre-le-rgpd/les-six-grands-principes-du-rgpd), [Durées de conservation, CNIL](https://www.cnil.fr/fr/passer-laction/les-durees-de-conservation-des-donnees)

### Panneau cookies et avertissements

Avant de rejoindre une session, chaque participant voit un panneau complet et explicite, accessible à nouveau à tout moment. Il présente les cookies et leurs finalités, les données utilisées pour la session, les usages activés, les destinataires, la durée de conservation et les modalités d’exercice des droits. Il avertit que les réponses libres peuvent contenir des informations identifiantes, y compris si elles sont conservées sous un pseudonyme technique.

Lorsque la conservation facultative de résultats associés à l’identité est activée, ce même panneau recueille le choix individuel du participant. Il permet de choisir séparément les usages et les cookies soumis au consentement, de les accepter ou de les refuser, puis de modifier ou retirer son consentement. La participation reste possible en cas de refus des usages facultatifs. Les informations et les choix tiennent compte de la configuration de la session, y compris en lancement à blanc ou sans conservation.

Le responsable du traitement, les bases légales et les conséquences des choix doivent être indiqués. L’acceptation ou le refus des traceurs soumis au consentement doit être aussi simple, et aucun de ces traceurs ne doit être déposé avant consentement. [Information des personnes, CNIL](https://www.cnil.fr/fr/conformite-rgpd-information-des-personnes-et-transparence), [Cookies et autres traceurs, CNIL](https://www.cnil.fr/fr/cookies-et-autres-traceurs/regles/cookies/FAQ)

### Choisir l’usage des données du jeu

| Cas | Pendant la partie | Après la clôture |
| --- | --- | --- |
| Conservation facultative d’un résultat associé au joueur | Le joueur peut refuser que son résultat reste associé à son identité et participer. Il peut voir son score dans la partie. | En cas de refus, le moteur conserve le score en base sous un pseudonyme technique propre à la partie, par exemple `player001`. Il supprime le lien avec le nom, le pseudo de jeu, le compte et l’adresse e-mail. Aucun e-mail de résultat n’est envoyé, même si le joueur a un compte. |
| Collecte nécessaire à l’activité | En lancement réel, les champs indispensables sont requis pour que la réponse soit utilisable, par exemple pour inscrire quelqu’un à un week-end. L’animateur peut toujours lancer la même activité **à blanc** pour tester le parcours sans recueillir d’informations réelles. | Le lancement réel conserve les réponses selon la finalité annoncée. Le lancement à blanc ne crée ni inscription ni résultat à conserver ou à envoyer. |
| Jeu sans collecte de résultats | Le nom ou le pseudo et les données de jeu servent temporairement pendant la session. | À la clôture qui affiche « Partie terminée », le moteur efface définitivement les données de participation de cette session, dont les noms, pseudos, réponses et scores. Aucun résultat n’est envoyé par e-mail. |

À la création, le créateur déclare les usages autorisés. Un jeu créé sans conservation des résultats ni envoi garde ces usages désactivés à chaque lancement. Au lancement réel, l’animateur choisit pour toute la session si la conservation des résultats est activée, dans la limite des usages autorisés à la création. Si elle est activée, chaque joueur voit en clair quelles données seront conservées, pour quels usages, pendant combien de temps et qui pourra y accéder. Pour la conservation facultative de résultats associés à son identité, chaque joueur donne ou refuse explicitement son consentement. Les résultats sauvegardés sont conservés et accessibles sur le site pendant une durée limitée. L’administrateur configure cette durée pour l’ensemble du site dans le fichier `.env`. À l’expiration, le moteur efface les résultats sauvegardés. L’animateur et les participants de la partie peuvent consulter les résultats sauvegardés sur le site et les télécharger en JSON ou en PDF. Les exports appliquent les mêmes règles d’identification que l’affichage sur le site. À la clôture, le refus de conserver un résultat associé au joueur entraîne la suppression des données qui le relient au score, y compris toute table de correspondance. Le pseudonyme technique ne sert qu’à distinguer les scores dans cette partie. Le podium affiché en direct peut encore montrer le nom utilisé pendant la partie, avant l’écran de clôture. Après la clôture, les autres participants et l’animateur voient uniquement `player001` et le score dans les résultats partagés auxquels ils ont accès, sur le site ou dans un éventuel récapitulatif envoyé par e-mail. Dans un jeu sans conservation, l’effacement couvre aussi les scores. Le compte éventuel reste indépendant et le moteur peut signaler que la partie est terminée sans conserver de données de joueurs.

Les données sont réservées aux finalités annoncées pour le jeu. Elles ne servent ni à une finalité de tiers, ni à constituer des profils ou des statistiques automatisées sur les joueurs. Une restitution prévue pour la partie, comme le total des votes, reste une sortie du jeu.

La décision de l’animateur active un usage côté produit. Si la base légale de cet usage est le consentement, celui-ci doit être libre, spécifique, éclairé et exprimé par une action positive. Il doit pouvoir être démontré et retiré simplement. L’information à la collecte reste requise lorsque le traitement repose sur une autre base légale. [Consentement, CNIL](https://www.cnil.fr/fr/les-bases-legales/consentement), [Information des personnes, CNIL](https://www.cnil.fr/fr/conformite-rgpd-information-des-personnes-et-transparence)

Pour un formulaire lancé en réel, le responsable du traitement détermine la base légale adaptée et informe les participants de la finalité, des champs obligatoires, des conséquences si ces champs restent vides et de la durée de conservation. [Information des personnes, CNIL](https://www.cnil.fr/fr/conformite-rgpd-information-des-personnes-et-transparence)

## Sauvegarde et conservation

La **sauvegarde du jeu** enregistre sa préparation et ses modifications pour les futures sessions. La **conservation des résultats** désigne les données d’une session gardées après sa clôture, selon les choix et les règles applicables.

## Portabilité et assistance à la préparation

Un utilisateur autorisé pourra exporter un jeu complet dans un fichier JSON indépendant de son instance, puis l’importer pour créer un jeu ou mettre à jour un jeu existant. Le fichier contient les informations nécessaires au fonctionnement du jeu, notamment son parcours ordonné et les configurations des plugins. Il exclut les données des utilisateurs, les droits d’accès, les historiques de sessions et les résultats des participants. L’export du jeu est distinct des exports de résultats d’une session.

Quiz-engine pourra fournir un prompt permettant de créer ou de modifier ce fichier avec un LLM externe. Le prompt décrit le format, les contraintes et les plugins disponibles sur l’instance. L’utilisateur choisit son outil et transmet lui-même les données nécessaires. Le JSON peut aussi être modifié manuellement. Aucun accès à une API de LLM, aucune clé API, aucun abonnement ni fournisseur particulier ne sont requis par Quiz-engine.

Le moteur orchestre le format, les validations et la génération du prompt. Chaque plugin décrit et vérifie ses propres données. Les exigences d’import et d’export sont précisées dans le [contrat de configuration](contracts/engine-plugin_configure.md#portabilité-des-jeux-et-assistance-à-la-préparation).

## Vocabulaire technique et affichage

Le modèle technique distingue le **jeu** et ses **étapes de jeu** de la **session** et de ses **étapes de session**. Au lancement, la session utilise une copie figée du jeu sauvegardé.

Dans l’interface de préparation, le terme **jeu** est utilisé pour tous les usages, y compris les formulaires et les évaluations.

Dans l’interface, le terme qui désigne la session est choisi par le créateur lors de la préparation du jeu parmi les libellés configurés par l’administrateur pour le site. Chaque libellé comporte un genre grammatical explicite. Le terme par défaut est « partie ». La session conserve le libellé utilisé à son lancement. Les mots techniques restent stables lorsque le libellé affiché change. Les formulations adaptées, notamment pour l’élision, restent à définir.

## Plugins, étapes et panneaux

- Un **plugin** est le module qui apporte un comportement et, selon l’usage, des panneaux.
- Une **étape de jeu** est un élément du parcours préparé et configuré dans un jeu. Une **étape de session** correspond à cette étape dans une session lancée, avec ses données et son état propres.
- Un **panneau** désigne un moment du déroulement d’une étape, par exemple le panneau de réponse. Il peut avoir plusieurs **vues**, notamment une vue joueur et une vue animateur, adaptées à leurs rôles.

Les familles déterminent les règles du moteur applicables aux plugins. Les sous-familles servent au classement. Le [contrat d’identification](contracts/engine-plugin_identify.md#famille) définit le catalogue et les paramètres associés.

| Famille | Exemples |
| --- | --- |
| Présentation | Slide, consigne, présentation d’un contenu. |
| Activité interactive | QCM, question ouverte, quiz chronométré ou parcours évalué. |
| Contribution | Brainstorming, formulaire, sondage ou vote. |
| Restitution | Graphique de réponses, correction, rapport individuel, classement ou podium. |

En V1, le créateur compose le parcours en choisissant et en ordonnant les étapes fournies par les plugins. Chaque plugin définit les panneaux de son activité et peut notamment proposer un podium intermédiaire au sein de son étape, sans étape de podium distincte. Pour une restitution finale de la session, le créateur peut ajouter une étape utilisant un plugin de restitution adapté, par exemple un podium final avec son animation. Un devoir de classe peut aussi se terminer après la dernière question ou sa correction, puis afficher l’écran générique de fin.

En V1, le plugin qui pose une question affiche lui-même les résultats propres à cette question, par exemple la répartition des votes. Un plugin de restitution ou de graphique utilise les données générales que le moteur peut fournir, comme la liste des joueurs, leur score total ou leur note globale. Il ne lit pas le contenu opaque d’un autre plugin. Les informations visibles suivent les permissions de la session et, après la clôture, les règles de conservation et de pseudonymisation définies plus haut.

## Paramètres de score du jeu et de la session

Les cinq modes déterminent quels résultats le moteur prend en compte et quand ils sont affichés automatiquement aux participants et sur l’écran principal. Les mêmes règles s’appliquent aux deux pour les restitutions intermédiaires et finales.

| Mode | Restitution intermédiaire à chaque étape validée | Restitution finale en fin de session |
| --- | --- | --- |
| Jeu | Note et score | Note et score |
| Jeu avec résultats à la fin | Aucun résultat affiché | Note et score |
| Interrogation | Note seule | Note seule |
| Interrogation avec résultats à la fin | Aucun résultat affiché | Note seule |
| Examen | Aucun résultat affiché | Aucun résultat affiché |

Les deux modes interrogation et le mode examen utilisent les notes seules. Le moteur n’enregistre pas de score dans ces modes. En mode examen, les notes sont validées selon le déroulement normal et l’animateur gère leur distribution. Les modalités de consultation et de distribution par l’animateur suivent les permissions et les règles de conservation de la session. Le moteur valide les résultats au panneau de fin même lorsque la restitution est interdite aux joueurs et à l’écran principal, puis applique les [règles de transition](contracts/engine-plugin_next_panel.md#restitution-ignorée).

Si un plugin est configuré pour afficher le résultat final de la session, il doit constituer la dernière étape du jeu. Cette règle concerne la restitution finale de la session. Les restitutions intermédiaires propres aux activités peuvent apparaître au cours du parcours. Si une étape suit la restitution finale, le jeu est signalé ⚠️ avec un encadré orange. Il reste sauvegardable et la session ne peut être lancée qu’après correction.


## Note et score

La **note** évalue les réponses ou les compétences. Le plugin calcule une note obtenue entière et un maximum entier par activité notée. Le moteur additionne séparément les notes obtenues et les maximums, sans plafonner le résultat. Un maximum nul est possible, par exemple `0/0` pour une activité sans note ou `1/0` pour un bonus.

Le **score** sert à la mécanique du jeu et peut tenir compte de la rapidité. Le plugin calcule le score et le résultat utilisé pour le calcul lié au temps en nombres entiers. Le moteur mesure le temps avec la précision prévue par les contrats et additionne tels quels les scores d’étape validés et autorisés. La cohérence des barèmes relève du développement et de la configuration du jeu. Une activité peut produire une note, un score, les deux ou aucun des deux.

## Contrats de données par famille

Chaque famille aura ses propres contrats d’échange avec le moteur. Certaines données pourront être transmises sous forme de **contenu opaque**, dont le plugin comprend la structure et le sens. Par exemple, le moteur a besoin de connaître les destinataires autorisés d’une réponse. Le plugin de collecte définit ce que cette réponse signifie.

L’opacité concerne l’interprétation du contenu. Le contrat doit donner au moteur assez d’informations pour appliquer les permissions, le routage, la conservation et l’effacement, y compris lorsque le contenu opaque contient des données personnelles. Le cadrage des données universelles, des capsules opaques et des échanges figure dans [le document de travail des contrats](contracts/CADRAGE_ECHANGES.md). Le format précis, les champs, le versionnement et les échanges entre familles restent à spécifier.

Pendant une session, tous les joueurs partagent le même panneau de jeu. Le plugin peut faire évoluer localement chaque vue joueur, par exemple pour afficher une attente après une réponse. Le moteur orchestre les transitions entre panneaux et entre étapes. Pendant la collecte, le moteur achemine les événements vers les écrans autorisés. À la fermeture de chaque panneau de réponse, il transmet au backend du plugin l’historique des tentatives enregistré jusqu’à ce point. Les [règles de diffusion](contracts/engine-plugin_handle_action.md#diffusion-par-écran) s’appliquent aussi en mode examen, où les réponses reçues par l’écran de contrôle sont masquées par défaut et peuvent être affichées par l’examinateur.

Les paramètres et la configuration de la session sont sauvegardés et figés. Une mise à jour du code d’un plugin peut modifier le déroulement ou un recalcul, y compris pour une session déjà lancée. Un recalcul après clôture reste possible si les éléments nécessaires sont encore disponibles et si les règles de conservation l’autorisent.

Le moteur peut aussi fournir des indicateurs de fonctionnement, comme le nombre de joueurs ayant répondu. Les mises à jour propres à l’activité suivent le [contrat des mises à jour](contracts/plugin-engine_update.md).

## Points à spécifier dans les contrats

- Décrire les mises à jour en continu et les transitions de panneau et d’étape, dont la fin d’un chronomètre et la commande de l’animateur. Décrire les vues locales et leur reprise sur le panneau commun.
- Définir les données générales que le moteur expose aux plugins de restitution en V1. Éprouver le contrat sur une slide, une question avec correction et une restitution de scores globaux.
- Préciser les modalités d’exercice des droits. Décrire comment le moteur reconnaît les lancements à blanc, applique les choix individuels et efface les données concernées à la clôture.
