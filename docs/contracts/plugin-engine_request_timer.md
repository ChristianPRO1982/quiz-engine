# Demander un chronomètre

Statut : en cours de définition.

## Échange

Le moteur fait autorité sur le chronomètre officiel et les références temporelles de ses échanges. Les mécanismes temporels internes du plugin, comme un métronome ou une animation, suivent la [charte architecturale](../CHARTE_ARCHITECTURALE.md#autorité-temporelle-et-exemple).

Le plugin définit les panneaux de son activité et expose leurs possibilités de paramétrage. Chaque panneau a sa propre configuration de chronomètre et de transition. Le plugin peut demander un chronomètre du moteur en précisant sa durée ou en laissant le moteur utiliser la valeur par défaut configurée. Sans demande pour le panneau, le moteur ne démarre aucun chronomètre officiel pour celui-ci. Le moteur exécute le chronomètre demandé selon la [nature du panneau](plugin-engine_publish_panel.md#nature-du-panneau) et applique les règles de [fin de chronomètre](engine-plugin_timer_expired.md). Le chronomètre est facultatif pour chaque nature.

## Paramètres universels

- Lorsque le plugin expose le chronomètre, son option est activée par défaut pour la famille activité interactive et désactivée par défaut pour les familles présentation, contribution et restitution. Le mode examen désactive l’option par défaut pour toutes les familles. Le créateur peut l’activer pour limiter le temps par question.
- La durée effective du chronomètre est obligatoire lorsqu’il est activé et s’exprime en secondes entières strictement positives. Si le plugin demande la valeur par défaut, le moteur la détermine à partir de sa configuration avant de démarrer le chronomètre. Cette unité ne change pas la précision des horodatages ni celle des marges techniques de réception.
- Le pré-chronomètre ne comporte pas de paramètre dans le jeu. Sa durée reste configurée côté moteur dans `config.ini`.
- Lorsque le plugin autorise des réponses modifiables et demande l’arrêt anticipé après toutes les réponses attendues, le délai tampon est paramétrable par le plugin et vaut 5 secondes par défaut dans ce cas. Le délai tampon canonique vaut 0 seconde par défaut hors de ce cas. La session utilise la valeur retenue selon le [contrat de configuration](engine-plugin_configure.md#champs-canoniques-du-moteur).

Si le plugin demande l’avancement après toutes les réponses attendues, une valeur de 0 seconde permet la transition immédiate. Le plugin décide si son activité autorise la modification d’une réponse. Le moteur applique la condition et le délai demandés à partir des nouvelles tentatives admissibles, sans comparer leur contenu métier.

La durée effective d’un panneau peut provenir des paramètres du plugin, de la configuration du jeu, des paramètres de lancement autorisés ou d’une valeur par défaut de `config.ini`. Les valeurs par défaut s’appliquent en l’absence de valeur configurée applicable. Les paramètres du jeu et les choix de lancement restent figés selon le [cadrage](CADRAGE_ECHANGES.md#jeu-et-session). Les priorités entre sources qui ne sont pas déjà définies restent à préciser.

## Phases et affichage

### Affichage simple et restitution autorisée

Le moteur démarre le chronomètre à l’activation du panneau et déclenche la transition à l’échéance. Cinq secondes demandées correspondent à cinq secondes d’affichage avant le déclenchement de la transition, sans pré-chronomètre, délai tampon, marge de réception ou sous-panneau obligatoire de fin de temps. Sans chronomètre, le panneau reste affiché jusqu’à une commande autorisée de l’animateur.

### Interaction avec les joueurs

Lorsque le chronomètre interactif est utilisé, son déroulement comporte trois phases :

1. Un pré-chronomètre sous forme de compte à rebours, de 3 secondes par défaut et configurable dans `config.ini`.
2. Le chronomètre dont la durée est paramétrée.
3. La zone de tolérance définie pour la réception des réponses.

Le moteur gère ces phases. Les réponses des participants ne sont pas acceptées pendant le pré-chronomètre. Le chronomètre paramétré démarre automatiquement à la fin du pré-chronomètre.

### Affichage du chronomètre officiel

Le moteur impose un point d’intégration Jinja et une mécanique commune de mise à jour du chronomètre officiel dans la vue principale. Le plugin choisit les éléments HTML, le style et les animations qui représentent le temps restant. Il peut afficher un texte, un secteur circulaire qui se réduit, les deux ou une autre représentation. Le client commun met directement à jour le texte lorsque le plugin désigne l’élément correspondant dans son template Jinja. Pour une représentation graphique ou une animation, le JavaScript du plugin utilise les valeurs fournies par le client commun. Les noms et formats du point d’intégration Jinja et de l’interface JavaScript commune restent à définir.

Le serveur fournit au client commun l’état du chronomètre, son échéance et les références temporelles nécessaires pour afficher le temps restant. Le client commun se synchronise à l’ouverture du panneau, à la réception d’un changement d’état et à la reconnexion. Il calcule la valeur d’affichage à partir de ces références et communique au plugin la valeur courante, puis ses changements en secondes entières, par exemple `30`, `29`, `28`. Chaque mise à jour est rattachée au chronomètre du panneau actif. Le client écarte les mises à jour devenues obsolètes après une transition.

Les valeurs affichées servent à la présentation. Le moteur garde l’autorité sur l’échéance, la clôture de la collecte et les transitions selon le [contrat de fin de chronomètre](engine-plugin_timer_expired.md).

Le dépôt fournira un exemple d’intégration des éléments Jinja du moteur, des libellés et des réglages dans les vues et la configuration du plugin. Cet exemple sera facultatif et servira de référence pour une présentation harmonisée. L’élément Jinja du chronomètre officiel reste imposé.

Le plugin peut aussi définir ses propres chronomètres, comptes à rebours et réglages. Il fournit alors les champs de paramétrage nécessaires à l’interface de préparation, le HTML et le CSS de leur affichage et le JavaScript nécessaire à leur fonctionnement. Il programme leur affichage dans ses vues. Ces mécanismes internes respectent la [charte architecturale](../CHARTE_ARCHITECTURALE.md#autorité-temporelle-et-exemple) et l’autorité du moteur sur le chronomètre officiel et les transitions universelles.

## Arrêt anticipé

L’animateur peut demander le panneau suivant avant l’échéance, quelle que soit la nature du panneau. Sur un panneau d’interaction, un plugin de la famille activité interactive ou contribution peut aussi demander explicitement au moteur d’avancer lorsque tous les participants attendus ont répondu, même en l’absence de chronomètre. Le moteur réévalue cette condition pour le panneau en cours à partir des réponses reçues et des participations encore attendues, notamment après un retrait ou un bannissement. Elle est remplie dès que tous les participants encore attendus ont répondu, y compris si le dernier participant attendu est retiré ou banni et qu’il n’en reste aucun. Lorsque la condition est remplie et que le délai tampon éventuel est écoulé, le moteur demande le panneau suivant. Si un chronomètre est en cours, il l’arrête sans afficher le sous-panneau de fin de temps. Les [règles de participation](CADRAGE_ECHANGES.md#réponses-attendues-et-déconnexion) déterminent qui reste attendu.

Le délai tampon commence lorsque la condition est remplie. Chaque nouvelle tentative admissible enregistrée pour ce panneau le relance depuis zéro. Le renvoi d’une tentative déjà enregistrée ne le relance pas. Une intervention autorisée de l’animateur peut interrompre cette attente. À l’échéance du chronomètre, la procédure de [fin de chronomètre](engine-plugin_timer_expired.md) prend le relais. Un chronomètre de 30 secondes associé à un délai tampon de 5 secondes garde une échéance de 30 secondes. Le tampon ne prolonge ni le chronomètre ni sa marge de réception.

## À préciser

La forme de la demande et de sa réponse, les identifiants, les erreurs, l’annulation, la reprise et la concurrence restent à définir.
