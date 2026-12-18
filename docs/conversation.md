Je suis dans le refonte du plugin
J'aimerai stabiliser les termes à employé.

Tu trouveras des informations ici https://github.com/ChristianPRO1982/quiz-engine/blob/rebuild/quiz-engine/docs/VISION.md

Le projet fonctionne un peu comme un langage orienté objet
Niveau "class"
- moteur avec les données universelles
- plugin
- jeu : définition et paramétrage par un utilisateur sur le site pour définir comment le jeu va se comporter
 
Niveau "instance"
- joueur
- animateur d'une session
- joueurs dans une session
- session : copie de jeu avec des paramètres pouvant être différents de ce de jeu comme le fait d'être sauvegarder ou non
- question : copie de plugin




Pour stabiliser les termes, je te propose de garder ton intuition des **définitions** et des **instances**, tout en ajoutant une distinction : certaines choses décrivent une activité à l’avance, d’autres représentent ce qui se passe pendant son exécution.

Ta vision emploie déjà trois termes utiles : **plugin**, **étape** et **panneau**. Elle précise notamment qu’une étape peut avoir plusieurs panneaux et qu’elle ne se limite pas à une question : elle peut aussi être une slide, un sondage ou un podium. Je m’appuierais donc sur *étape* comme terme générique. [GitHub](https://github.com/ChristianPRO1982/quiz-engine/blob/rebuild/quiz-engine/docs/VISION.md?utm_source=chatgpt.com)

## 1. Les éléments définis avant une partie

| Terme proposé | Nom technique possible | Définition |
|---|---|---|
| **Moteur** | `Engine` | Socle commun qui orchestre les sessions, les participants, les transitions et la gestion des données. |
| **Plugin** | `Plugin` | Module qui apporte un type d’activité, son comportement et éventuellement ses panneaux. Exemples : QCM, slide, sondage, podium. |
| **Jeu** | `Game` | Parcours créé et configuré par un utilisateur. Il contient des paramètres généraux et une suite d’étapes. |
| **Étape de jeu** | `GameStep` | Élément configuré dans un jeu à partir d’un plugin. Par exemple : un QCM précis avec son énoncé, ses réponses et ses paramètres. |
| **Panneau** | `Panel` | Vue d’une étape : accueil, réponse, correction, etc. Une même étape peut en présenter plusieurs. |

La notion d’**étape de jeu** me semble être le maillon qui manque dans ta liste. Elle permet de distinguer :

- le **plugin QCM**, qui sait comment fonctionne un QCM ;
- l’**étape de jeu**, qui contient une question précise configurée par le créateur ;
- son **exécution**, lorsque cette question est jouée dans une session.

Par exemple, le même plugin QCM peut servir à créer cinquante questions différentes dans un jeu. Et la même question configurée peut ensuite être jouée dans plusieurs sessions.

## 2. Les éléments liés à une session

| Terme proposé | Nom technique possible | Définition |
|---|---|---|
| **Session** | `Session` | Une occurrence concrète d’un jeu : son lancement, ses paramètres effectifs, ses participants et son état d’avancement. |
| **Étape de session** | `SessionStep` | Une étape du jeu telle qu’elle existe dans une session donnée, avec son état et ses données propres à cette session. |
| **Participant** | `Participant` | Une personne ou identité qui occupe une place dans une session, avec ou sans compte. |
| **Joueur** | `Player` | Un participant qui prend part aux activités de la session. |
| **Animateur** | `Host` | Personne qui pilote une session, dans les limites de ses droits. |
| **Participation** | `Participation` | Lien entre un participant et une session : pseudo utilisé, statut, progression et autres données propres à cette participation. |

J’utiliserais **participant** comme terme générique du moteur, car ton projet doit aussi couvrir des formulaires ou des évaluations où le mot « joueur » peut sembler étrange. En revanche, dans l’interface d’un quiz, « joueur » reste très naturel.

De même, **animateur est un rôle dans une session**, pas forcément un type permanent de personne : un utilisateur peut animer une session et jouer dans une autre. Ta vision prévoit d’ailleurs qu’un utilisateur ou un invité puisse animer. [GitHub](https://github.com/ChristianPRO1982/quiz-engine/blob/rebuild/quiz-engine/docs/VISION.md?utm_source=chatgpt.com)

Je garderais donc cette distinction :

> **Utilisateur** : personne possédant un compte sur le site.  
> **Invité** : personne qui utilise le site sans compte connecté.  
> **Joueur / participant / animateur** : rôle ou place dans une session.

## 3. L’image d’ensemble

```mermaid
flowchart TD
    M["Moteur"] -->|orchestre| S["Session"]
    P["Plugin QCM"] -->|permet de définir| E["Étape de jeu : question"]
    G["Jeu"] -->|contient| E
    G -->|donne lieu à| S
    S -->|contient| ES["Étape de session"]
    E -->|sert de base à| ES
    ES -->|utilise| P
```

Prenons un exemple concret :

| Élément | Exemple |
|---|---|
| Plugin | **QCM** : comportement général d’une question à choix multiples |
| Jeu | **Quiz sur les sacrements** |
| Étape de jeu | « Combien y a-t-il de sacrements ? », avec ses choix et la bonne réponse |
| Session | Le quiz lancé dimanche après-midi par Marie |
| Étape de session | Cette question lorsqu’elle est jouée dans la session de dimanche |
| Participation | Pierre joue sous le pseudo « Plume » dans cette session |
| Donnée de participation | Pierre a répondu « 7 » à cette question |

## 4. Deux nuances sur ton analogie objet

Ton analogie est utile pour réfléchir, mais je ne classerais pas littéralement tous ces éléments en deux catégories « classe » et « instance ».

**Un jeu ressemble à un modèle de session**, mais c’est lui-même un objet créé par un utilisateur. Il peut exister indépendamment de toute session.

**Une question précise est configurée à partir d’un plugin**, mais il n’est pas nécessaire de la concevoir comme une copie complète du plugin. On peut la voir comme une **étape qui référence un type de plugin et possède sa propre configuration**. Puis son exécution produit un état et des réponses propres à chaque session. La façon exacte de l’implémenter reste à décider.

Enfin, pour ta « copie du jeu » au lancement, je recommanderais de parler d’**instantané du jeu** si tu souhaites qu’une session conserve la configuration utilisée lors de son lancement. Cela soulève une décision importante :

> Si le créateur modifie le jeu pendant qu’une session est en cours, la session continue-t-elle avec l’ancienne version ?

Mon conseil serait **oui** : la session utilise la configuration figée au lancement, avec ses propres paramètres autorisés, comme la sauvegarde. Il faudrait aussi préciser ce qu’il advient si le plugin lui-même change de version : ta vision identifie déjà ce point comme une question ouverte. [GitHub](https://github.com/ChristianPRO1982/quiz-engine/blob/rebuild/quiz-engine/docs/VISION.md?utm_source=chatgpt.com)

Pour commencer à stabiliser le vocabulaire, je retiendrais donc cette chaîne :

**Plugin → étape de jeu → étape de session**  
**Jeu → session → participations**

Le point qui mérite ton arbitrage est le mot **« étape »** : ta vision l’emploie actuellement pour une unité de progression *dans une session*. Je propose de l’employer aussi pour l’élément configuré *dans le jeu*, en précisant systématiquement « étape de jeu » ou « étape de session » lorsque la distinction compte. Cela te paraît-il correspondre à ta manière de concevoir le projet ?




Oui, c'est une allégorie mon idée de class / instance.
Une modification d'un jeu modifie uniquement les futures sessions lorsque le jeu sera sauvegarder. C'est normalement indiquer dans les docs https://github.com/ChristianPRO1982/quiz-engine/tree/rebuild/quiz-engine/docs




Oui, tu as raison : **c’est déjà défini dans ta documentation**, et j’aurais dû vérifier avant de te le présenter comme une recommandation à arbitrer. J’avais aussi pris ton image « classe / instance » trop littéralement.

Le document [CADRAGE_ECHANGES.md — Jeu et session](https://github.com/ChristianPRO1982/quiz-engine/blob/rebuild/quiz-engine/docs/contracts/CADRAGE_ECHANGES.md) précise bien que :

- la session utilise une **copie figée du jeu sauvegardé** au lancement ;
- une modification du jeu n’affecte ni les sessions en cours ni les sessions passées ;
- elle s’applique aux futures sessions lancées **après la sauvegarde** ;
- les paramètres choisis pour le lancement sont eux aussi figés pour la session.

Par exemple, si tu lances une première session, puis que tu modifies une question et sauvegardes le jeu, **la première session garde l’ancienne question** et la prochaine utilisera la nouvelle.

Pour notre travail sur les termes, je retiens donc :

| Terme | Sens proposé |
|---|---|
| **Jeu** | Définition sauvegardée et modifiable du parcours. |
| **Session** | Une exécution concrète du jeu, fondée sur sa copie figée au lancement, avec ses paramètres propres. |
| **Copie figée du jeu** | Le contenu et la configuration du jeu utilisés par cette session. |

Et je retire le caractère hypothétique de ma formulation précédente : **ce comportement fait déjà partie des règles du projet**.

Pour continuer la stabilisation du vocabulaire, il reste surtout à clarifier le pendant du jeu et de la session **au niveau du plugin** : comment nommer l’élément configuré par le créateur dans le jeu, puis cet élément lorsqu’il est exécuté dans une session. J’avais proposé « étape de jeu » et « étape de session », mais ce sont encore des propositions, pas des termes que tu as validés.




Le problème est qu'il y a un niveau développeur, facile à régler, et celui vernaculaire des utilisateurs.
Je trouve que session risque d'être trop mal compris ou accepté mais il est vrai que "partie" est trop orienté jeu même si la finalité est surtout là.

Je pensais que "jeu" et "étape de jeu" soient pour la partie préparation. Et "partie" et "étape de partie" pour une session. Mais je n'ai aucune convictions




Je trouve ta proposition **« jeu → partie » claire et naturelle**, surtout si l’usage principal reste le quiz animé. Elle a aussi l’avantage de distinguer immédiatement ce que l’on **prépare** de ce que l’on **lance**.

En revanche, j’utiliserais « étape de jeu » et « étape de partie » surtout dans la documentation, lorsqu’il faut être précis. Dans l’interface, le contexte permettra souvent de dire simplement **« étape »**.

| Contexte | Terme utilisateur | Exemple dans l’interface | Terme technique envisageable |
|---|---|---|---|
| Préparation | **Jeu** | « Créer un jeu » | `Game` |
| Préparation | **Étape** | « Ajouter une étape » | `GameStage` |
| Exécution | **Partie** | « Lancer une partie » | `Session` |
| Exécution | **Étape** | « Passer à l’étape suivante » | `SessionStage` |
| Pendant la partie | **Panneau** | Plutôt un terme de documentation | `Panel` |
| Pendant la partie | **Animateur** | « L’animateur a lancé la partie » | `Host` |
| Pendant la partie | **Participant** ou **joueur** | « 12 joueurs ont rejoint » | `Participant` ou `Player` |

Les noms techniques sont à confirmer selon les contrats existants : ta documentation emploie déjà notamment `Stage` et `StageRuntime`. Il ne faudrait pas les renommer par principe avant d’avoir établi précisément ce qu’ils représentent.

### La limite de « jeu » et « partie »

Ton hésitation est fondée : ces mots fonctionnent très bien pour un quiz, mais moins naturellement pour les autres usages prévus dans la vision.

| Usage | « Jeu / partie » | Ressenti |
|---|---|---|
| Quiz entre amis | « Créer un jeu », « lancer une partie » | Très naturel |
| Quiz pédagogique | « Créer un jeu », « lancer une partie » | Acceptable si l’approche est ludique |
| Évaluation scolaire | « Créer un jeu », « lancer une partie » | Possible, mais moins adapté à un devoir |
| Formulaire d’inscription | « Créer un jeu », « lancer une partie » | Peu naturel |
| Sondage | « Créer un jeu », « lancer une partie » | Compréhensible, mais étrange |

Le sujet concerne donc **les deux mots**, pas seulement « partie ». Remplacer uniquement « partie » par « session » laisserait subsister « créer un jeu » pour un formulaire.

### Ma recommandation : un vocabulaire générique, puis des mots adaptés à l’usage

Je garderais **un seul modèle dans le moteur**, mais je n’imposerais pas forcément les mêmes mots dans toutes les interfaces :

| Concept commun | Quiz | Évaluation | Formulaire ou sondage |
|---|---|---|---|
| Ce que l’on prépare | **Jeu** | **Évaluation** | **Formulaire** ou **sondage** |
| Ce que l’on lance | **Partie** | **Session d’évaluation** ou **passation** | **Collecte** ou **session** |
| Personne qui participe | **Joueur** | **Élève** ou **participant** | **Participant** ou **répondant** |
| Élément du parcours | **Étape** | **Étape** | **Étape** |

Mais je ne ferais pas de cette adaptation une obligation immédiate : il faut d’abord décider si ces usages non ludiques sont **des usages centraux dès la V1** ou surtout des possibilités que l’architecture doit garder ouvertes.

Si la V1 est principalement destinée à jouer, je choisirais sans hésiter :

> **Dans l’interface : jeu, partie, étape, joueur et animateur.**  
> **Dans le vocabulaire technique : game, session, stage, participant et host**, sous réserve de vérification des contrats.

Puis, si les formulaires et évaluations deviennent des usages importants, tu pourras faire évoluer le vocabulaire visible sans nécessairement remettre en cause le moteur. Il faudra alors penser aussi aux titres, boutons, messages et notifications, pas seulement au remplacement de quelques mots.

Une dernière nuance : « étape de partie » est précis pour nous, mais dans la documentation je dirais volontiers **« étape en cours »** ou **« exécution d’une étape »** quand on parle du déroulement. Une *étape de partie* peut désigner la copie figée de l’étape, tandis que son *exécution* désigne ce qui se passe quand les participants la traversent.

**Ma question pour trancher :** dans la première version que tu veux réellement mettre à disposition, le formulaire d’inscription et l’évaluation scolaire sont-ils des usages attendus, ou d’abord des exemples pour vérifier que ton moteur reste suffisamment générique ?




Peut être mettre une option de nom de session lors de la préparation d'un jeu. Du rebranding et par défaut en paramètre config.ini le terme "partie"




Oui, c’est une piste intéressante : le moteur garde le concept technique **`session`**, tandis que le créateur choisit le mot présenté aux utilisateurs de son jeu.

Par exemple :

| Type de jeu préparé | Nom affiché | Bouton |
|---|---|---|
| Quiz entre amis | partie | « Lancer une partie » |
| Évaluation | évaluation | « Lancer une évaluation » |
| Sondage | sondage | « Lancer un sondage » |
| Formulaire | collecte | « Lancer une collecte » |

Et si le créateur ne choisit rien, le site utilise **« partie » par défaut**.

Je formulerais le fonctionnement ainsi :

1. **Configuration du site** : l’administrateur définit le terme par défaut, par exemple « partie ».
2. **Préparation du jeu** : le créateur peut conserver ce terme ou choisir un autre libellé pour son jeu.
3. **Lancement** : la partie créée utilise le libellé associé au jeu.
4. **Après modification du jeu** : une session déjà lancée conserve son libellé initial, conformément à la règle de copie figée.

La seule difficulté est linguistique : un mot seul ne suffit pas toujours pour composer des phrases naturelles. Par exemple :

- « Rejoindre **une partie** »
- « Rejoindre **un sondage** »
- « **Partie terminée** »
- « **Sondage terminé** »

Pour une première version simple, je vois deux approches :

**Option A — Un libellé libre**, avec des messages formulés pour éviter les accords :

> « Rejoindre : sondage »  
> « Terminé : sondage »

C’est simple à configurer, mais parfois un peu mécanique.

**Option B — Une liste de termes prédéfinis**, chacun accompagné de ses formulations :

> Partie → « Rejoindre une partie » / « Partie terminée »  
> Sondage → « Rejoindre un sondage » / « Sondage terminé »

C’est plus naturel à l’écran et cela évite de demander au créateur de renseigner des détails de grammaire. On pourrait commencer avec **partie**, **évaluation**, **sondage**, **formulaire** et **session**, puis enrichir la liste plus tard.

Ma préférence va à **l’option B pour démarrer**, avec « partie » comme valeur par défaut configurable pour le site. Le choix reste propre à chaque jeu, sans rendre le paramétrage compliqué.

Il y a toutefois une petite nuance : si le créateur prépare déjà un *sondage*, appeler également son lancement « sondage » peut rendre les deux niveaux moins distincts. Ce n’est pas forcément gênant dans l’interface si les actions sont explicites : « Modifier le sondage » et « Lancer le sondage ». Dans la documentation technique, on garde bien la distinction entre **définition du jeu** et **session lancée**.

Est-ce que tu imaginais plutôt une **liste de mots proposés**, ou souhaites-tu que le créateur puisse saisir absolument n’importe quel nom ?




Une liste définie toujours dans le fichier avec en explicite le genre




Oui, cela me paraît être un bon compromis : **l’administrateur définit les termes disponibles et leur genre dans la configuration du site**, puis le créateur du jeu en choisit un dans une liste. Le terme par défaut serait « partie ».

À titre d’exemple, la configuration pourrait contenir :

| Identifiant | Libellé | Genre |
|---|---|---|
| `partie` | partie | féminin |
| `sondage` | sondage | masculin |
| `evaluation` | évaluation | féminin |
| `formulaire` | formulaire | masculin |
| `questionnaire` | questionnaire | masculin |

L’**identifiant** reste stable pour le moteur ; le **libellé** sert à l’affichage. Le créateur voit une liste simple : « partie », « sondage », « évaluation »… Il n’a pas à renseigner le genre lui-même.

Le site peut alors adapter les formulations :

| Terme choisi | Avant le lancement | Après la clôture |
|---|---|---|
| partie | « Rejoindre une partie » | « Partie terminée » |
| sondage | « Rejoindre un sondage » | « Sondage terminé » |
| évaluation | « Rejoindre une évaluation » | « Évaluation terminée » |

Pour rester simple, je proposerais de **limiter cette configuration à des noms singuliers** pour commencer. Le genre permet de gérer les exemples ci-dessus, mais il ne règle pas à lui seul tous les cas de français : par exemple, « l’évaluation » demande aussi de connaître l’élision. Pour la V1, on peut soit prévoir cette information dans la liste si elle est nécessaire aux phrases de l’interface, soit choisir des formulations qui évitent ce cas.

La règle de copie figée s’applique aussi ici : **une session conserve le libellé et les informations d’affichage utilisés à son lancement**, même si le jeu ou la configuration du site change ensuite.

Enfin, ce choix renomme la *session* dans l’interface. Il ne tranche pas encore le terme affiché pour ce que le créateur prépare : « jeu », « questionnaire », « activité » ou autre. On peut réfléchir à ce deuxième niveau séparément.




Refais moi tout ms les mots clé métiers pour aider à corriger la doc et éviter les ambiguïté




Voici une proposition de **vocabulaire métier de référence** pour harmoniser la documentation de quiz-engine. Je reprends nos décisions et je signale les termes qui restent à valider.

L’objectif est qu’un même mot désigne toujours la même chose dans les documents, même si les mots affichés aux utilisateurs peuvent varier.

> **Convention de lecture :** les termes techniques anglais ci-dessous sont des correspondances proposées ou déjà rencontrées dans la documentation. Ils ne constituent pas une demande de renommer immédiatement le code ou les contrats existants.

---

## 1. Vue d’ensemble

| Concept métier | Définition courte | Terme technique |
|---|---|---|
| **Moteur** | Socle commun qui orchestre le fonctionnement. | `Engine` |
| **Plugin** | Module qui définit un type d’activité et ses comportements. | `Plugin` |
| **Jeu** | Parcours préparé et enregistré par un utilisateur. | `Game` |
| **Étape de jeu** | Élément configuré dans un jeu à partir d’un plugin. | À préciser ; lié à `Stage` |
| **Session** | Exécution d’un jeu, fondée sur une copie figée de celui-ci. | `Session` |
| **Partie** | Nom affiché par défaut pour une session. | Libellé de `Session` |
| **Étape de session** | Étape du jeu telle qu’elle existe dans une session donnée. | À préciser ; lié à `Stage` |
| **Panneau** | Vue présentée à une personne pendant une étape. | `Panel` |
| **Utilisateur** | Personne disposant d’un compte connecté au site. | `User` |
| **Invité** | Personne utilisant le site sans compte connecté. | `Guest` |
| **Participant** | Personne qui participe à une session. | `Participant` |
| **Joueur** | Terme courant pour un participant à une partie. | `Player` |
| **Animateur** | Personne qui lance et pilote une session. | `Host` |

Les relations principales sont :

> **Plugin → étape de jeu → étape de session**  
> **Jeu → session → participations**

Une **question** est un type particulier d’étape. Toutes les étapes ne sont pas des questions : une slide ou un podium peuvent aussi être des étapes.

---

# 2. Le socle : moteur et plugins

## Moteur

Le **moteur** est le socle commun de quiz-engine. Il organise le déroulement des sessions et fournit les services communs aux plugins.

Il gère notamment :

- le cycle de vie des sessions ;
- l’accès et la reprise des participants ;
- les permissions ;
- l’avancement entre étapes et panneaux ;
- les chronomètres demandés ;
- l’acheminement et la conservation des données.

Le moteur peut porter des **données universelles** sans nécessairement interpréter le contenu propre à chaque activité.

> **À éviter :** employer « moteur » pour désigner l’application entière lorsqu’on parle précisément de ses responsabilités face aux plugins.

## Plugin

Un **plugin** est un module qui fournit un type d’activité et définit son comportement.

Il peut notamment :

- déclarer sa configuration ;
- interpréter les actions reçues ;
- définir les conditions normales d’avancement ;
- produire des résultats ;
- fournir des panneaux adaptés à l’activité.

**Exemples :** slide, question à choix multiples, sondage, graphique, classement.

Un plugin est réutilisable : le même plugin QCM peut servir à configurer plusieurs questions différentes dans un ou plusieurs jeux.

> **Distinction importante :** le plugin QCM n’est pas lui-même « la question sur les sacrements ». Il permet au créateur de configurer cette question et fournit son comportement lors de l’exécution.

## Famille de plugins

Une **famille de plugins** est une catégorie qui regroupe des plugins selon leurs capacités ou leurs usages.

Exemples présents dans la vision :

- lecture ;
- jeu ou évaluation ;
- collecte ;
- restitution.

La liste précise des familles et leurs contrats restent à définir.

> Une famille décrit une catégorie ; un plugin est le module concret utilisé.

## Contrat

Un **contrat** définit ce que deux parties du système peuvent échanger et les règles qu’elles doivent respecter.

Dans notre contexte, il peut préciser par exemple :

- ce que le moteur transmet à un plugin ;
- ce que le plugin lui renvoie ;
- les informations nécessaires aux permissions ;
- les événements et les données attendus.

Un contrat **n’est pas forcément un fichier JSON** : il peut décrire des objets, des interfaces et des comportements, ainsi que des formats de données.

---

# 3. La préparation : jeu et étapes

## Jeu

Un **jeu** est un parcours préparé et sauvegardé par un utilisateur. Il définit ce qui pourra être lancé ensuite dans une ou plusieurs sessions.

Il comprend notamment :

- des paramètres généraux ;
- un parcours composé d’étapes ordonnées ;
- la configuration de ces étapes ;
- les usages de données autorisés ;
- le terme choisi pour désigner une session dans l’interface.

**Exemple :** un jeu intitulé « Quiz sur les sacrements », contenant dix questions, une slide d’introduction et un podium.

Le mot **jeu** est notre terme métier actuel pour la préparation. Son éventuel remplacement dans certaines interfaces reste à discuter si les usages comme les formulaires deviennent plus visibles.

> **À ne pas confondre :** le jeu est ce que l’on prépare ; la session est une exécution concrète de ce jeu.

## Créateur

Le **créateur** est la personne qui crée un jeu.

Il peut être pertinent de le mentionner lorsque l’on parle de création, mais ce terme ne suffit pas à définir qui possède actuellement le jeu : la propriété peut être transférée.

## Propriétaire

Le **propriétaire** est l’utilisateur auquel appartient actuellement un jeu.

D’après la vision :

- un jeu possède exactement un propriétaire ;
- le propriétaire peut donner ou retirer des droits de modification ;
- la propriété peut être transférée à un autre utilisateur.

> **Créateur** décrit une action passée ; **propriétaire** décrit la relation actuelle avec le jeu.

## Collaborateur

Un **collaborateur** est une personne connectée autorisée à modifier un jeu appartenant à quelqu’un d’autre.

C’est un terme proposé pour simplifier la documentation. Il ne faut pas en déduire qu’il dispose de tous les droits du propriétaire ni d’un accès automatique aux résultats des sessions.

## Parcours

Le **parcours** est l’ensemble ordonné des étapes prévues dans un jeu.

**Exemple :**

1. slide d’accueil ;
2. première question ;
3. deuxième question ;
4. sondage ;
5. podium.

Le parcours est préparé dans le jeu, puis utilisé dans la session sous forme figée.

## Étape de jeu

**Terme proposé à valider.**

Une **étape de jeu** est un élément du parcours configuré dans le jeu à partir d’un plugin.

Elle comporte les informations nécessaires à cette activité selon le plugin choisi : contenu, options et paramètres.

**Exemples :**

- une question QCM avec son énoncé et ses réponses possibles ;
- une slide avec son texte ;
- un sondage avec ses propositions ;
- un podium avec ses réglages d’affichage.

Dans l’interface de préparation, le mot **« étape »** suffit généralement :

- « Ajouter une étape » ;
- « Modifier l’étape » ;
- « Déplacer l’étape ».

> Le qualificatif **« de jeu »** sert surtout dans les documents à distinguer la définition préparée de son utilisation dans une session.

## Question

Une **question** est une étape dont le but est de poser une question et de recevoir une ou plusieurs réponses.

Une question peut être :

- un QCM ;
- une question ouverte ;
- une question de sondage ;
- un autre type prévu par un plugin.

Selon l’activité, une question peut être notée ou non.

> **À éviter :** utiliser « question » comme terme générique pour toutes les étapes. Une slide et un podium ne sont pas des questions.

## Configuration du jeu

La **configuration du jeu** correspond aux paramètres enregistrés pour le jeu et ses étapes.

Elle peut comprendre :

- des paramètres généraux du jeu ;
- des paramètres propres à une étape ;
- des possibilités autorisées au moment du lancement.

Le créateur modifie cette configuration pendant la préparation. Ses modifications s’appliquent aux futures sessions après sauvegarde.

---

# 4. Le lancement : session et partie

## Session

La **session** est une exécution concrète d’un jeu.

Lors de son lancement, elle utilise :

- une copie figée du jeu sauvegardé ;
- les paramètres choisis pour ce lancement ;
- ses propres participants ;
- ses propres états et données de déroulement.

Un même jeu peut donner lieu à plusieurs sessions indépendantes.

**Exemple :**

- jeu : « Quiz sur les sacrements » ;
- session 1 : lancée lundi avec un premier groupe ;
- session 2 : lancée dimanche avec un second groupe.

La **session** est le terme générique de référence dans les documents et les contrats techniques. Dans l’interface utilisateur, son nom peut être adapté.

## Partie

Une **partie** est le **libellé utilisateur par défaut** pour désigner une session.

C’est le mot naturel pour l’usage ludique principal :

- « Lancer une partie » ;
- « Rejoindre la partie » ;
- « Partie terminée ».

Dans le modèle métier retenu ici, **partie et session ne désignent pas deux objets différents** : « partie » est un nom affiché pour une session.

Dans la documentation technique, je recommande donc d’employer prioritairement **session**, et de préciser « partie » lorsque l’on décrit les textes de l’interface.

## Libellé de session

Le **libellé de session** est le mot affiché aux utilisateurs pour désigner une session.

La liste des libellés autorisés est définie dans la configuration du site. Chaque entrée possède au minimum :

- un identifiant stable ;
- un libellé ;
- un genre grammatical.

**Exemples :** partie, sondage, évaluation, formulaire.

Le créateur choisit un libellé parmi ceux proposés lors de la préparation du jeu. S’il ne fait pas de choix, le site utilise le terme par défaut configuré, prévu comme étant **« partie »**.

> Le genre aide à construire certaines phrases, mais ne couvre pas tous les besoins grammaticaux, notamment l’élision dans « l’évaluation ». Les informations complémentaires ou les formulations exactes restent à définir lors du travail sur l’interface.

## Copie figée du jeu

La **copie figée du jeu** est la configuration du jeu utilisée par une session au lancement.

Elle comprend le parcours et sa configuration. Une modification ultérieure du jeu sauvegardé ne change pas les sessions en cours ou passées.

**Exemple :**

1. le jeu contient la question « Combien y a-t-il de sacrements ? » ;
2. une session est lancée ;
3. le créateur modifie ensuite cette question dans le jeu et sauvegarde ;
4. la session déjà lancée conserve l’ancienne question ;
5. les futures sessions utilisent la nouvelle.

La copie figée est une **règle métier**. Elle n’impose pas à elle seule une manière précise de stocker les données.

## Paramètres de session

Les **paramètres de session** sont les choix faits pour un lancement particulier, dans les limites autorisées par le jeu.

**Exemple :** activer ou non la sauvegarde lorsque le jeu autorise ce choix.

Ces paramètres sont figés pour la session selon les règles définies dans la documentation.

> **À distinguer :** le jeu peut autoriser un usage ; l’animateur peut ensuite choisir de l’activer ou non pour une session, lorsque les règles le permettent.

## Session de test

Une **session de test**, ou **lancement à blanc**, est une session utilisée pour vérifier le parcours sans produire les effets d’un lancement réel.

Par exemple, tester un formulaire d’inscription ne doit pas créer une véritable inscription.

Le terme affiché à l’utilisateur et les modalités exactes de ce mode restent à préciser.

---

# 5. Le déroulement d’une session

## Étape de session

**Terme proposé à valider.**

Une **étape de session** est une étape du jeu telle qu’elle existe dans une session donnée, à partir de la copie figée du jeu.

Elle possède un contexte propre à cette session : état d’avancement, actions reçues, résultats éventuels et autres données nécessaires.

**Exemple :** la question « Combien y a-t-il de sacrements ? » jouée pendant la session du dimanche.

Dans l’interface, on peut généralement dire simplement **« étape »** :

- « Passer à l’étape suivante » ;
- « Étape en cours ».

## Exécution d’une étape

L’**exécution d’une étape** désigne son déroulement effectif dans une session.

Elle comprend, selon le plugin :

- l’ouverture des panneaux ;
- les actions des participants ;
- les chronomètres ;
- les calculs ;
- les restitutions ;
- le passage à l’étape suivante.

Cela permet de distinguer :

- **l’étape de jeu** : ce qui a été préparé ;
- **l’étape de session** : l’étape dans le contexte d’une session ;
- **l’exécution de l’étape** : ce qui se produit pendant son déroulement.

Ces distinctions sont utiles dans les contrats ; elles n’ont pas besoin d’être visibles partout dans l’interface.

## Panneau

Un **panneau** est une vue utilisée pour lire, jouer, animer ou consulter une restitution.

Une étape peut présenter un ou plusieurs panneaux.

Pour une question, on peut par exemple avoir :

1. un panneau de présentation ;
2. un panneau de réponse ;
3. un panneau de correction ;
4. un panneau de score intermédiaire.

Les vues de l’animateur et du joueur peuvent être différentes pour un même moment du déroulement.

> Une **étape** est une unité du parcours ; un **panneau** est une vue utilisée pendant son déroulement.

## Transition

Une **transition** est le passage d’un état ou d’un panneau à un autre, ou le passage d’une étape à la suivante.

Pour éviter les ambiguïtés dans les contrats, il vaut mieux préciser :

- **transition de panneau** ;
- **transition d’étape**.

Un changement de panneau ne signifie pas nécessairement un changement d’étape.

## Chronomètre

Le **chronomètre** mesure la durée autorisée pour un panneau ou une activité selon les règles prévues.

Le plugin peut demander sa présence et sa durée ; le moteur assure son fonctionnement et signale son expiration.

Le mot **timer** peut apparaître dans les noms techniques existants, mais « chronomètre » est plus clair dans la documentation française.

## Sas

Le **sas** est un espace ou état d’attente fourni par le moteur.

Il peut notamment servir à accueillir une personne qui rejoint une session ou qui attend l’étape suivante.

## Clôture

La **clôture** est la fin officielle de la session.

Elle déclenche notamment les règles prévues pour :

- l’écran générique de fin ;
- la conservation ou l’effacement des données ;
- la disponibilité des résultats autorisés.

> La fin d’une question ou d’une étape n’est pas forcément la clôture de la session.

---

# 6. Les personnes, leurs statuts et leurs rôles

Une même personne peut avoir plusieurs rôles selon le contexte. Par exemple, un utilisateur peut créer un jeu, animer une session puis jouer dans une autre.

## Utilisateur

Un **utilisateur** est une personne disposant d’un compte connecté au site.

Selon ses droits, il peut notamment créer des jeux, participer à des sessions ou les animer.

## Invité

Un **invité** utilise le site sans compte connecté.

Selon les règles de la vision, il peut participer à une session ou en lancer une sans sauvegarde.

> **Utilisateur / invité** décrit le mode d’accès au site. Cela ne dit pas, à lui seul, si la personne joue ou anime.

## Participant

Un **participant** est une personne qui prend part à une session.

C’est le terme générique le plus souple pour couvrir un quiz, une évaluation, un sondage ou un formulaire.

Un participant peut être :

- un utilisateur connecté ;
- un invité.

Selon les besoins de l’interface, il peut être appelé « joueur », « élève » ou « répondant ». Cette adaptation du nom des personnes reste toutefois à définir : pour l’instant, nous avons discuté explicitement du changement de libellé de la **session**.

## Joueur

Un **joueur** est un participant qui prend part à une activité présentée comme un jeu.

C’est un terme adapté à l’interface d’un quiz ludique. Dans les documents qui décrivent tous les usages possibles, **participant** peut être préférable.

## Animateur

L’**animateur** est la personne qui lance et pilote une session selon les droits qui lui sont accordés.

Il peut notamment :

- lancer la session ;
- suivre son déroulement ;
- déclencher certains avancements ;
- gérer les participants selon les règles prévues.

La vision emploie parfois « hôte » ou « maître du jeu ». Pour harmoniser la documentation française, je recommande de retenir **animateur** comme terme principal.

> `Host` peut rester le terme technique correspondant, après vérification des contrats.

## Participation

**Terme proposé à valider.**

Une **participation** représente la place et les données d’un participant dans une session donnée.

Elle peut comprendre, selon les règles applicables :

- son pseudo dans cette session ;
- son état ;
- sa progression ;
- ses réponses ;
- ses résultats.

La même personne peut avoir des participations distinctes dans plusieurs sessions.

## Joueur attendu

Un **joueur attendu** est un joueur pris en compte pour une activité ou un panneau donné, conformément aux règles de participation de l’étape.

Le fait qu’il soit temporairement déconnecté ne signifie pas automatiquement qu’il cesse d’être attendu.

## Modérateur

Un **modérateur** est un utilisateur disposant de droits de gestion du site.

La vision précise que sa fonction de modération ne lui donne pas automatiquement accès aux réponses, scores ou résultats des participants.

## Administrateur

Un **administrateur** intervient sur la configuration et l’exploitation du site.

Il peut notamment configurer les paramètres généraux de l’installation.

> Pour la liste des libellés de session, nous avons parlé d’un fichier de configuration. Son nom exact — `config.ini` ou autre — reste à confirmer selon l’organisation réelle du projet.

---

# 7. Actions, réponses et résultats

## Action

Une **action** est une interaction effectuée par une personne pendant une session.

**Exemples :**

- cliquer sur une proposition ;
- modifier un choix ;
- valider une réponse ;
- demander le passage à la suite.

Le moteur achemine l’action ; le plugin concerné lui donne son sens dans le cadre de l’activité.

## Réponse

Une **réponse** est une donnée produite par un participant en réponse à une activité.

Selon le plugin, elle peut être :

- un choix unique ;
- plusieurs choix ;
- un texte ;
- une valeur ;
- une autre structure.

Une réponse n’est pas nécessairement « bonne » ou « mauvaise » : dans un sondage, elle peut simplement représenter un avis.

## Tentative

Une **tentative** est un envoi ou une modification de réponse reçue pendant une activité.

Selon le comportement du plugin :

- une seule tentative peut être autorisée ;
- plusieurs modifications peuvent être possibles ;
- les tentatives peuvent être conservées dans un historique selon les règles prévues.

## Historique des tentatives

L’**historique des tentatives** est la succession des actions de réponse enregistrées pour une activité donnée.

Il permet notamment de savoir ce qui a été envoyé et à quel moment, dans les limites des règles de conservation.

## Résultat

Un **résultat** est une information produite à partir d’une activité ou de plusieurs activités.

**Exemples :**

- bonne ou mauvaise réponse ;
- score ;
- note ;
- répartition des votes ;
- classement ;
- synthèse d’un formulaire.

Le résultat dépend du plugin et de l’usage. Toutes les activités ne produisent pas une note ou un score.

## Note et score

Les deux termes sont présents dans le projet, mais leurs **définitions exactes et leur relation restent à stabiliser** dans les contrats.

On peut provisoirement les distinguer ainsi :

- **note** : résultat d’une évaluation selon un barème ;
- **score** : valeur utilisée pour suivre une performance ou un classement.

Mais je ne figerais pas encore cette distinction sans vérifier comment tu souhaites réellement les utiliser dans les plugins, les totaux et les restitutions.

> Une même valeur ne doit pas être appelée tantôt « note », tantôt « score » sans expliquer pourquoi.

## Restitution

Une **restitution** est la présentation de résultats ou d’informations produits pendant une activité ou une session.

**Exemples :**

- correction d’une question ;
- graphique des votes ;
- score intermédiaire ;
- classement ;
- podium ;
- rapport individuel.

Une restitution peut être fournie par le plugin de l’activité elle-même ou par une étape de restitution dédiée, selon les règles du projet.

---

# 8. Données et conservation

## Donnée universelle

Une **donnée universelle** est une information dont le moteur connaît la structure et qu’il peut utiliser dans le cadre de ses responsabilités.

Selon les contrats retenus, cela peut concerner par exemple :

- un identifiant de session ;
- une identité de participation ;
- un état ;
- un score total ;
- des informations de routage ou de permission.

Le contenu exact des données universelles doit être défini dans les contrats : « universel » ne signifie pas que chaque activité utilise forcément toutes ces données.

## Donnée propre à un plugin

Une **donnée propre à un plugin** est une donnée dont la structure ou le sens dépend de ce plugin.

**Exemple :** la structure particulière d’une réponse à un type de question donné.

## Capsule opaque

Une **capsule opaque** contient des données dont le moteur transporte ou conserve le contenu sans nécessairement en interpréter le sens métier.

Cela ne dispense pas le moteur de connaître les informations nécessaires pour appliquer les permissions, la conservation et l’effacement.

> **Opaque** signifie que le moteur n’interprète pas nécessairement le contenu ; cela ne signifie pas que ce contenu est invisible pour la sécurité ou dispensé de règles de gestion.

## Sauvegarde

Le mot **sauvegarde** est ambigu dans le projet, car il peut désigner deux choses différentes.

Je recommande de toujours préciser :

| Expression | Signification |
|---|---|
| **Sauvegarde du jeu** | Enregistrer la définition ou les modifications du jeu pour de futures sessions. |
| **Conservation des résultats de session** | Conserver certaines données après la clôture, selon les choix autorisés et les règles applicables. |

On pourrait conserver « sauvegarder les résultats » dans l’interface si c’est plus naturel, mais la documentation devrait préciser de quelle sauvegarde elle parle.

## Consentement

Le **consentement** est le choix donné par une personne lorsque la base légale de l’usage concerné le nécessite.

Il ne faut pas confondre :

- le choix de l’animateur d’activer une fonctionnalité pour la session ;
- le consentement individuel d’un participant lorsque celui-ci est requis.

---

# 9. Mots à employer avec précaution

| Mot ambigu | Risque | Formulation conseillée |
|---|---|---|
| **Jeu** | Peut désigner la définition préparée ou l’activité en cours. | Réserver **jeu** à la définition ; employer **session** pour son exécution. |
| **Partie** | Peut être pris pour un objet technique différent de la session. | Préciser que c’est le **libellé par défaut d’une session**. |
| **Question** | Exclut les slides, podiums et autres activités. | Employer **étape** pour le concept générique. |
| **Plugin** | Peut désigner à tort une question configurée. | Distinguer **plugin** et **étape de jeu**. |
| **Utilisateur** | Peut désigner à tort toute personne qui joue. | Distinguer **utilisateur connecté**, **invité**, **participant** et **animateur**. |
| **Joueur** | Peut sembler inadapté à un formulaire ou à une évaluation. | Employer **participant** dans les règles génériques. |
| **Sauvegarde** | Peut concerner le jeu ou les résultats. | Préciser **sauvegarde du jeu** ou **conservation des résultats**. |
| **Fin** | Peut désigner celle d’un panneau, d’une étape ou d’une session. | Préciser **fin du panneau**, **fin de l’étape** ou **clôture de la session**. |
| **Résultat** | Peut désigner une réponse, une note, un score ou un agrégat. | Nommer le résultat précis lorsque c’est nécessaire. |
| **Hôte / maître du jeu / animateur** | Trois termes pour une fonction proche. | Retenir **animateur** dans la documentation française. |

---

# 10. Les décisions déjà prises et celles à valider

## Décisions exprimées dans notre échange

- Le **jeu** est préparé et sauvegardé avant les sessions.
- Une **session** utilise une copie figée du jeu sauvegardé.
- Les modifications du jeu s’appliquent aux **futures sessions après sauvegarde**.
- **Partie** est le terme affiché par défaut pour une session.
- Le créateur peut choisir un autre libellé dans une **liste définie par la configuration du site**.
- Les termes de cette liste ont notamment un **genre grammatical explicite**.
- Le vocabulaire technique peut rester stable même si le libellé affiché change.

## Propositions à valider avant de corriger toute la documentation

1. Retenir officiellement **« étape de jeu »** et **« étape de session »** pour distinguer préparation et exécution.
2. Retenir **« participant »** comme terme générique, et **« joueur »** pour les interfaces ludiques.
3. Retenir **« animateur »** comme terme français de référence, en harmonisant « hôte » et « maître du jeu ».
4. Adopter **« participation »** pour désigner la place d’une personne dans une session.
5. Définir précisément **note**, **score** et leurs éventuels totaux.
6. Déterminer si le mot **« jeu »** reste affiché pour tous les usages, ou si lui aussi pourra être adapté.
7. Vérifier les correspondances exactes avec les objets existants, notamment `Stage` et `StageRuntime`, avant de renommer les contrats ou le code.

Pour la correction documentaire, je commencerais par faire valider les **quatre premiers points** : ils constituent l’ossature du vocabulaire. Ensuite, les définitions de « note » et de « score » pourront être travaillées avec les règles des plugins.




