# Feuille de route de la refonte

Cette feuille de route suit la [vision](VISION.md), le [vocabulaire](VOCABULAIRE.md), la [stack technique](STACK_TECHNIQUE.md) et le [cadrage des échanges moteur–plugin](contracts/CADRAGE_ECHANGES.md). Elle organise le développement du moteur et des plugins en étapes vérifiables.

Pour Codex : chaque étape porte 🚧 tant que ses validations ne sont pas toutes cochées ; remplacer 🚧 par ✅ lorsque toutes ses validations sont satisfaites et cochées. Si une validation cesse d’être satisfaite, la décocher et remettre 🚧. Ne cocher une validation qu’après vérification. Pour « Après la base du moteur », appliquer la même règle aux cases de cette section.

Les phases de débogage de la préparation et des sessions constituent des étapes approfondies. Elles doivent éprouver la solidité du moteur et le respect des responsabilités de chaque composant.

## ✅ 1. Définir les premiers contrats

Décrire les contrats déjà identifiés dans le cadrage, en commençant par les besoins de préparation d’un jeu et les échanges nécessaires à une session. Définir notamment la découverte et la configuration des plugins, les données universelles et opaques, les panneaux et leurs vues, les actions, les transitions, les chronomètres et les résultats. Préciser les points encore ouverts au fur et à mesure, sans imposer au moteur les règles propres à un plugin. Les échanges ont lieu entre le moteur et un seul plugin à la fois. Au sein d’une même session, les échanges simultanés avec plusieurs plugins et les échanges directs entre plugins sont interdits. Les sessions sont indépendantes et peuvent chacune échanger avec leur plugin simultanément. Prévoir dans les contrats le transport éventuel de contenu opaque entre deux plugins par deux échanges successifs via le moteur.

Formaliser les premiers contrats sous forme d’interfaces et d’objets Python, accompagnés de tests contractuels, avant le développement du moteur. Commencer par les besoins de préparation ; les échanges de session pourront être affinés après les premiers retours d’intégration.

**Travail à réaliser**

- [x] Vérifier la cohérence du cadrage et des contrats existants, notamment les familles, les panneaux, les contestations, les résultats et la reprise ; harmoniser le vocabulaire.
- [x] Corriger les contradictions et placer chaque règle dans le contrat approprié, sans multiplier les copies ni remettre en cause les décisions déjà prises. Distinguer les points nécessitant un arbitrage des choix techniques qui peuvent être proposés directement.
- [x] Formaliser en priorité l’identification et la configuration des plugins : déclaration, catalogue des familles, paramètres, vérification et erreurs.
- [x] Examiner les interfaces et objets Python existants, puis formaliser les contrats de préparation en interfaces et objets Python accompagnés de tests contractuels, en conservant les éléments autonomes qui satisfont les contrats de la refonte.
- [x] Identifier et harmoniser les échanges de session ; les affiner après les premiers retours d’intégration sans attendre qu’ils soient tous définitifs pour commencer la préparation.

**Validation**

- [x] Les responsabilités, les données échangées et les comportements attendus sont suffisamment précis pour construire le moteur de préparation et un premier plugin.
- [x] Les échanges de session sont identifiés et pourront être affinés après les premiers retours d’intégration.

### ✅ Concevoir le modèle de données avant le développement

Le [modèle de données](MODELE_DONNEES.md) documente la conception et les arbitrages ouverts.

Concevoir la plus grande partie du modèle conceptuel et relationnel avant de développer le moteur, en tenant compte des contrats et des règles métier déjà documentés. Examiner l’existant de cARThographie pour les utilisateurs, les groupes et leurs appartenances, ainsi que les modes de données locales ou partagées prévus dans la stack technique. Identifier les points encore ouverts sans figer prématurément leurs règles. Les modèles SQLAlchemy et les migrations Alembic pourront ensuite être réalisés et affinés progressivement selon les besoins des phases de développement.

**Validation**

- [x] Le modèle couvre les principaux domaines identifiés et distingue les décisions prises des points restant à préciser ; sa cohérence avec les contrats et les modes d’intégration est vérifiée avant le développement du moteur.

### ✅ Définir la charte graphique et les templates génériques

