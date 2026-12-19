# Feuille de route de la refonte

Cette feuille de route suit la [vision](VISION.md), le [vocabulaire](VOCABULAIRE.md), la [stack technique](STACK_TECHNIQUE.md) et le [cadrage des échanges moteur–plugin](contracts/CADRAGE_ECHANGES.md). Elle organise le développement du moteur et des plugins en étapes vérifiables.

Les phases de débogage de la préparation et des sessions constituent des étapes approfondies. Elles doivent éprouver la solidité du moteur et le respect des responsabilités de chaque composant.

## 1. Définir les premiers contrats

Décrire les contrats déjà identifiés dans le cadrage, en commençant par les besoins de préparation d’un jeu et les échanges nécessaires à une session. Définir notamment la découverte et la configuration des plugins, les données universelles et opaques, les panneaux et leurs vues, les actions, les transitions, les chronomètres et les résultats. Préciser les points encore ouverts au fur et à mesure, sans imposer au moteur les règles propres à un plugin. Les échanges ont lieu entre le moteur et un seul plugin à la fois. Au sein d’une même session, les échanges simultanés avec plusieurs plugins et les échanges directs entre plugins sont interdits. Les sessions sont indépendantes et peuvent chacune échanger avec leur plugin simultanément. Prévoir dans les contrats le transport éventuel de contenu opaque entre deux plugins par deux échanges successifs via le moteur.

**Validation** — Les responsabilités, les données échangées et les comportements attendus sont suffisamment précis pour construire le moteur de préparation et un premier plugin. Les échanges de session sont identifiés et pourront être affinés après les premiers retours d’intégration.

## 2. Développer le moteur de préparation

Construire le socle technique et la préparation d’un jeu. Le moteur permet de créer, configurer, organiser et sauvegarder des étapes de jeu à partir de plugins conformes aux contrats. Il gère les données et les droits nécessaires à cette préparation.

**Validation** — Un jeu et ses étapes configurées peuvent être enregistrés puis retrouvés. Le moteur utilise les capacités déclarées par les plugins sans intégrer de règles propres à une activité.

## 3. Développer le premier plugin

Développer une slide comme premier plugin autonome, conforme aux contrats et utilisable dans le moteur de préparation. Elle fournit sa configuration, ses règles et ses panneaux. Il peut être développé et vérifié avant que le lancement d’une session soit disponible.

**Validation** — Le moteur découvre le plugin et permet de configurer une étape de jeu. Les tests du plugin vérifient son comportement et ses échanges contractuels, indépendamment du lancement d’une session.

## 4. Déboguer la préparation et le plugin

Tester en profondeur l’intégration réelle du premier plugin dans le moteur, corriger les défauts et clarifier les contrats si nécessaire. Vérifier notamment la sauvegarde, la reprise de la configuration et les erreurs de configuration ou de chargement.

**Validation** — Le jeu préparé reste cohérent après sauvegarde et rechargement. Les défauts constatés dans le moteur, le plugin et leurs contrats sont corrigés avant la phase suivante.

## 5. Développer le moteur de session

Construire le lancement d’une session à partir d’une copie figée du jeu sauvegardé, la gestion des participations, le sas, les panneaux, les transitions, les chronomètres, les échanges temps réel et la clôture. Le moteur applique les contrats et confie la logique de l’activité au plugin.

**Validation** — Une session utilisant le premier plugin peut être animée avec des participants. Les actions et mises à jour traversent les contrats, les vues reçoivent les données autorisées et la session atteint sa clôture.

## 6. Déboguer le moteur de session

Tester et corriger en profondeur le déroulement complet, notamment les arrivées en cours de session, les déconnexions, la reprise, les tentatives de réponse, les chronomètres et l’avancement par l’animateur. Vérifier les règles de données, les erreurs et les recalculs à mesure que ces capacités sont développées.

**Validation** — Le moteur et le premier plugin fonctionnent ensemble sur un parcours complet. Les tests des contrats, du moteur et du plugin passent, ainsi qu’un essai avec plusieurs connexions simultanées.

La base obtenue permet ensuite de développer d’autres plugins et d’éprouver leur autonomie. Les tests et corrections accompagnent chaque étape et les phases 4 et 6 consacrent un temps d’intégration et de débogage.

## Après la base du moteur

Développer un plugin Oui/Non après la slide afin d’éprouver les interactions et les réponses en direct. Prévoir ensuite des bots pour tester le moteur en conditions live, avec plusieurs sessions simultanées et des réponses en rafale. Les scénarios et les seuils de performance restent à définir.
