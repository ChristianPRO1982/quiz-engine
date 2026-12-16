# Vision de quiz-engine

Ce document cadre le produit avant toute reprise du développement. « Moteur générique » désigne le *dumb engine*. Le projet doit pouvoir accueillir des expériences aussi différentes qu’un quiz compétitif en direct, une évaluation en classe, un formulaire à compléter à son rythme ou un sondage collectif. Ces usages servent à éprouver les frontières du moteur.

## Le moteur orchestre, les plugins définissent l’expérience

| Responsabilité | Moteur | Plugins |
| --- | --- | --- |
| Participants | Reconnaître le participant dans la session, gérer son accès et sa reprise, appliquer les permissions. | Recevoir le contexte de participation nécessaire à l’activité. |
| Avancement | Suivre la position et l’état des participants, exécuter les transitions et permettre à l’hôte habilité de faire avancer la partie. | Définir les conditions d’avancement propres à l’activité et signaler quand elles sont remplies. |
| Distribution | Acheminer les actions vers le bon plugin et livrer les informations aux destinataires autorisés. | Interpréter les actions, produire les informations utiles et indiquer à quel public elles s’adressent. |
| Données | Gérer les données et appliquer les règles d’accès, de distribution et de conservation. | Déclarer les données nécessaires et donner un sens aux réponses, résultats et autres sorties de l’activité. |
| Interfaces | Fournir le sas technique et l’écran générique de fin de session. | Fournir les panneaux de lecture, de jeu et de restitution, avec les vues hôte et joueur propres à l’activité. |

Un moteur peut savoir que Camille a terminé une étape et qu’Ali y est encore. Le plugin décide ce que « terminer » implique pour cette activité. Une distribution peut viser un joueur, l’hôte, un groupe ou une autre activité autorisée. Une correction, une note, un score, un classement ou un podium relèvent des plugins qui en ont besoin. Une activité peut se dérouler sans score.

## Avancer dans une partie

Le plugin définit les conditions qui rendent l’avancement possible. Pour un QCM en direct, il peut signaler que tous les joueurs attendus ont répondu ou que le temps est écoulé. Le moteur suit l’état de la partie, applique la transition et en informe les participants concernés. L’hôte habilité peut aussi faire avancer la partie avant que les conditions du plugin soient remplies. Le plugin traite alors les données réellement obtenues et décide de leur interprétation.

