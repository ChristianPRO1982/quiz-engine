# Démarrage rapide

Ce guide décrit le démarrage de l’application présente à la racine du dépôt et les migrations Alembic de la refonte. Le moteur de préparation et les comptes autonomes sont en cours de développement. Les migrations préparent leurs données, mais ne rendent pas encore tous les parcours disponibles. Le prototype QCM dans `rebuild/` dispose de ses [propres instructions](../rebuild/README.md).

PostgreSQL est administré séparément, y compris en mode autonome. Les commandes ci-dessous sont lancées depuis la racine du dépôt. Le schéma de préparation doit déjà exister. Aucune reprise des données historiques n’est prévue.

## Installation locale

### Prérequis

- Docker et Docker Compose, avec accès au démon Docker.
- Python 3.12 et [uv](https://docs.astral.sh/uv/) pour préparer les traductions.
- Un serveur PostgreSQL externe accessible par le conteneur applicatif, avec une base, un utilisateur et un schéma dédiés.
- Le réseau Docker externe permettant à l’application de joindre PostgreSQL. La configuration locale fournie utilise `pg-carthographie_backend` et le nom de conteneur `pg-carthographie`. Les adapter si l’installation PostgreSQL utilise d’autres noms.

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
   | `DB_HOST` | Nom de l’hôte PostgreSQL vu depuis le conteneur, par exemple `pg-carthographie` |
   | `DB_PORT` | Port PostgreSQL, généralement `5432` |
   | `DB_PASSWORD_FILE_HOST` | Chemin absolu du fichier secret sur l’hôte Docker |
   | `DB_PASSWORD_FILE` | Chemin du même secret pour les commandes exécutées directement sur l’hôte ; facultatif avec Compose |

   Le fichier secret contient le mot de passe PostgreSQL. Créer ce fichier sur l’hôte avec des droits de lecture limités à l’utilisateur approprié. Docker Compose le monte dans le conteneur sous `/run/secrets/qe_password.txt`. Ne pas placer le mot de passe dans `.env`.

2. Vérifier [config.ini](../config.ini). Pour l’installation autonome locale, `[preparation_database]` utilise `schema = qe`, `users = local` et `groups = local`. Adapter le nom du schéma s’il a été créé sous un autre nom.

3. Copier la configuration locale vers le fichier utilisé par les commandes Compose :

   ```bash
   cp docker-compose.dev.yml docker-compose.yml
   ```

   Cette commande remplace le contenu courant de `docker-compose.yml`. Le réseau externe et les éventuels paramètres locaux sont à adapter dans le fichier de développement avant la copie.

L’application historique présente dans le dépôt choisit le mode d’authentification `dev` lorsque `local.conf` existe et que `AUTH_MODE` n’est pas défini. Dans ce mode, une clé de session de développement est utilisée par défaut. Les comptes autonomes prévus pour la refonte sont encore en développement.

### Compiler les traductions et construire l’image

Babel appartient aux dépendances de développement. Compiler les catalogues avant la construction pour inclure les fichiers `.mo` dans le contexte Docker :

```bash
uv sync --locked
uv run pybabel compile -d quiz_engine/i18n/locales -D messages
docker compose build
```

Les sources `.po` se trouvent dans `quiz_engine/i18n/locales/<langue>/LC_MESSAGES/`. Les fichiers `.mo` générés sont ignorés par Git. Répéter la compilation et la construction après modification des traductions. Le code historique peut aussi lire les `.po`, mais la compilation reste une exigence de la refonte. Elle n’est pas encore automatisée dans le Dockerfile, et les catalogues des futurs plugins restent à préciser.

### Migrations et lancement

Avec PostgreSQL et le réseau externe disponibles :

```bash
docker compose up -d
docker compose exec quiz-engine alembic upgrade head
docker compose exec quiz-engine alembic current
```

`upgrade head` applique les migrations manquantes dans l’ordre. `current` indique la révision installée ; `docker compose exec quiz-engine alembic heads` affiche la révision disponible dans l’image. Elles doivent correspondre. L’historique Alembic se trouve dans le schéma configuré.

L’application locale répond sur [http://localhost:8000](http://localhost:8000). Pour consulter les journaux ou arrêter le conteneur :

```bash
docker compose logs -f quiz-engine
docker compose down
```

En cas d’erreur `permission denied for schema qe`, vérifier auprès de l’administrateur PostgreSQL les droits sur le schéma. Si une table de même nom existe déjà, examiner son origine et l’état de la base avant toute modification.

### Commandes sur l’hôte

Pour exécuter Alembic sans Docker, charger les variables de connexion et le chemin du secret dans l’environnement du shell. `DB_HOST` doit être accessible **depuis l’hôte**, par exemple `127.0.0.1` si PostgreSQL publie son port localement. Le nom `pg-carthographie` est destiné au réseau Docker.

```bash
uv run alembic upgrade head
uv run alembic current
```

`uv run alembic upgrade head --sql` permet d’examiner le SQL généré. Les tests PostgreSQL d’intégration nécessitent une base de test dédiée ; leur configuration est décrite dans le [modèle de données](MODELE_DONNEES.md#première-migration-de-préparation).

## Site web sur un VPS

Le déploiement VPS est **à compléter avant utilisation en production**. La [stack technique](STACK_TECHNIQUE.md#docker-et-vps) prévoit notamment Traefik, HTTPS, une image versionnée, un utilisateur non privilégié et un endpoint de santé. Le [Dockerfile actuel](../Dockerfile) et la configuration de production ne satisfont pas encore toute cette cible. Le fichier [docker-compose.prod.yml](../docker-compose.prod.yml) ne contient actuellement que le chemin d’un secret : il ne constitue pas un Compose autonome à copier dans `docker-compose.yml`.

Le Dockerfile copie actuellement le contexte de construction entier dans l’image et `.dockerignore` n’exclut pas `.env`. Avant un déploiement, il faut corriger ce point et prévoir l’injection des secrets à l’exécution afin que les identifiants sensibles ne soient pas inclus dans l’image.

Pour préparer un déploiement :

1. Mettre à disposition le PostgreSQL externe, sa base, son schéma dédié et un utilisateur disposant des droits nécessaires aux migrations.
2. Préparer sur le VPS un `.env` avec les paramètres de connexion et un fichier secret contenant le mot de passe PostgreSQL. Le chemin du secret doit être accessible au démon Docker. La configuration de production existante référence `/opt/stacks/_shared/secrets/pg-carthographie/qe_password.txt` ; l’adapter à l’installation.
3. Définir un `config.ini` adapté à l’instance. Prévoir aussi une clé de session propre au déploiement via `SESSION_SECRET_KEY`. Le mécanisme d’identité de production et le parcours des comptes autonomes restent à finaliser.
4. Compléter `docker-compose.prod.yml` avec le service applicatif, les réseaux et les labels Traefik correspondant au domaine et au VPS. Le flux retenu consiste ensuite à copier ce fichier complet vers `docker-compose.yml`.
5. Compiler les catalogues `.po` avant la construction de l’image, puis construire l’image et vérifier la configuration Compose.
6. Appliquer les migrations Alembic sur la base de l’instance, vérifier la révision, puis contrôler le démarrage et le routage HTTPS.

La procédure de publication, l’intégration de l’identité et les vérifications de déploiement restent à finaliser avec le développement de la refonte. Les commandes locales constituent une référence pour la construction et les migrations ; leur adaptation au VPS dépendra du Compose de production complet.
