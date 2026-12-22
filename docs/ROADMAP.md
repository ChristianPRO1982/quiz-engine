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
- [x] Examiner les interfaces et objets Python existants, puis formaliser les contrats de préparation en interfaces et objets Python accompagnés de tests contractuels, en réutilisant l’existant lorsqu’il convient à la refonte.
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

Le socle de persistance et la première migration sont en place. Les tests PostgreSQL couvrent les trois modes de stockage, la coexistence avec un autre schéma et l’enregistrement puis le rechargement d’un jeu avec ses étapes au niveau de la base. La validation du parcours de préparation reste à faire avec les services du moteur. Voir le [modèle de données](MODELE_DONNEES.md#première-migration-de-préparation).

Un premier service de préparation et une migration du statut de validation des plugins sont en cours de construction. Leur raccordement à l’application, les parcours d’identité et d’interface, la gestion complète des plugins et les traductions restent à réaliser avant de valider l’étape.

Le service prépare aussi la suppression et le réordonnancement des étapes, sérialise l’acquisition des verrous et permet de réessayer la vérification après une erreur de plugin. Ces opérations doivent encore être raccordées aux parcours de l’application et éprouvées en intégration.

Une migration prépare le stockage des comptes autonomes, des délais et des demandes de récupération. Les parcours d’authentification, de modération et de suppression restent à développer avant leur utilisation.

La construction de l’image compile les catalogues `.po` du moteur ; la couverture des interfaces de préparation et des catalogues de plugins reste à vérifier.

**Validation**

- [ ] Un jeu et ses étapes configurées peuvent être enregistrés puis retrouvés.
- [ ] Le moteur utilise les capacités déclarées par les plugins sans intégrer de règles propres à une activité.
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
