# Revue et décisions de refonte

> Ces décisions retracent un essai technique. Le [cadrage produit](../docs/VISION.md) fixe le rôle du moteur et les questions à résoudre avant de reprendre le développement.

Le premier parcours est un QCM fourni en français. L’hôte invite par QR ou code, ouvre et clôt chaque question puis affiche les résultats. Les joueurs répondent sur téléphone. L’éditeur, les comptes, le catalogue de plugins, les diapositives et le replay attendront un besoin validé. La refonte utilise une base neuve.

| Référence existante | Décision |
| --- | --- |
| README et contrat projet | Garder le temps réel, l’usage sur téléphone, les invitations QR et la cible de 80 joueurs. |
| Règles Codex, responsabilités moteur, score et déterminisme | Le moteur gère la session et la diffusion. Le QCM intégré résout les réponses et calcule les scores entiers. |
| Contrats HTTP, WebSocket, schéma et interface de plugins | Garder la documentation v1 comme référence historique. Le parcours neuf a son propre contrat v2 dans ce dossier. |
| Manifeste, catalogue et guides de plugins | Reporter la découverte et le chargement de plugins au-delà du premier parcours. |
| Runbook, migrations et CI | Repartir avec une seule migration des résultats dans une base dédiée. Les 10 migrations historiques passent sur une base PostgreSQL 16 vierge. Le workflow historique de dev n’en applique que 3. Le Python système 3.12 a disparu de la machine de travail, mais uv dispose d’un Python 3.12 géré. |

FastAPI sert le HTML et l’API du même domaine. Les requêtes HTTP portent les actions et le WebSocket diffuse l’état. Le serveur fonctionne avec un seul processus. La reconnexion d’un navigateur récupère son état tant que le processus reste en vie. PostgreSQL conserve les résultats finaux. Ce périmètre permet de vérifier le flux sans ajouter de synchronisation entre processus. [WebSockets dans FastAPI](https://fastapi.tiangolo.com/advanced/websockets/)

L’essai de l’écran joueur à 390 px a couvert la coupure simulée, la reprise, la sélection, la confirmation et la correction en HTML/CSS/JavaScript et en Svelte 5 avec Vite 8. La variante compilée Svelte produisait 16,56 kB de JavaScript compressé en gzip. Le parcours HTML/CSS/JavaScript partage un module de connexion et une vue de question entre les rôles. On le retient pour livrer ce parcours avec une seule boucle de mise à jour et sans chaîne de build frontend. [Démarrage Vite](https://vite.dev/guide/)

Le prototype simule le lobby, l’erreur de code, la question, la confirmation, la perte de connexion, la reprise et les résultats dans les deux vues. La validation humaine sur un ordinateur et deux téléphones est le jalon de remplacement. L’application historique reste disponible pendant ces essais.
