# Audit de Quiz Engine — Refonte du 23 décembre 2026

J'ai vérifié la bonne branche : [`rebuild/quiz-engine`](https://github.com/ChristianPRO1982/quiz-engine/tree/rebuild/quiz-engine)\.

Le dernier commit disponible est [`c989cda`](https://github.com/ChristianPRO1982/quiz-engine/commit/c989cda3369aa298e1d4c00cfdb62ec850fadd74), concernant la modération et la gestion des comptes.

**Je suis nettement plus confiant dans cette refonte que dans le premier développement.** Tu as bien fait d'interrompre Codex lorsqu'il a commencé à faire coexister les deux architectures.

## 1\. Évaluation générale

| Domaine | Appréciation |
|--------|--------|
| Vision du produit | (Très solide) |
| Architecture technique | (Cohérente) |
| Organisation documentaire | (Bonne) |
| Contrats de préparation | (Bien avancés) |
| Contrats de session | (À consolider) |
| Modèle de données | (Bonne base) |
| Charte graphique | (Structurée) |
| Dette technique apparente | (Faible) |
| Moteur de préparation | (En développement) |
| Moteur de session | (À construire) |
| Qualité des tests | (Encourageante) |

## 2\. Le from scratch est-il respecté ?

Oui, à en juger par l'arborescence actuelle. Je ne retrouve pas deux moteurs coexistant dans le dépôt.

La nouvelle organisation est claire \:

**quiz-engine**

`docs/` — Documentation et maquettes

`alembic/` — Migrations de la BDD

**quiz\_engine/**

`app.py` — Point d'entrée FastAPI

`contracts/` — Interfaces techniques

`preparation/` — Logique métier

`templates/` — Interfaces génériques

`static/` — Ressources graphiques et JS

`i18n/` — Internationalisation

`tests/` — Tests automatisés

`scripts/` — Outillage

Tu n'as pas perdu une demi-journée : tu as probablement économisé plusieurs jours de maintenance future.

Je recommande néanmoins d'inscrire définitivement l'interdiction de réintroduire l'ancienne application dans `AGENTS.md`, plutôt que de la laisser uniquement dans `prompt.md`\.

L'ancien développement doit rester accessible par Git, et non devenir une dépendance du nouveau.

## 3\. État d'avancement

Voici la progression selon la [feuille de route actuelle](https://github.com/ChristianPRO1982/quiz-engine/blob/rebuild/quiz-engine/docs/ROADMAP.md)\.

La préparation compte 35 tâches cochées sur 47. Il ne s'agit pas d'une estimation du temps de développement restant.

Le moteur de préparation comporte déjà une véritable logique métier \:

- Comptes et authentification.
- Groupes et appartenances.
- Modération.
- Catalogue de jeux et favoris.
- Propriété et contribution.
- Gestion des droits.
- Verrouillage des modifications simultanées.
- Sauvegarde des jeux et de leurs étapes.
- Identification et validation des plugins.
- Gestion des changements de version des plugins.

En revanche, le moteur permettant de jouer en direct reste à construire. C'est normal et conforme à notre stratégie initiale.

## 4\. La documentation

La documentation a acquis une véritable maturité par rapport au début du projet.

Ce que j'apprécie particulièrement est la distinction entre \:

| Document | Responsabilité |
|--------|--------|
| `VISION.md` | Les règles métier et la philosophie du produit |
| `VOCABULAIRE.md` | La terminologie commune |
| `STACK_TECHNIQUE.md` | Les orientations techniques |
| `MODELE_DONNEES.md` | La persistance des données |
| `CHARTE_GRAPHIQUE.md` | Les règles d'interface |
| `ROADMAP.md` | L'ordre de développement |
| `contracts/` | Les échanges entre moteur et plugins |

Les contrats de préparation commencent même à être matérialisés par des interfaces Python et des tests.

**Je ne préconise plus de grande phase de réécriture documentaire.** Les documents doivent désormais évoluer avec le développement et les retours des tests.

Il reste toutefois quelques contradictions à corriger.

### Propriété des jeux par les groupes

La vision indique désormais qu'un jeu peut appartenir à un utilisateur **ou à un groupe**\.

Le code et la dernière migration PostgreSQL suivent cette règle, mais certaines sections de `STACK_TECHNIQUE.md` et `MODELE_DONNEES.md` indiquent encore le contraire.

Il faut notamment harmoniser les conséquences de la suppression d'un groupe propriétaire.

### Intégration avec cARThographie

Les documents décrivent à la fois des représentations locales synchronisées par des routines externes et l'utilisation directe des tables partagées.

Ces deux possibilités méritent d'être mieux distinguées pour éviter que Codex ne développe deux mécanismes concurrents.

### Documentation historique

Je sortirais `docs/audit.md` de la documentation normative. Il contient d'anciennes discussions qui pourraient induire Codex en erreur.

## 5\. Le frontend

Le changement de méthode est particulièrement visible dans cette partie.

Tu disposes maintenant d'une architecture graphique réutilisable avec \:

- Une navigation commune.
- Des templates génériques.
- Des dialogues mutualisés.
- Une identité du site paramétrable.
- Une gestion des langues.
- Des thèmes indépendants.
- Des déclinaisons claires et sombres.

Cela matérialise bien la distinction entre **Quiz Engine**, le logiciel générique, et **Scouizzz**, une instance personnalisée.

Je surveillerais néanmoins la croissance des fichiers `preparation/api.py` et `preparation.js`, qui atteignent déjà respectivement environ 940 et 800 lignes.

Il ne faut pas découper artificiellement tous les fichiers, mais une séparation progressive par domaine métier serait pertinente.

## 6\. Le socle PostgreSQL

# 18

Modèles SQLAlchemy

# 6

Migrations Alembic

# 3

Modes de stockage prévus

Tes contraintes ont été correctement prises en compte \:

- PostgreSQL obligatoire.
- Schéma configurable dans `config.ini`\.
- Séparation des données métier et des identités.
- Possibilité d'intégration dans ton écosystème VPS.
- Fonctionnement autonome prévu.

| Utilisateurs | Groupes |
|--------|--------|
| Locaux | Locaux |
| Partagés | Locaux |
| Partagés | Partagés |

Pour le moment, seul le premier mode est réellement exploitable par l'application. Les autres sont anticipés dans l'architecture.

C'est une bonne manière de préparer une évolution sans avoir à tout implémenter immédiatement.

## 7\. Mes points de vigilance

### 🔴 Suppression automatique des comptes bloqués

J'ai identifié un risque dans la logique actuelle : un compte bloqué pendant 62 jours est automatiquement supprimé, ainsi que ses jeux par cascade.

Or, un blocage peut résulter de tentatives de connexion ou de récupération effectuées par un tiers, et non nécessairement par le propriétaire du compte.

Je dissocierais donc le blocage de sécurité de la suppression définitive des données. Cette dernière devrait relever d'une décision distincte.

### 🟠 Indépendance des sessions

C'est probablement le plus gros chantier technique restant.

Le futur moteur devra notamment garantir \:

- L'indépendance des sessions.
- L'isolation des états d'un même plugin utilisé simultanément.
- La responsabilité d'un worker par session.
- La persistance des informations nécessaires à la reprise.
- La reconnexion des joueurs.
- La reprise des chronomètres.

La documentation prévoit ces principes, mais leur mise en œuvre reste ouverte.

### 🟠 Identification des plugins

Les contrats prévoient un délai de réponse maximal. Pourtant, l'identification initiale des plugins ne bénéficie pas encore du mécanisme de temporisation appliqué aux autres échanges.

Ce serait à corriger avant le développement du premier plugin.

### 🟠 Risque de développement périphérique

C'est peut-être mon principal conseil de gestion de projet : ne pas passer trop de temps sur les fonctionnalités annexes avant d'avoir fait fonctionner une première session.

La gestion des comptes, la modération, les groupes et les thèmes sont nécessaires, mais la valeur fondamentale du projet reste son moteur de jeu générique.

## 8\. Les tests

La [dernière exécution réussie de GitHub Actions sur la branche de refonte](https://github.com/ChristianPRO1982/quiz-engine/actions/runs/51326047019) donne les résultats suivants \:

# 40

Tests réussis

# 1

Test ignoré

# 86 %

Couverture

Vérifications Ruff réussies

Tests avec PostgreSQL 16

Résultats du commit `dc0f408`, antérieur au dernier commit examiné.

Attention : le workflow de vérification automatique cible désormais uniquement `dev`\. Je réactiverais les tests sur la branche de refonte, sans pour autant déclencher de déploiement.

## 9\. La suite que je préconise

- [x] Définir la vision.
- [x] Définir les contrats.
- [x] Définir la charte graphique.
- [x] Concevoir le modèle de données.
- [ ] Finaliser le moteur de préparation.
- [ ] Développer le plugin Slide.
- [ ] Éprouver les contrats de préparation.
- [ ] Concevoir la coordination des workers.
- [ ] Développer le moteur de session.
- [ ] Développer le plugin Oui/Non.
- [ ] Tester avec une vingtaine de bots.
- [ ] Tester plusieurs sessions simultanées.

Je ne modifierais pas fondamentalement la roadmap actuelle.

---

## Mon verdict

La grande différence avec ton premier développement réside dans le fait que tu disposes désormais d'une **architecture pensée avant d'être codée**\.

Les deux principes fondamentaux restent bien au cœur du projet \:

- **Show must go on.**
- **Dumb engine, smart plugins.**

Il reste à démontrer leur efficacité en conditions réelles.

Pour reprendre ta métaphore du Solex et du car, je pense que tu construis actuellement un bon châssis de car, correctement dimensionné, sans chercher à construire un paquebot.

Le véritable moteur reste à installer.

**Je ne vois actuellement aucune raison de recommencer, ni de remettre en cause les grandes orientations techniques.**

Mon évaluation repose toutefois sur une revue statique du dépôt et des résultats de CI disponibles : je n'ai ni exécuté le dernier commit ni testé visuellement ton instance déployée sur le VPS.