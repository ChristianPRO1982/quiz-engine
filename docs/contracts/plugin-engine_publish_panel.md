# Fournir un panneau et ses vues

Statut : en cours de définition.

## Échange

Le plugin fournit au moteur les panneaux de son activité et leurs vues. Lors de l’initialisation, il retourne ensemble le panneau principal, le panneau de contrôle et le panneau joueur, selon le [contrat d’initialisation](engine-plugin_initialize.md). Les panneaux sont responsives et peuvent contenir des sous-panneaux. Un panneau et ses sous-panneaux constituent un ensemble complet sur une seule page HTML ; les sous-panneaux représentent des états de cette page.

Le plugin fournit le HTML, le CSS et le JavaScript de ses panneaux, séparément lorsque cela est possible. À chaque changement de panneau, il fournit à nouveau le HTML, le CSS et le JavaScript nécessaires au nouveau panneau. Un panneau peut utiliser le CSS et le JavaScript du site et ne pas nécessiter de CSS ou de JavaScript propre au plugin. Lors d’un changement de panneau, le moteur retire le CSS propre au panneau précédent et son JavaScript cesse de fonctionner. Les actions JavaScript encore en cours liées à ce panneau, notamment ses minuteurs et ses écoutes d’événements, sont arrêtées. Le mécanisme technique reste à définir. Le développement du plugin doit veiller à leur bon fonctionnement avec le moteur et les autres éléments de l’interface. Pour un même panneau de jeu, les participants reçoivent le rendu commun prévu par le plugin ; le moteur transmet à chaque participant uniquement les données individuelles qu’il est autorisé à recevoir. Le plugin peut calculer pour tous les joueurs des statistiques destinées à être partagées, y compris un affichage de tous les joueurs. Le moteur distribue ces informations selon les destinataires autorisés. Le plugin peut prévoir dans ses vues des emplacements pour afficher les données universelles autorisées.

La vue joueur peut évoluer localement sans changement du panneau commun, par exemple après une réponse définitive. Le moteur orchestre les transitions de panneaux et d’étapes. Le plugin peut aussi fournir le HTML des éléments propres au panneau pour le suivi de l’animateur.

## Panneau joueur d’attente

Lors du passage au panneau suivant, un nouveau panneau est envoyé. Si le plugin ne prévoit pas de panneau joueur pour la suite, le moteur fournit un panneau d’attente par défaut. Ce panneau sert à faire patienter le participant.

## Reconnexion

Après une reconnexion, le moteur renvoie le panneau en cours si le navigateur le demande. Un simple signal de présence d’un navigateur qui possède déjà le panneau actuel ne déclenche pas son téléchargement. Si la session est passée à un autre panneau pendant la déconnexion, le navigateur reçoit le panneau actuel. Les modalités de synchronisation de l’état restent à définir.

## À préciser

Le format des panneaux et de leurs sous-panneaux, la livraison du HTML et du JavaScript, le mécanisme de gabarit, les permissions, les confirmations et la restauration des vues restent à définir.
