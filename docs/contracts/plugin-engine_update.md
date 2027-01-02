# Transmettre une mise à jour

Statut : en cours de définition.

## Échange

Le plugin peut fournir des mises à jour pour les destinataires autorisés. Pendant la collecte en direct, le moteur transporte directement les [événements de réponse](engine-plugin_handle_action.md#diffusion-par-écran) et peut fournir des indicateurs universels comme le nombre de tentatives reçues. Le frontend du plugin interprète les événements pour l’affichage. Cet échange de mise à jour ne déclenche pas d’appel au backend du plugin pour chaque réponse.

Lors de la restitution et selon les permissions, un plugin peut demander au moteur de transmettre une mise à jour à un seul participant autorisé. Par exemple, il peut afficher son score personnel, les cinq premiers ainsi que le participant précédent et le suivant. Le plugin adapte cette présentation, notamment lorsque le participant figure parmi les cinq premiers ou se trouve en dernière position. Le moteur distribue les données autorisées sans définir la logique de classement du plugin.

Selon son développement, le plugin peut demander la diffusion d’une même mise à jour à tous les joueurs et fournir les cinq premiers à la vue principale. Le moteur distribue ces informations aux destinataires autorisés.

Les participants partagent un panneau de jeu commun. Une vue joueur peut évoluer localement sans transition de panneau. Le passage à un autre panneau ou à une autre étape est effectué par le moteur selon les indications du plugin et les commandes autorisées.

## À préciser

La structure des mises à jour, les destinataires, les permissions, les confirmations, les erreurs et l’ordre des événements restent à définir.
