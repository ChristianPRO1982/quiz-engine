# Transmettre une mise à jour

Statut : en cours de définition.

## Échange

Le plugin produit des mises à jour pendant l’activité et les transmet au moteur. Le moteur les distribue aux destinataires autorisés. Une mise à jour peut par exemple servir au suivi par l’animateur du nombre de réponses reçues ; son contenu et sa signification relèvent du plugin.

Un plugin peut demander au moteur de transmettre une mise à jour à un seul participant autorisé. Par exemple, il peut afficher son score personnel, les cinq premiers ainsi que le participant précédent et le suivant. Le plugin adapte cette présentation, notamment lorsque le participant figure parmi les cinq premiers ou se trouve en dernière position. Le moteur distribue les données autorisées sans définir la logique de classement du plugin.

Selon son développement, le plugin peut demander la diffusion d’une même mise à jour à tous les joueurs et fournir les cinq premiers au panneau principal. Le moteur distribue ces informations aux destinataires autorisés.

Les participants partagent un panneau de jeu commun. Une vue joueur peut évoluer localement sans transition de panneau. Le passage à un autre panneau ou à une autre étape est effectué par le moteur selon les indications du plugin et les commandes autorisées.

## À préciser

La structure des mises à jour, les destinataires, les permissions, les confirmations, les erreurs et l’ordre des événements restent à définir.
