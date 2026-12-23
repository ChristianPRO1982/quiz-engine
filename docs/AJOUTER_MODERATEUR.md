# Ajouter un modérateur en mode autonome

La personne crée d’abord son compte sur le site.

En local, depuis la racine du projet, lancer :

```bash
./scripts/ajouter-moderateur modo
```

Remplacer `modo` par le pseudo du compte. Le script utilise la connexion PostgreSQL et le schéma configurés pour le conteneur Quiz Engine. Il indique si le rôle a été attribué, si le compte est déjà modérateur ou si le compte actif est introuvable.

En production, depuis le répertoire contenant le Docker Compose de l’instance, lancer :

```bash
docker compose exec -T quiz-engine python -m quiz_engine.preparation.add_moderator modo
```

Actualiser le site après l’attribution. Un modérateur connecté peut ensuite attribuer ce rôle depuis l’interface. L’intégration avec un fournisseur externe comme Keycloak sera documentée ultérieurement.
