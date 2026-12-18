# Transmettre du contenu opaque à un plugin

Statut : en cours de définition.

## Échange

Le moteur peut transmettre à un plugin autorisé du contenu opaque qu’il a reçu auparavant. Le contenu peut provenir d’un autre plugin. Le transfert s’effectue en deux échanges successifs : plugin émetteur vers moteur, puis moteur vers plugin destinataire. Le moteur échange avec un seul plugin à la fois et les plugins ne communiquent pas directement.

Le moteur transporte le contenu sans en interpréter le sens métier. Les informations de gestion doivent lui permettre d’appliquer le routage, les permissions, la conservation et l’effacement. Les données individuelles confiées au moteur sont rattachées à la participation concernée.

En V1, un plugin de restitution utilise les données universelles autorisées et ne lit pas le contenu opaque d’un autre plugin. La possibilité générale de transport est prévue pour les contrats futurs.

## À préciser

Les enveloppes, la désignation du destinataire, la compatibilité des contenus, les permissions, les confirmations et les erreurs restent à définir. L’utilisation métier du contenu relève des plugins.
