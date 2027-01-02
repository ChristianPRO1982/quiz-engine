# Feuille de route de la refonte

Cette feuille de route suit la [charte architecturale](CHARTE_ARCHITECTURALE.md), la [vision](VISION.md), le [vocabulaire](VOCABULAIRE.md), la [stack technique](STACK_TECHNIQUE.md) et le [cadrage des échanges moteur–plugin](contracts/CADRAGE_ECHANGES.md). Elle organise le développement du moteur et des plugins en étapes vérifiables.

Pour Codex : chaque étape porte 🚧 tant que ses validations ne sont pas toutes cochées ; remplacer 🚧 par ✅ lorsque toutes ses validations sont satisfaites et cochées. Si une validation cesse d’être satisfaite, la décocher et remettre 🚧. Ne cocher une validation qu’après vérification. Pour « Après la base du moteur », appliquer la même règle aux cases de cette section.

Les phases de débogage de la préparation et des sessions constituent des étapes approfondies. Elles doivent éprouver la solidité du moteur et le respect des responsabilités de chaque composant.

## ✅ 1. Définir les premiers contrats

Décrire les contrats déjà identifiés dans le cadrage, en commençant par les besoins de préparation d’un jeu et les échanges nécessaires à une session. Définir notamment la découverte et la configuration des plugins, les données universelles et opaques, les panneaux et leurs vues, les actions, les transitions, les chronomètres et les résultats. Préciser les points encore ouverts au fur et à mesure, sans imposer au moteur les règles propres à un plugin. Les échanges ont lieu entre le moteur et un seul plugin à la fois. Au sein d’une même session, les échanges simultanés avec plusieurs plugins et les échanges directs entre plugins sont interdits. Les sessions sont indépendantes et peuvent chacune échanger avec leur plugin simultanément. Prévoir dans les contrats le transport éventuel de contenu opaque entre deux plugins par deux échanges successifs via le moteur.

Formaliser les premiers contrats sous forme d’interfaces et d’objets Python, accompagnés de tests contractuels, avant le développement du moteur. Commencer par les besoins de préparation ; les échanges de session pourront être affinés après les premiers retours d’intégration.

**Travail à réaliser**

- [x] Formaliser la charte architecturale, les exigences de mise en service et les règles de compatibilité des versions dans leurs documents de référence.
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

Définir, avant le développement du moteur de préparation, la charte graphique, les composants réutilisables et les templates génériques nécessaires aux interfaces. Prévoir les besoins des vues principale, de contrôle et joueur. Les plugins restent responsables de leurs panneaux de jeu et des vues associées.

**Validation**

- [x] La charte et les templates nécessaires pour commencer les interfaces de préparation sont définis ; les besoins des vues de session sont identifiés et pourront être affinés lors de leur développement.

## 🚧 2. Développer le moteur de préparation

Construire le socle technique et la préparation d’un jeu. Le moteur permet de créer, configurer, organiser et sauvegarder des étapes de jeu à partir de plugins conformes aux contrats. Il gère les données et les droits nécessaires à cette préparation. Les évolutions de la base sont livrées par migrations Alembic. Les textes d’interface du moteur et des plugins sont traduisibles au moyen de catalogues `.po` compilés.

**Travail à réaliser**

Cette étape construit un moteur sans plugin livré et valide le mode autonome, avec comptes et groupes locaux. L’intégration des identités externes et des groupes partagés de cARThographie sera traitée ultérieurement. Des doublures permettent de tester le moteur avant la slide. Les cases de réalisation et les validations distinguent les capacités disponibles et les scénarios vérifiés.

Le prochain parcours de référence va de la configuration de la slide à la clôture d’une session aux étapes 3 à 6. Avant de livrer la slide, vérifier le démarrage et la compatibilité des plugins selon les contrats en vigueur. Les évolutions des comptes, des groupes et de la présentation suivent les besoins du mode autonome et de ce parcours.

- [x] Retirer l’application historique et le prototype. Créer un point d’entrée FastAPI et un accueil Jinja2 propres à la refonte.
- [x] Raccorder les services de préparation et de comptes à une nouvelle API et mettre en place les premiers écrans du parcours autonome.

**Persistance et données**

