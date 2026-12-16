# Quiz en direct

> Ce dossier contient le prototype QCM réalisé avant la reprise du [cadrage produit](../docs/VISION.md).

L’hôte lance un QCM de culture générale, partage un code ou un QR et mène la partie jusqu’aux résultats. Chaque joueur participe depuis son téléphone.

## Lancer le parcours

Utilise une base PostgreSQL vide dédiée à la refonte. Les commandes suivantes lancent une base locale de démonstration avec Docker, puis installent l’application depuis son verrou de dépendances.

```sh
docker run --rm -d --name livequiz-local \
  -e POSTGRES_USER=livequiz -e POSTGRES_PASSWORD=local_test -e POSTGRES_DB=livequiz \
  -p 127.0.0.1:55432:5432 postgres:16
until docker exec livequiz-local pg_isready -h 127.0.0.1 -U livequiz -d livequiz; do sleep 1; done
cd rebuild
uv sync --locked
export LIVEQUIZ_DATABASE_URL=postgresql://livequiz:local_test@127.0.0.1:55432/livequiz
uv run python -m livequiz.storage
uv run uvicorn livequiz.app:create_app --factory --ws websockets-sansio --host 0.0.0.0 --port 8000
```

Ouvre l’application sur l’adresse réseau de l’ordinateur, par exemple `http://192.168.1.15:8000`, avec les téléphones sur le même Wi-Fi. Le QR et le lien reprennent l’adresse ouverte par l’hôte. Pour un essai sur un seul ordinateur, ouvre `http://127.0.0.1:8000`. La démo simulée est accessible aux chemins `/demo/host` et `/demo/player` avec le code `COSMOS`.

Les parties en cours sont conservées pendant la vie du serveur. Démarre un seul worker. Les résultats des parties terminées sont stockés dans PostgreSQL.

## Valider le design

- Ouvrir la vue hôte sur ordinateur, scanner le QR sur un téléphone, puis rejoindre par code sur un second.
- Vérifier que chacun rejoint sans aide et comprend l’état d’attente, la confirmation de réponse et les résultats.
- Couper puis rétablir le Wi-Fi d’un des téléphones pendant une question. Vérifier qu’il retrouve la question en cours et sa réponse si elle avait été confirmée.
- Relever les points de friction et valider les parcours avant de retirer l’application historique sur la branche de refonte.

## Tests

```sh
uv run playwright install chromium
LIVEQUIZ_TEST_DATABASE_URL="$LIVEQUIZ_DATABASE_URL" uv run pytest -q
```

La suite couvre les vues Chromium, la reconnexion, les rôles, le renvoi de réponse, la reprise après une erreur de stockage, 80 connexions WebSocket simultanées et l’enregistrement sur PostgreSQL. Réserve `LIVEQUIZ_TEST_DATABASE_URL` à une base de test.

Voir [la revue et les décisions](DECISIONS.md) et [le contrat v2](CONTRACT.md).
