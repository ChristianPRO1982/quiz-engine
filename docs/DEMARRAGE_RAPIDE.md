# Démarrage rapide

Ce guide décrit le démarrage de l’application présente à la racine du dépôt et les migrations Alembic de la refonte. Le moteur de préparation et les comptes autonomes sont en cours de développement. Les migrations préparent leurs données, mais ne rendent pas encore tous les parcours disponibles.

PostgreSQL est administré séparément, y compris en mode autonome. Les commandes ci-dessous sont lancées depuis la racine du dépôt. Le schéma de préparation doit déjà exister. Aucune reprise des données historiques n’est prévue.

## Installation locale

### Prérequis

- Docker et Docker Compose, avec accès au démon Docker.
- Python 3.12 et [uv](https://docs.astral.sh/uv/) pour préparer les traductions.
- Un serveur PostgreSQL externe accessible par le conteneur applicatif, avec une base, un utilisateur et un schéma dédiés.
- Un réseau Docker externe permettant à l’application de joindre PostgreSQL. Relever son nom et celui de l’hôte PostgreSQL, puis renseigner `DB_NETWORK` et `DB_HOST` dans `.env`.

Un administrateur PostgreSQL crée le schéma indiqué dans `config.ini` et accorde à l’utilisateur applicatif les droits `USAGE` et `CREATE` sur ce schéma. Avec les valeurs retenues ici, ces opérations concernent le schéma `qe` de la base choisie. Le rôle doit aussi disposer du droit de connexion à cette base.

### Fichiers à préparer

1. Créer `.env` depuis [l’exemple](../.env.example), puis renseigner les valeurs adaptées :

   ```bash
   cp .env.example .env
   ```

   | Variable | Contenu |
   | --- | --- |
   | `DB_SCHEME` | `postgresql+psycopg` |
   | `DB_USER` | Utilisateur PostgreSQL autorisé sur le schéma |
   | `DB_NAME` | Nom de la base PostgreSQL |
   | `DB_HOST` | Nom de l’hôte PostgreSQL vu depuis le conteneur, par exemple `postgres` |
   | `DB_PORT` | Port PostgreSQL, généralement `5432` |
   | `DB_PASSWORD_FILE_HOST` | Chemin absolu du fichier secret sur l’hôte Docker |
   | `DB_PASSWORD_FILE` | Chemin du même secret pour les commandes exécutées directement sur l’hôte ; facultatif avec Compose |

   Le fichier secret contient le mot de passe PostgreSQL. Créer ce fichier sur l’hôte avec des droits de lecture limités à l’utilisateur approprié. Docker Compose le monte dans le conteneur sous `/run/secrets/qe_password.txt`. Ne pas placer le mot de passe dans `.env`.

2. Vérifier [config.ini](../config.ini). La section `[site]` permet de définir `name`, le nom affiché sur l’accueil. Sans ce paramètre, le nom est « Quiz Engine ». Pour l’installation autonome locale, `[preparation_database]` utilise `schema = qe`, `users = local` et `groups = local`. Adapter le nom du schéma s’il a été créé sous un autre nom.

   En installation autonome uniquement, `[accounts]` et `blocked_retention_days` fixent le délai de suppression automatique des comptes bloqués, en jours entiers de 1 à 36500 ; la valeur par défaut est 62. La suppression entraîne celle des jeux du compte et de leurs sessions. Le délai s’applique aussi aux comptes déjà bloqués et la maintenance est exécutée au démarrage puis périodiquement. Les comptes gérés par un système externe suivent les règles de ce système.

   Avant publication, renseigner dans `[privacy]` le nom du responsable de l’installation (`controller_name`) et son adresse de contact (`contact_email`). Vérifier et compléter la politique de confidentialité selon les traitements, durées et destinataires effectifs de cette installation.

### Compiler les traductions et construire l’image

La construction Docker compile les catalogues du moteur à partir des fichiers `.po`. Pour préparer aussi les traductions sur l’hôte :

```bash
uv sync --locked
uv run pybabel compile -d quiz_engine/i18n/locales -D messages
docker compose build
```

Les sources `.po` se trouvent dans `quiz_engine/i18n/locales/<langue>/LC_MESSAGES/`. Les fichiers `.mo` générés sont ignorés par Git. Reconstruire l’image après modification des traductions.

Pour activer les vérifications Ruff avant chaque commit et les exécuter sur tous les fichiers :

```bash
uv run pre-commit install
uv run pre-commit run --all-files
```

### Migrations et lancement

Lorsque PostgreSQL et le réseau externe sont disponibles, reconstruire l’image avant d’appliquer les migrations. Le Dockerfile copie les fichiers Alembic dans l’image lors de la construction.

```bash
docker compose build quiz-engine
docker compose run --rm quiz-engine alembic upgrade head
docker compose up -d quiz-engine
docker compose exec quiz-engine alembic current
```

`upgrade head` applique les migrations manquantes dans l’ordre. Démarrer le service une fois la migration réussie. La révision installée, affichée par `alembic current`, doit correspondre à la révision disponible dans l’image, affichée par `docker compose exec quiz-engine alembic heads`. L’historique Alembic se trouve dans le schéma configuré.

Le [contrat de mise en service des plugins](contracts/engine-plugin_identify.md#contrôles-au-démarrage) décrit le bilan attendu au démarrage et le refus de disponibilité si un contrôle obligatoire échoue. La feuille de route suit l’implémentation de la campagne complète et de la reconstruction du registre.

L’application locale répond sur [http://localhost:8000](http://localhost:8000). Pour consulter les journaux ou arrêter le conteneur :

```bash
docker compose logs -f quiz-engine
docker compose down
```

En cas d’erreur `permission denied for schema qe`, vérifier auprès de l’administrateur PostgreSQL les droits sur le schéma. Si une table de même nom existe déjà, examiner son origine et l’état de la base avant toute modification.

### Commandes sur l’hôte

Pour exécuter Alembic sans Docker, charger les variables de connexion et le chemin du secret dans l’environnement du shell. `DB_HOST` doit être accessible **depuis l’hôte**, par exemple `127.0.0.1` si PostgreSQL publie son port localement. Un nom de conteneur tel que `postgres` peut être résolu sur le réseau Docker, selon sa configuration.

```bash
uv run alembic upgrade head
uv run alembic current
```

`uv run alembic upgrade head --sql` permet d’examiner le SQL généré. Les tests PostgreSQL d’intégration nécessitent une base de test dédiée ; leur configuration est décrite dans le [modèle de données](MODELE_DONNEES.md#première-migration-de-préparation).

## Déploiement sur un VPS

Le Compose du dépôt sert au démarrage local. Le déploiement avec une image versionnée, Traefik et HTTPS reste à préparer selon la [stack technique](STACK_TECHNIQUE.md#docker-et-vps).

## Vérifier la préparation en mode autonome

Après les migrations, ouvrir `/preparation` pour créer un compte local puis un jeu. Pour attribuer le premier rôle de modérateur, suivre le [guide dédié](AJOUTER_MODERATEUR.md).

Pour exécuter les tests d’intégration, renseigner `QUIZ_PREPARATION_TEST_DATABASE_URL` avec une **base jetable dédiée** sur laquelle le rôle de test peut créer des schémas. Le test Chrome utilise la même base. Installer Playwright côté test et indiquer un exécutable Chrome ou Chromium :

```bash
uv run --with playwright pytest tests/test_preparation_http.py
```

La variable `QUIZ_PREPARATION_TEST_CHROME` doit contenir le chemin de l’exécutable. La doublure de plugin est chargée par le test. Le catalogue livré avec l’application est vide.

### Politique de confidentialité

La page `/privacy` lit à chaque affichage `docs/policy/policy.md` et `docs/policy/standalone.md` en français ; les versions anglaises portent le suffixe `.en.md`. Le complément autonome est inclus seulement si les utilisateurs et groupes sont locaux. Les administrateurs peuvent modifier ces textes et leurs repères sans modifier les templates HTML. Si la version anglaise manque, le site affiche la version française avec un avertissement.

Le répertoire est inclus dans l’image Docker. Pour modifier les textes sans reconstruire ni redémarrer le conteneur, monter un répertoire de politiques en lecture seule sur `/app/docs/policy`, par exemple `./docs/policy:/app/docs/policy:ro` dans les volumes du service Compose. `[privacy] policy_directory` permet d’indiquer un autre chemin visible depuis l’application. Les fichiers doivent rester fiables et éditables seulement par l’administrateur.

La configuration est chargée au démarrage : modifier `config.ini` nécessite un redémarrage. Les noms Jinja se correspondent ainsi : `site_name` provient de `[site] name`, `blocked_account_retention_days` de `[accounts] blocked_retention_days`, `standalone_mode` de `[preparation_database] users/groups`. Dans `[privacy]`, les clés `controller_name`, `contact_email`, `updated_at`, `hosting_provider`, `hosting_location`, `backup_provider`, `backup_location`, `backup_retention_duration`, `email_provider`, `supervisory_authority_name` et `supervisory_authority_url` correspondent aux variables de même nom, avec le préfixe `privacy_` pour le responsable, le contact, la date et l’autorité. Les booléens `backup_enabled` et `email_provider_enabled` valent `false` par défaut : ne les activer qu’après avoir vérifié que ces prestations sont réellement utilisées par l’installation. Ils ne mettent en place ni sauvegarde ni service d’e-mail dans Quiz Engine. La politique reste à valider avant publication ; les éléments ouverts sont recensés dans [questions.md](policy/questions.md).

Les clés `[privacy]` `legal_basis_account`, `legal_basis_security`, `legal_basis_rights`, `legal_basis_email`, `legal_basis_other` et `technical_logs_information` alimentent les variables Jinja de même nom. Elles restent vides tant que les décisions correspondantes ne sont pas prises. Les valeurs sont du texte de configuration ; les opérateurs doivent vérifier qu’elles conviennent aux deux langues affichées.