- [x] Mettre en place les modèles et les migrations Alembic du socle de préparation, avec un schéma PostgreSQL configurable pour le mode autonome.
- [x] Rejouer les tests des migrations Alembic du nouveau socle sur PostgreSQL, avec un schéma personnalisé et une base contenant un autre schéma.
- [x] Préparer le stockage des comptes autonomes, des délais de récupération et des traces de modération.
- [x] Ajouter la migration du catalogue pour la propriété par un membre ou un groupe, la visibilité, les favoris et le compteur de likes.
- [x] Ajouter les migrations de [validation éditoriale et des transferts](MODELE_DONNEES.md#migration-de-la-validation-éditoriale-et-des-partages), avec conservation des partages existants à la mise à niveau.

**Comptes et accès**

- [x] Créer un compte autonome et vérifier ses identifiants avec Argon2 au niveau du service ; conserver les compteurs d’erreurs et les pauses.
- [x] Prévoir la récupération par question secrète, la demande d’aide, le déblocage par un modérateur et le mot de passe provisoire au niveau du service.
- [x] Traiter en mode autonome l’expiration des mots de passe provisoires, la suppression des comptes restés bloqués et l’expiration des traces de modération, au démarrage puis périodiquement.
- [x] Conserver en installation autonome la suppression automatique des comptes bloqués après un délai configurable dans `config.ini` (62 jours par défaut). Exclure les comptes liés à une identité ou un utilisateur externe. Utiliser ce même délai pour la maintenance et l’échéance affichée aux modérateurs ; signaler le risque de blocage provoqué par un tiers.
- [x] Relier les points d’accès de préparation à l’identité authentifiée et refuser les comptes locaux désactivés, bloqués ou dont la session a été invalidée.
- [x] Raccorder le profil, la question secrète et la suppression du compte à l’API et aux formulaires.
- [x] Terminer les parcours de profil, de modification des informations et de la question secrète, et de suppression volontaire du compte avec confirmation.
- [x] Mettre en place la connexion en plusieurs temps et la [commande d’attribution du premier rôle de modérateur](AJOUTER_MODERATEUR.md).
- [x] Vérifier dans le navigateur l’inscription, la connexion, la déconnexion et la validation d’un plugin par un modérateur.
- [x] Vérifier les cas d’erreur, la récupération, le mot de passe provisoire, la modification et la suppression du profil ainsi que l’attribution du rôle par un modérateur dans le navigateur. Corriger les écarts constatés.

**Jeux, droits et étapes**

- [x] Créer un jeu et lister ceux accessibles à un compte dans le service, selon la propriété et les droits individuels ou de groupe.
- [x] Vérifier les partages individuels et collectifs en lecture seule et en modification, les restrictions de chaque type de propriétaire et les prérogatives des modérateurs conformément à la [matrice des droits](VISION.md#propriété-et-modification-des-jeux).
- [x] Enregistrer, recharger, réordonner et supprimer des étapes dans le service, avec contrôle des droits et du verrou.
- [x] Calculer dans le service un état de jeu à partir de la disponibilité des plugins et de la vérification des étapes.
- [x] Construire les réglages du jeu, dont la visibilité du score, le mode de note, le libellé de session et les permissions de conservation et d’envoi. Signaler une restitution finale placée avant une autre étape.
- [x] Finaliser la vue d’ensemble du jeu selon la charte.
- [x] Mettre en place le catalogue paginé avec recherche, tri mémorisé et filtres Tous, Favoris et groupes.
- [x] Vérifier dans le navigateur la lecture seule par un invité, le passage en jeu privé, la validation éditoriale, la modification des partages et la suppression du jeu.
- [x] Vérifier la demande de transfert sans échéance, l’avertissement sur les droits supprimés définitivement et leur suppression uniquement à l’acceptation. Vérifier la conservation des droits en attente et après annulation.
- [x] Finaliser l’éditeur selon la charte : navigation, affichage des états et erreurs, champs canoniques et conditionnels, verrou configurable et indication de son expiration.
- [x] Ajouter le choix entre sauvegarde automatique et explicite, conserver cette préférence dans le navigateur et protéger les modifications non sauvegardées.
- [x] Vérifier dans le navigateur le parcours en mode autonome : se connecter avec un compte local, créer un jeu, configurer une étape avec une doublure de plugin réservée aux tests, sauvegarder le jeu puis le rouvrir et retrouver la configuration enregistrée.

**Plugins et contrats**

- [x] Découvrir les plugins de préparation au démarrage, contrôler leurs déclarations avec le modèle Python actuel et synchroniser le catalogue dans PostgreSQL.
- [x] Vérifier sur PostgreSQL le fonctionnement de la synchronisation actuelle et du marquage des étapes à revérifier après un changement de version.
- [x] Appliquer le délai configurable à l’identification d’un plugin et refuser le démarrage lorsqu’elle expire.
- [x] Poursuivre les contrôles d’identification après une erreur de chargement ou de déclaration, vérifier les méthodes obligatoires de préparation et journaliser un bilan avant de refuser le démarrage.
- [x] Borner le chargement de chaque point d’entrée pour qu’un chargement bloqué ne retarde pas indéfiniment le contrôle des autres plugins.
- [x] Signaler les contrôles empêchés par un échec et vérifier les méthodes de préparation même si l’identification échoue.
- [x] Préparer et tester la transmission des déclarations validées à un worker, sans relancer l’identification.
- [x] Associer les déclarations validées aux points d’entrée de l’installation et tester leur chargement dans un worker sans nouvel appel d’identification.
- [x] Préparer un démarrage de conteneur qui exécute la campagne et la transaction avant Uvicorn, puis transmet les déclarations validées aux workers. Tester le refus en cas d’échec et la restauration sans identification.
- [x] Vérifier le chargement concurrent des déclarations par deux instances de worker sans réidentifier le plugin.
- [x] Vérifier avec deux processus Uvicorn que les workers restaurent les déclarations sans réidentifier le plugin et que le serveur répond.
- [x] Vérifier dans des conteneurs jetables avec PostgreSQL et deux workers qu’une campagne réussie n’identifie le plugin qu’une fois et qu’un plugin invalide empêche les workers de démarrer.
- [x] Automatiser l’essai d’une erreur PostgreSQL pendant la reconstruction au démarrage et vérifier le retour arrière ainsi que l’absence de lancement des workers.
- [x] Automatiser le démarrage réussi avec PostgreSQL et deux workers, puis vérifier une identification unique et le contenu du registre reconstruit.
- [x] Identifier dans les journaux les points d’entrée contrôlés, les succès, les erreurs et les contrôles empêchés.
- [x] Tester le bilan lorsque plusieurs plugins présentent des anomalies indépendantes, vérifier les plugins restants et refuser les identifiants en double.
- [x] Vérifier la représentation JSON de la déclaration et ses paramètres au démarrage. Aucun fichier JSON séparé n’est imposé par les contrats de préparation actuels.
- [x] Implémenter et vérifier la [campagne unique par démarrage de conteneur](contracts/engine-plugin_identify.md#contrôles-au-démarrage), avec bilan des anomalies et refus de mise en service en cas d’échec obligatoire.
- [x] Ajouter une table technique distincte, initialisée à partir des plugins disponibles, en conservant les références et décisions de modération. Vérifier la migration et son retour arrière sur PostgreSQL.
- [x] Reconstruire les entrées techniques dans la transaction de synchronisation et vérifier sur PostgreSQL le retrait d’un plugin et le retour arrière après une erreur, sans perdre sa décision de modération.
- [x] Faire évoluer le schéma PostgreSQL, puis vérifier la [reconstruction intégrale du registre](MODELE_DONNEES.md#reconstruction-du-registre-au-démarrage) et l’application atomique de la compatibilité des jeux, y compris le retour arrière et la préservation des références et de la modération.
- [x] Formaliser et tester la comparaison numérique des versions et le classement des versions libres historiques comme non comparables.
- [x] Tester les conséquences d’un changement de version sur une vérification en attente, y compris le maintien d’un blocage antérieur.
- [x] Conserver la trace de vérification et le caractère bloquant pendant les changements de version, et vérifier les transitions mineure et majeure sur PostgreSQL.
- [x] Refuser les déclarations de plugin dont la version ne respecte pas le format numérique `MAJEURE.MINEURE.CORRECTIF`. Les versions libres déjà enregistrées restent traitées comme non comparables.
- [x] Distinguer et tester l’avertissement de compatibilité non bloquant des états qui interdisent le lancement pour une étape.
- [x] Aligner les déclarations, les états des jeux et l’autorisation de lancement sur le [contrat de compatibilité](contracts/engine-plugin_configure.md#compatibilité-après-un-changement-de-version). Vérifier les versions inchangées, les hausses compatibles, les changements majeurs, les retours à une version antérieure et la reprise des versions libres.
- [x] Préserver la configuration enregistrée si une correction proposée échoue.
- [x] Exposer à l’éditeur les déclarations, les descriptions de configuration et les erreurs de vérification des plugins.
- [x] Permettre à un modérateur de valider ou dévalider un plugin et de consulter ou relancer les vérifications des jeux concernés.
- [x] Appliquer les délais de réponse configurables lors de la vérification et de la correction et gérer les plugins indisponibles ou dévalidés, tout en permettant la sauvegarde prévue.
- [x] Tester le calcul initial du délai tampon selon les capacités de modification et d’avancement transmises au moteur, ainsi que la conservation d’une valeur enregistrée.
- [x] Vérifier les options canoniques, les valeurs par défaut et les sources de choix avec les familles et modes de jeu prévus. Aligner la préparation sur les 5 secondes par défaut du délai tampon lorsque le plugin autorise des réponses modifiables et demande l’arrêt anticipé, en conservant les valeurs déjà enregistrées.
- [x] Aligner la préparation sur les [champs canoniques de chronomètre](contracts/engine-plugin_configure.md#champs-canoniques-du-moteur), y compris plusieurs réglages par étape et le recours à la durée par défaut du moteur.
- [x] Remplacer les anciens réglages de score par les cinq modes de jeu et migrer les jeux existants. Vérifier les défauts de chronomètre selon le mode, dont le mode examen.

**Interfaces et traductions**

- [x] Créer la page d’accueil avec les accès Jeux et Sessions, le menu hamburger et la confirmation de déconnexion.
- [x] Partager la navigation et les dialogues de l’accueil avec Jeux et Sessions, et proposer les trois maquettes de session. Les écrans d’animation et de joueur utilisent un cadre allégé.
- [x] Aligner la navigation commune sur LSS avec les préférences de thème et de langue, les liens de confidentialité, le pied du menu et les actions flottantes.
- [x] Dédier des pages au compte et aux groupes, et regrouper les commandes et les indicateurs de modération sur l’accueil des modérateurs.
- [x] Afficher la politique de confidentialité depuis des fichiers Markdown en français et en anglais, avec un complément autonome, les paramètres de l’installation et un rendu protégé.
- [ ] Valider le contenu de la page de confidentialité avant publication : renseigner le responsable et son contact, puis préciser les bases légales, les durées et les destinataires propres à l’installation.
- [x] Appliquer les variables des thèmes à la présentation de la préparation et ajouter la recherche dans la liste des jeux.
- [x] Compiler les catalogues `.po` du moteur lors de la construction de l’image Docker.
- [x] Rendre traduisibles les textes des interfaces de préparation, y compris les messages, erreurs et textes fournis par les plugins, et compiler leurs catalogues pour l’exécution.
- [x] Finaliser les composants et templates selon la [charte graphique](CHARTE_GRAPHIQUE.md), puis vérifier les parcours, les libellés accessibles, le clavier et la reprise de l’édition dans le navigateur.

**Vérifications et maintenance**

- [x] Configurer les vérifications GitHub Actions sur `dev` avec Ruff, pytest et PostgreSQL, sans publication ni déploiement ; conserver la CI/CD de `main` pour la production.
- [x] Rejouer localement les tests des contrats, des migrations, du démarrage multi-workers et des parcours avec PostgreSQL et Chrome.
- [ ] Vérifier leur réussite sur GitHub lors d’un prochain push sur `dev` ou d’une pull request ciblant `dev`. Un ancien lancement sur `rebuild/quiz-engine` a échoué faute de catalogues compilés ; les déclencheurs et la compilation ont été corrigés localement et restent à vérifier sur GitHub.

Au fil des modifications de l’API et de l’éditeur, séparer les responsabilités par domaine lorsque la croissance de `quiz_engine/preparation/api.py` ou de `quiz_engine/static/js/preparation.js` gêne leur maintenance.

**Validation**

- [x] Un jeu et ses étapes configurées peuvent être enregistrés puis retrouvés.
- [x] Le moteur utilise les capacités déclarées par les plugins sans intégrer de règles propres à une activité.
- [x] Les migrations de la préparation fonctionnent sur PostgreSQL avec le schéma configuré et permettent de faire évoluer une base existante.
- [x] Les textes d’interface de la préparation sont traduisibles et les catalogues `.po` sont compilés pour l’exécution.
- [x] Les [contrôles au démarrage](contracts/engine-plugin_identify.md#contrôles-au-démarrage) s’exécutent une fois par conteneur et produisent un bilan. Une identification hors délai ou tout autre échec obligatoire empêche la mise en service. Vérifier ces cas avec des doublures.
- [x] Le registre est reconstruit en une transaction qui applique les [règles de compatibilité](contracts/engine-plugin_configure.md#compatibilité-après-un-changement-de-version). Un échec laisse les données précédentes intactes et empêche la mise en service.
- [ ] La CI corrigée réussit sur GitHub.
- [ ] Le contenu de la politique de confidentialité est validé avant publication.

## 🚧 3. Développer le premier plugin

Développer une slide comme premier plugin autonome, conforme aux contrats et utilisable dans le moteur de préparation. Elle fournit sa déclaration, ses champs de configuration, ses règles et les vues de ses panneaux de jeu. Sa préparation peut être vérifiée avant que le lancement d’une session soit disponible.

**Validation**

- [ ] Le moteur découvre et identifie la slide, affiche ses champs déclarés dans l’éditeur et permet de configurer une étape de jeu.
- [ ] Les tests du plugin vérifient son comportement et ses échanges contractuels, indépendamment du lancement d’une session.

## 🚧 4. Déboguer la préparation et le plugin

Tester en profondeur l’intégration réelle du premier plugin dans le moteur, corriger les défauts et clarifier les contrats si nécessaire. Vérifier notamment la sauvegarde, la reprise de la configuration et les erreurs de configuration ou de chargement.

**Validation**

- [ ] Un jeu contenant une slide est sauvegardé puis rouvert avec la même configuration. Une configuration invalide, un plugin indisponible ou un changement de version est signalé selon les contrats de préparation.
- [ ] Les défauts constatés dans le moteur, le plugin et leurs contrats sont corrigés avant la phase suivante.

### 🚧 Concevoir la coordination et la reprise des sessions

Avant de développer le moteur de session, définir les mécanismes de coordination, d’acheminement des événements et de reprise décrits dans la [stack technique](STACK_TECHNIQUE.md#indépendance-des-sessions-et-évolution-des-workers). Prévoir le premier déploiement avec un worker et la validation avec plusieurs workers.

- [ ] Définir comment le moteur désigne le worker responsable d’une session, transmet les actions et les mises à jour quand les connexions sont réparties et empêche un ancien responsable d’appliquer un événement après une reprise.
- [ ] Définir les données à persister pour restaurer le contexte de la session et du plugin actif, les participations, le panneau, les actions et les résultats provisoires. Préciser comment retrouver le temps restant du chronomètre et rétablir les vues lors de la reconnexion.
- [ ] Formaliser en premier les objets et interfaces Python nécessaires à la slide en session. Couvrir l’initialisation, les vues, le panneau suivant et la fin d’étape. Préciser l’identification des échanges pour rejeter les réponses devenues obsolètes après une transition ou une relance.
- [x] Cadrer la séparation entre collecte en direct et résolution, l’enveloppe des événements et les permissions des trois écrans dans les [contrats de session](contracts/README.md#session).
- [ ] Formaliser le protocole WebSocket et le rejeu ordonné avec reprise du flux, la déclaration des besoins de diffusion et la frontière de résolution. Aligner les réglages de préparation et de lancement sur les cinq modes. Préciser la reprise de l’affichage d’une étape non validée selon les [points ouverts](contracts/README.md#arbitrages-et-formats-ouverts).

**Validation**

- [ ] Les mécanismes nécessaires à l’exécution et à la reprise des sessions sont suffisamment définis pour développer le moteur de session et préparer leurs tests.

## 🚧 5. Développer le moteur de session

Construire le lancement d’une session à partir d’une copie figée du jeu sauvegardé, la gestion des participations, le sas, les panneaux, les transitions, les chronomètres, les échanges temps réel et la clôture. Le moteur applique les contrats et confie la logique de l’activité au plugin.

**Validation**

- [ ] Une session peut être lancée avec des participants à partir d’un jeu sauvegardé contenant une slide. Les vues apparaissent sur les écrans prévus et l’animateur peut avancer jusqu’à l’écran générique de fin de session.
- [ ] Une personne peut rejoindre une session autorisée d’un jeu privé sans obtenir le droit de consulter le contenu de préparation.
- [ ] Chaque panneau applique ses réglages de chronomètre, y compris la durée par défaut demandée au moteur. Fournir et vérifier les [éléments Jinja du moteur](contracts/plugin-engine_request_timer.md#affichage-du-chronomètre-officiel) et proposer un exemple d’intégration facultatif pour les plugins.
- [ ] Les actions et mises à jour traversent les contrats. Le moteur remet l’historique à la résolution à chaque fermeture de panneau de réponse, sans appel au backend par tentative. Les trois écrans reçoivent les seules données autorisées.
- [ ] Vérifier la navigation entre étapes et la validation de la dernière liste à l’entrée dans le panneau de fin atteint, y compris dans un parcours à branches et quand aucune vue ne présente les résultats. Vérifier qu’une relance explicite d’une étape validée archive ses anciens résultats, recalcule les totaux sans eux et intègre les nouveaux à leur validation.
- [ ] Lors d’un arrêt anticipé demandé par l’animateur, le bilan comprend les seuls résultats validés encore applicables. Le moteur ne lance aucune résolution de l’étape non validée en cours.
- [ ] Vérifier que les scores validés et applicables s’additionnent tels quels, y compris lorsque deux étapes utilisent des barèmes différents.
- [ ] Vérifier la validation, l’affichage et la distribution des notes et scores dans les cinq modes de jeu.
- [ ] Le moteur recueille les likes à la fin d’une session et applique la limite d’un like par joueur pour cette session.
- [ ] Vérifier en exécution un parcours comportant plusieurs collectes distinctes dans une étape, des restitutions ignorées et un avancement automatique.

## 🚧 6. Déboguer le moteur de session

Tester et corriger en profondeur le déroulement complet, notamment les arrivées en cours de session, les déconnexions, la reprise, les tentatives de réponse, les chronomètres et l’avancement par l’animateur. Vérifier les règles de données, les erreurs et les recalculs à mesure que ces capacités sont développées.

**Validation**

- [ ] Le moteur et le premier plugin fonctionnent ensemble sur un parcours complet. Vérifier les [scénarios de référence](contracts/README.md#scénarios-de-référence) qui exigent des réponses à l’aide de doublures tant qu’aucun plugin interactif n’est livré.
- [ ] Deux sessions qui utilisent le même plugin avancent indépendamment lorsqu’une session rencontre une erreur, dépasse un délai ou saute une étape. Les réponses obsolètes sont ignorées et les résultats provisoires d’une étape sautée sont écartés.
- [ ] Des connexions réparties entre plusieurs workers reçoivent des vues cohérentes. Après l’arrêt du worker responsable, la session reprend avec son panneau, ses données et le temps restant du chronomètre. Vérifier aussi la reprise après redémarrage avec un seul worker.
- [ ] Les tests des contrats, du moteur et du plugin vérifient la déduplication et les confirmations après reconnexion, ainsi que l’arrêt anticipé, la marge de réception et la transition de secours du chronomètre. Utiliser des doublures pour les comportements absents de la slide.

La base obtenue permet ensuite de développer d’autres plugins et d’éprouver leur autonomie. Les tests et corrections accompagnent chaque étape et les phases 4 et 6 consacrent un temps d’intégration et de débogage.

## 🚧 Portabilité des jeux et assistance à la préparation

Définir et implémenter le format JSON versionné, l’export et l’import de jeux, ainsi que la génération d’un prompt pour un LLM externe selon le [contrat de portabilité](contracts/engine-plugin_configure.md#portabilité-des-jeux-et-assistance-à-la-préparation). Ce chantier pourra s’appuyer sur le moteur de préparation et les contrats des plugins disponibles. Son placement précis reste à déterminer selon les retours d’intégration.

**Validation**

- [ ] Un jeu compatible peut être exporté puis importé sur une autre instance pour créer ou mettre à jour un jeu.
- [ ] Une erreur d’import est signalée sans modification partielle du jeu existant.
- [ ] Le prompt reflète le format et les plugins disponibles, sans intégration directe à un fournisseur de LLM.

## 🚧 Après la base du moteur

- [ ] Développer un plugin Oui/Non après la slide afin d’éprouver les interactions et les réponses en direct.
- [ ] Tester avec des bots et des réponses en rafale. Commencer par 1 session de 20 joueurs, puis 5 sessions de 20 et enfin 10 sessions de 20, soit la cible haute. Mesurer les délais de confirmation, les actions perdues ou comptées plusieurs fois, la synchronisation des vues, les ressources et l’impact d’un plugin en erreur. Fixer les seuils d’acceptation avant la campagne. Un essai à 20 sessions de 20 joueurs pourra mesurer la marge disponible.
- [ ] Avant de livrer l’intégration cARThographie, vérifier les modes de stockage partagés, les droits et cascades de suppression, ainsi que le parcours d’identité externe.
- [ ] Avant d’activer le transport de contenu opaque entre plugins, préciser le recalcul des étapes dépendantes et le traitement des contenus agrégés pendant un recalcul après bannissement.