La [charte graphique](CHARTE_GRAPHIQUE.md) rassemble les choix de l’interview.

Définir, avant le développement du moteur de préparation, la charte graphique, les composants réutilisables et les templates génériques nécessaires aux interfaces. Leurs choix seront traités dans d’autres interviews. Prévoir les besoins des panneaux principal, de contrôle et joueur, tout en laissant aux plugins la responsabilité de leurs panneaux et de leurs vues.

**Validation**

- [x] La charte et les templates nécessaires pour commencer les interfaces de préparation sont définis ; les besoins des vues de session sont identifiés et pourront être affinés lors de leur développement.

## 🚧 2. Développer le moteur de préparation

Construire le socle technique et la préparation d’un jeu. Le moteur permet de créer, configurer, organiser et sauvegarder des étapes de jeu à partir de plugins conformes aux contrats. Il gère les données et les droits nécessaires à cette préparation. Les évolutions de la base sont livrées par migrations Alembic. Les textes d’interface du moteur et des plugins sont traduisibles au moyen de catalogues `.po` compilés.

**Travail à réaliser**

Cette étape construit un moteur sans plugin livré et valide uniquement le mode autonome, avec comptes et groupes locaux. L’intégration des identités externes et des groupes partagés de cARThographie sera traitée ultérieurement. Les tests peuvent utiliser des doublures pour vérifier les contrats. Le premier plugin slide reste prévu à l’étape 3. Les cases cochées au niveau du service signalent le code présent dans le nouveau socle. Les vérifications PostgreSQL et les parcours via la nouvelle interface sont suivis séparément.

- [x] Retirer l’application historique et le prototype. Créer un point d’entrée FastAPI et un accueil Jinja2 propres à la refonte.
- [x] Raccorder les services de préparation et de comptes à une nouvelle API et mettre en place les premiers écrans du parcours autonome.

**Persistance et données**

- [x] Mettre en place les modèles et les migrations Alembic du socle de préparation, avec un schéma PostgreSQL configurable pour le mode autonome.
- [x] Rejouer les tests des migrations Alembic du nouveau socle sur PostgreSQL, avec un schéma personnalisé et une base contenant un autre schéma.
- [x] Préparer le stockage des comptes autonomes, des délais de récupération et des traces de modération.
- [ ] Compléter et vérifier les migrations supplémentaires nécessaires aux fonctionnalités restantes, y compris l’évolution d’une base existante.
- [x] Ajouter la migration du catalogue pour la propriété par un membre ou un groupe, la visibilité, les favoris et le compteur de likes.

**Comptes et accès**

- [x] Créer un compte autonome et vérifier ses identifiants avec Argon2 au niveau du service ; conserver les compteurs d’erreurs et les pauses.
- [x] Prévoir la récupération par question secrète, la demande d’aide, le déblocage par un modérateur et le mot de passe provisoire au niveau du service.
- [x] Traiter en mode autonome l’expiration des mots de passe provisoires, la suppression des comptes restés bloqués et l’expiration des traces de modération, au démarrage puis périodiquement.
- [x] Relier les points d’accès de préparation à l’identité authentifiée et refuser les comptes locaux désactivés, bloqués ou dont la session a été invalidée.
- [x] Raccorder le profil, la question secrète et la suppression du compte à l’API et aux formulaires.
- [ ] Terminer les parcours de profil, de modification des informations et de la question secrète, et de suppression volontaire du compte avec confirmation.
- [ ] Finaliser le parcours de connexion en plusieurs temps, les cas d’erreur et de récupération, ainsi que l’attribution du rôle de modérateur.
- [ ] Vérifier de bout en bout les parcours de comptes, de récupération, de modération et leurs droits dans le navigateur.

**Jeux, droits et étapes**

