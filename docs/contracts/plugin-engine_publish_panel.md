# Fournir un panneau et ses vues

Statut : en cours de définition.

## Échange

Le plugin fournit au moteur les panneaux de son activité et leurs vues. Lors de l’initialisation, il retourne ensemble le panneau principal, le panneau de contrôle et le panneau joueur, selon le [contrat d’initialisation](engine-plugin_initialize.md). Les panneaux sont responsives et peuvent contenir des sous-panneaux.

Le plugin génère le HTML. Pour un même panneau de jeu, les participants reçoivent le rendu commun prévu par le plugin ; les données individuelles autorisées sont transmises à chaque destinataire concerné. Le plugin peut prévoir dans ses vues des emplacements pour afficher les données universelles autorisées.

La vue joueur peut évoluer localement sans changement du panneau commun, par exemple après une réponse définitive. Le moteur orchestre les transitions de panneaux et d’étapes. Le plugin peut aussi fournir le HTML des éléments propres au panneau pour le suivi de l’animateur.

## À préciser

Le format des panneaux et de leurs sous-panneaux, la livraison du HTML et du JavaScript, le mécanisme de gabarit, les permissions, les confirmations et la restauration des vues restent à définir.