Kahoot fournit un exemple de rythme pour un quiz animé. Sa documentation indique que les résultats d’une question apparaissent quand tous les joueurs ont répondu ou quand le chronomètre expire. Elle documente aussi, pour les questions ouvertes, le choix de l’hôte d’afficher les réponses ou de passer à la suite. Pour quiz-engine, la commande d’avancement anticipé de l’hôte est une règle explicite du moteur. [Résultats des questions dans Kahoot](https://support.kahoot.com/hc/en-us/articles/360039900153-Tips-for-hosting-a-live-game), [Questions ouvertes dans Kahoot](https://support.kahoot.com/hc/en-us/articles/26630693428883-Kahoot-questions-How-to-use-open-ended-questions)

## Entrer dans la partie et en sortir

Le moteur fournit le sas technique pour connecter un joueur à une partie en préparation ou déjà lancée, selon ses règles d’accès. Une fois la partie terminée, le lien de participation mène directement à l’écran générique « Partie terminée », y compris pour quelqu’un qui arrive après la clôture. Cet écran est commun à toutes les parties et ferme le parcours de jeu. Un podium, une correction ou un récapitulatif restent des panneaux de restitution fournis par des plugins.

## Participer avec ou sans compte

| Mode | Ce que cela signifie |
| --- | --- |
| Avec compte | Un participant authentifié peut être relié à son compte pour un usage défini, comme retrouver ses résultats ou suivre un parcours. Le lien avec le compte et l’historique conservé dépendent de la finalité du traitement. |
| Invité | Un participant peut rejoindre une partie ouverte sans créer de compte. Le moteur peut le reconnaître dans la session pour lui permettre de reprendre sa place. L’usage d’un pseudo ou d’un identifiant temporaire peut toujours impliquer des données personnelles. |

Le mode d’accès et la conservation sont deux décisions distinctes. Les données nécessaires pendant une session peuvent être utilisées temporairement. Si des données personnelles sont traitées, avec ou sans compte, il faut définir la finalité, la base légale, les données nécessaires, les accès et la durée de conservation. L’information est due dès la collecte et l’exercice des droits doit être prévu selon le traitement. Cela couvre aussi les réponses, exports et journaux qui contiennent des données personnelles. [Principes du RGPD, CNIL](https://www.cnil.fr/fr/comprendre-le-rgpd/les-six-grands-principes-du-rgpd), [Durées de conservation, CNIL](https://www.cnil.fr/fr/passer-laction/les-durees-de-conservation-des-donnees)

### Choisir l’usage des données du jeu

| Cas | Pendant la partie | Après la clôture |
| --- | --- | --- |
| Conservation facultative d’un résultat associé au joueur | Le joueur peut refuser que son résultat reste associé à son identité et participer. Il peut voir son score dans la partie. | En cas de refus, le moteur conserve le score en base sous un pseudonyme technique propre à la partie, par exemple `player001`. Il supprime le lien avec le nom, le pseudo de jeu, le compte et l’adresse e-mail. Aucun e-mail de résultat n’est envoyé, même si le joueur a un compte. |
| Collecte nécessaire à l’activité | En lancement réel, les champs indispensables sont requis pour que la réponse soit utilisable, par exemple pour inscrire quelqu’un à un week-end. Le maître du jeu peut toujours lancer la même activité **à blanc** pour tester le parcours sans recueillir d’informations réelles. | Le lancement réel conserve les réponses selon la finalité annoncée. Le lancement à blanc ne crée ni inscription ni résultat à conserver ou à envoyer. |
| Jeu sans collecte de résultats | Le nom ou le pseudo et les données de jeu servent temporairement pendant la session. | À la clôture qui affiche « Partie terminée », le moteur efface définitivement les données de participation de cette session, dont les noms, pseudos, réponses et scores. Aucun résultat n’est envoyé par e-mail. |

À la création, le créateur déclare les usages autorisés. Un jeu créé sans sauvegarde ni envoi garde ces usages désactivés à chaque lancement. En mode réel, le maître du jeu confirme les usages facultatifs permis pour la partie. Leur activation ne vaut pas accord du joueur. À la clôture, le refus de conserver un résultat associé au joueur entraîne la suppression des données qui le relient au score, y compris toute table de correspondance. Le pseudonyme technique ne sert qu’à distinguer les scores dans cette partie. Le podium affiché en direct peut encore montrer le nom utilisé pendant la partie, avant l’écran de clôture. Après la clôture, les autres participants et l’animateur voient uniquement `player001` et le score dans les résultats partagés auxquels ils ont accès, sur le site ou dans un éventuel récapitulatif envoyé par e-mail. Dans un jeu sans conservation, l’effacement couvre aussi les scores. Le compte éventuel reste indépendant et le moteur peut signaler que la partie est terminée sans conserver de données de joueurs.

Les données sont réservées aux finalités annoncées pour le jeu. Elles ne servent ni à une finalité de tiers, ni à constituer des profils ou des statistiques automatisées sur les joueurs. Une restitution prévue pour la partie, comme le total des votes, reste une sortie du jeu.

La décision du maître du jeu active un usage côté produit. Si la base légale de cet usage est le consentement, celui-ci doit être libre, spécifique, éclairé et exprimé par une action positive. Il doit pouvoir être démontré et retiré simplement. L’information à la collecte reste requise lorsque le traitement repose sur une autre base légale. [Consentement, CNIL](https://www.cnil.fr/fr/les-bases-legales/consentement), [Information des personnes, CNIL](https://www.cnil.fr/fr/conformite-rgpd-information-des-personnes-et-transparence)

Pour un formulaire lancé en réel, le responsable du traitement détermine la base légale adaptée et informe les participants de la finalité, des champs obligatoires, des conséquences si ces champs restent vides et de la durée de conservation. [Information des personnes, CNIL](https://www.cnil.fr/fr/conformite-rgpd-information-des-personnes-et-transparence)

## Plugins, étapes et panneaux

- Un **plugin** est le module qui apporte un comportement et, selon l’usage, des panneaux.
- Une **étape** est une unité de progression dans une session. Elle peut être confiée à un plugin. Dans les anciens contrats, le nom technique est `Stage` et `StageRuntime` désigne l’interface d’exécution du plugin d’étape.
- Un **panneau** est la vue à travers laquelle un participant lit, joue, anime ou consulte une restitution.

Les familles servent à décrire des capacités. Le catalogue et les catégories techniques restent à définir.

| Famille | Exemples |
| --- | --- |
| Lecture | Slide, consigne, présentation d’un contenu. |
| Jeu ou évaluation | QCM, question ouverte, quiz chronométré ou parcours évalué. |
| Collecte | Sondage, formulaire, vote ou nuage de mots. |
| Restitution | Graphique de réponses, correction, rapport individuel, classement ou podium. |

Un quiz animé pourrait enchaîner slide, QCM et podium avec un avancement collectif. Une évaluation pourrait utiliser les mêmes familles avec un avancement individuel et une restitution réservée aux personnes autorisées. Un sondage pourrait enchaîner collecte et graphique sans score. Ces exemples laissent ouverte la composition d’une partie complète, notamment la possibilité d’un plugin qui définit son propre parcours.

## Contrats de données par famille

Chaque famille aura ses propres contrats d’échange avec le moteur. Certaines données pourront être transmises sous forme de **payload opaque**, dont le plugin comprend la structure et le sens. Par exemple, le moteur a besoin de connaître les destinataires autorisés d’une réponse. Le plugin de collecte définit ce que cette réponse signifie.

L’opacité concerne l’interprétation du contenu. Le contrat doit donner au moteur assez d’informations pour appliquer les permissions, le routage, la conservation et l’effacement, y compris lorsque le contenu opaque contient des données personnelles. Le choix du format, des champs, du versionnement et des échanges entre familles relève de la spécification à venir.

## Situations à préciser avant de rédiger les contrats

1. **Un joueur arrive ou se déconnecte au milieu d’une question.** Si un QCM se ferme quand tout le monde a répondu, compte-t-on les joueurs présents à l’ouverture ou aussi ceux qui arrivent en cours de question ? Si un joueur se déconnecte, attend-on son retour ou la fin du chrono ? Quand le plugin indique que la question est terminée, la partie avance-t-elle seule ou attend-elle l’action de l’hôte ? Pour un formulaire à son rythme, il faudra décrire séparément comment chaque joueur avance.
2. **L’hôte veut montrer un graphique après un vote.** Peut-il assembler une partie avec une slide, un sondage puis un plugin de graphique ? Si oui, comment le graphique reçoit-il les totaux produits par le sondage ? Ce parcours sert d’exemple pour écrire les contrats par famille.
3. **La partie se termine et le moteur applique le choix déjà fait.** Les trois cas sont définis plus haut. Il reste à écrire comment le moteur et les plugins reconnaissent une partie à blanc, ce que le moteur conserve ou efface dans chaque cas, et qui reçoit les résultats. Pour les données conservées, il reste aussi à préciser ce que le joueur doit savoir, la durée de conservation et comment il peut exercer ses droits.




1. il faut qu'il fasse pour le mieux. Si un joueur sort alors ça ne finira que grace au timer ou par le moteur. Si un joueur entre, il ne peut pas entrer dans la question en cours mais à la suivante, tant pi pour lui. La fin du timer change le panneau pas l'étape.
C'est un élément que je n'ai pas indiqué, un plugin a plusieurs panneaux, pour une slide souvent qu'un seul mais pas forcément, pour une question, un panneau d'accueil avec timer ou non, le panneau question avec timer ou non, le panneau de sortie avec timer ou non. Ce n'est pas obligatoire car c'est au plugin de choisir et le nombre de panneau et comment ils affichent et comment on le paramètre comme le timer. Il faut aussi un contrat entre le moteur et le plugin pour les données en continues pour les afficher sur un panneau.
2. pour la V1, il n'est pas possible de faire un graphique sur des données d'une question d'un autre plugin. Il faut que ce soit le plugin lui même qui affiche les résultats de sa question. La famille restitution/graphique sert pour les données générales qui ne sont pas dans un payload obsocure comme la liste des joueurs, leur score total, leurs bonnes réponses.
3. Au lancement de la partie le maitre de jeu donne le paramètre général de la session s'il y a une sauvegarde ou non. Si oui, les joueurs de façon individuel doivent dire de façon explicite leur consentement. Pour les aspects légaux CNIL et RGPD, il faut afficher en clair pour le joueur ce qui va être fait. La sauvegarde soit être assez limiter en temps sur le site mais téléchargeable en json ou pdf