- [x] Créer un jeu et lister ceux accessibles à un compte dans le service, selon la propriété et les droits individuels ou de groupe.
- [x] Attribuer et révoquer un droit individuel de contribution au niveau du service pour le propriétaire ou un modérateur.
- [x] Enregistrer, recharger, réordonner et supprimer des étapes dans le service, avec contrôle des droits et du verrou.
- [x] Calculer dans le service un état de jeu à partir de la disponibilité des plugins et de la vérification des étapes.
- [x] Construire les réglages du jeu, dont la visibilité du score, le mode de note, le libellé de session et les permissions de conservation et d’envoi. Signaler une restitution finale placée avant une autre étape.
- [ ] Finaliser la vue d’ensemble du jeu selon la charte.
- [x] Mettre en place le catalogue paginé avec recherche, tri mémorisé et filtres Tous, Favoris et groupes.
- [ ] Raccorder le recueil des likes à la fin des sessions.
- [x] Raccorder la gestion des contributeurs et des droits de groupe aux interfaces, ainsi que les parcours de propriété et de transfert prévus.
- [ ] Finaliser l’éditeur selon la charte : navigation, affichage des états et erreurs, champs canoniques et conditionnels, verrou configurable et indication de son expiration.
- [x] Ajouter le choix entre sauvegarde automatique et explicite, conserver cette préférence dans le navigateur et protéger les modifications non sauvegardées.
- [x] Vérifier dans le navigateur le parcours en mode autonome : se connecter avec un compte local, créer un jeu, configurer une étape avec une doublure de plugin réservée aux tests, sauvegarder le jeu puis le rouvrir et retrouver la configuration enregistrée.

**Plugins et contrats**

- [x] Découvrir les plugins de préparation au démarrage, valider leurs déclarations et raccorder la synchronisation du catalogue au démarrage avec PostgreSQL.
- [x] Vérifier sur PostgreSQL la synchronisation du catalogue au démarrage et le marquage des étapes après un changement de version.
- [x] Marquer les étapes pour vérification lorsqu’une version de plugin change et préserver la configuration enregistrée si une correction proposée échoue.
- [x] Exposer à l’éditeur les déclarations, les descriptions de configuration et les erreurs de vérification des plugins.
- [x] Permettre à un modérateur de valider ou dévalider un plugin et de consulter ou relancer les vérifications des jeux concernés.
- [x] Appliquer les délais de réponse configurables et gérer les plugins indisponibles ou dévalidés conformément aux contrats, tout en permettant la sauvegarde prévue.
- [ ] Vérifier les options canoniques, les valeurs par défaut et les sources de choix avec les familles et modes de jeu prévus.

**Interfaces et traductions**

- [x] Créer la page d’accueil avec les accès Jeux et Sessions, le menu hamburger et la confirmation de déconnexion.
- [x] Partager la navigation et les dialogues de l’accueil avec Jeux et Sessions, et proposer les trois maquettes de session. Les écrans d’animation et de joueur utilisent un cadre allégé.
- [x] Aligner la navigation commune sur LSS avec les préférences de thème et de langue, les liens de confidentialité, le pied du menu et les actions flottantes.
- [ ] Valider le contenu de la page de confidentialité avant publication.

- [x] Appliquer les variables des thèmes à la présentation de la préparation et ajouter la recherche dans la liste des jeux.

- [x] Prévoir la compilation des catalogues .po dans le Dockerfile et vérifier la commande de compilation.
- [x] Vérifier la compilation des catalogues lors de la construction de l’image Docker du nouveau socle.
- [ ] Rendre traduisibles tous les textes des interfaces de préparation, y compris les messages, erreurs et textes fournis par les plugins, et compiler leurs catalogues pour l’exécution.
- [ ] Finaliser les composants et templates selon la [charte graphique](CHARTE_GRAPHIQUE.md), puis vérifier les parcours, l’accessibilité et la reconnexion dans le navigateur.

**Validation**

- [x] Un jeu et ses étapes configurées peuvent être enregistrés puis retrouvés.
- [x] Le moteur utilise les capacités déclarées par les plugins sans intégrer de règles propres à une activité.
- [x] Les migrations de la préparation fonctionnent sur PostgreSQL avec le schéma configuré et permettent de faire évoluer une base existante.
- [ ] Les textes d’interface de la préparation sont traduisibles et les catalogues `.po` sont compilés pour l’exécution.

## 🚧 3. Développer le premier plugin

