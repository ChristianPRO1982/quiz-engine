# Transmettre du contenu opaque à un plugin

Statut : en cours de définition.

## Échange

Le moteur peut transmettre à un plugin autorisé du contenu opaque qu’il a reçu auparavant. Le contenu peut provenir d’un autre plugin. Le transfert s’effectue en deux échanges successifs : plugin émetteur vers moteur, puis moteur vers plugin destinataire. Dans chaque session, le moteur échange avec un seul plugin à la fois et les plugins ne communiquent pas directement. Les sessions sont indépendantes et peuvent effectuer leurs échanges simultanément.

Le moteur transporte le contenu sans en interpréter le sens métier. Les informations de gestion doivent lui permettre d’appliquer le routage, les permissions, la conservation et l’effacement. Les données individuelles confiées au moteur sont rattachées à la participation concernée.

En V1, un plugin de restitution utilise les données universelles autorisées et ne lit pas le contenu opaque d’un autre plugin. La possibilité générale de transport est prévue pour les contrats futurs.

## Identifiants de liaison

Lors de la préparation du jeu, le créateur peut créer des identifiants de liaison ou réutiliser ceux déjà créés, à la manière de tags dans un workflow. Ils permettent de relier des étapes de session pour le transport de contenu opaque via le moteur. Ces identifiants sont distincts de l’identifiant en base de données qui relie une étape de jeu à ses paramètres.

Plusieurs étapes d’un même jeu peuvent produire du contenu avec le même identifiant de liaison. Dans une session, chaque nouveau contenu produit pour cet identifiant écrase le contenu précédent associé au même identifiant. Une étape peut aussi utiliser plusieurs identifiants à la fois, ce qui permet de multiplier les contenus opaques et de construire des ramifications. Le créateur du jeu est libre de les organiser ainsi ; les configurations trop complexes sont déconseillées. Un même identifiant de liaison peut être utilisé dans différents jeux. Pendant une session, le moteur utilise la combinaison de l’identifiant de session et de l’identifiant de liaison configuré pour retrouver et distribuer le contenu. Les échanges restent successifs, entre le moteur et un seul plugin à la fois. Si aucun contenu n’a encore été produit pour un identifiant demandé, le moteur transmet une valeur vide au plugin. Sa représentation technique reste à définir. Un assistant qui signalerait cette situation lors de la préparation du jeu est une piste à étudier ; sa mise en place n’est pas décidée.

## Bannissement et recalcul

Lorsqu’un bannissement affecte un contenu opaque, celui-ci est recalculé par le mécanisme de recalcul existant. Le moteur supprime immédiatement les données individuelles qu’il peut rattacher à la participation bannie. En attendant le recalcul, les anciens contenus opaques agrégés restent disponibles et peuvent être transmis aux plugins autorisés. Le moteur orchestre le recalcul avec le plugin concerné, selon les règles du [contrat de recalcul](engine-plugin_recalculate.md).

## Erreur de traitement

Si le plugin ne peut pas traiter la valeur vide et rencontre une erreur, le moteur affiche l’erreur à l’animateur sans arrêter la session. L’animateur peut rafraîchir. Si cela ne résout pas le problème, la commande de passage à l’étape suivante reste disponible selon les règles prévues, notamment l’avertissement de perte de données.

## À préciser

Les enveloppes, les règles de création et de réutilisation des identifiants de liaison, la compatibilité des contenus, les permissions, les confirmations et les erreurs restent à définir. L’utilisation métier du contenu relève des plugins.

Avant la mise en service du transport entre plugins, préciser quels recalculs sont nécessaires lorsqu’un contenu est utilisé par plusieurs étapes successives. Définir aussi les conditions de mise à disposition d’un contenu agrégé en attente de recalcul s’il peut contenir des données d’une participation bannie.