Développer une slide comme premier plugin autonome, conforme aux contrats et utilisable dans le moteur de préparation. Elle fournit sa configuration, ses règles et ses panneaux. Il peut être développé et vérifié avant que le lancement d’une session soit disponible.

**Validation**

- [ ] Le moteur découvre le plugin et permet de configurer une étape de jeu.
- [ ] Les tests du plugin vérifient son comportement et ses échanges contractuels, indépendamment du lancement d’une session.

## 🚧 4. Déboguer la préparation et le plugin

Tester en profondeur l’intégration réelle du premier plugin dans le moteur, corriger les défauts et clarifier les contrats si nécessaire. Vérifier notamment la sauvegarde, la reprise de la configuration et les erreurs de configuration ou de chargement.

**Validation**

- [ ] Le jeu préparé reste cohérent après sauvegarde et rechargement.
- [ ] Les défauts constatés dans le moteur, le plugin et leurs contrats sont corrigés avant la phase suivante.

### 🚧 Concevoir la coordination et la reprise des sessions

Avant de développer le moteur de session, définir les mécanismes de coordination entre workers, de partage des données, d’acheminement des événements et de reprise après interruption, conformément à la stack technique. Préciser notamment la responsabilité d’un worker par session, l’indépendance des sessions et la pause puis la reprise du chronomètre. Prévoir leur vérification avec plusieurs sessions et workers.

**Validation**

- [ ] Les mécanismes nécessaires à l’exécution et à la reprise des sessions sont suffisamment définis pour développer le moteur de session et préparer leurs tests.

## 🚧 5. Développer le moteur de session

Construire le lancement d’une session à partir d’une copie figée du jeu sauvegardé, la gestion des participations, le sas, les panneaux, les transitions, les chronomètres, les échanges temps réel et la clôture. Le moteur applique les contrats et confie la logique de l’activité au plugin.

**Validation**

- [ ] Une session utilisant le premier plugin peut être animée avec des participants.
- [ ] Les actions et mises à jour traversent les contrats, les vues reçoivent les données autorisées et la session atteint sa clôture.
- [ ] Le [parcours de référence](contracts/CADRAGE_ECHANGES.md#parcours-de-référence) et ses variantes sont vérifiés en exécution, notamment les collectes distinctes, les restitutions ignorées et l’avancement automatique.

## 🚧 6. Déboguer le moteur de session

Tester et corriger en profondeur le déroulement complet, notamment les arrivées en cours de session, les déconnexions, la reprise, les tentatives de réponse, les chronomètres et l’avancement par l’animateur. Vérifier les règles de données, les erreurs et les recalculs à mesure que ces capacités sont développées.

**Validation**

- [ ] Le moteur et le premier plugin fonctionnent ensemble sur un parcours complet.
- [ ] Les tests des contrats, du moteur et du plugin passent, ainsi qu’un essai avec plusieurs connexions simultanées.

La base obtenue permet ensuite de développer d’autres plugins et d’éprouver leur autonomie. Les tests et corrections accompagnent chaque étape et les phases 4 et 6 consacrent un temps d’intégration et de débogage.

## 🚧 Portabilité des jeux et assistance à la préparation

Définir et implémenter le format JSON versionné, l’export et l’import de jeux, ainsi que la génération d’un prompt pour un LLM externe selon le [contrat de portabilité](contracts/engine-plugin_configure.md#portabilité-des-jeux-et-assistance-à-la-préparation). Ce chantier pourra s’appuyer sur le moteur de préparation et les contrats des plugins disponibles. Son placement précis reste à déterminer selon les retours d’intégration.

**Validation**

- [ ] Un jeu compatible peut être exporté puis importé sur une autre instance pour créer ou mettre à jour un jeu.
- [ ] Une erreur d’import est signalée sans modification partielle du jeu existant.
- [ ] Le prompt reflète le format et les plugins disponibles, sans intégration directe à un fournisseur de LLM.

## 🚧 Après la base du moteur

- [ ] Développer un plugin Oui/Non après la slide afin d’éprouver les interactions et les réponses en direct.
- [ ] Prévoir ensuite des bots pour tester le moteur en conditions live, avec plusieurs sessions simultanées et des réponses en rafale. Les scénarios et les seuils de performance restent à définir.
