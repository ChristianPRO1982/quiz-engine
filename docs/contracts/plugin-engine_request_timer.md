# Demander un chronomètre

Statut : en cours de définition.

## Échange

Le moteur impose les règles universelles et gère le déroulement du chronomètre. Le plugin expose les paramètres canoniques nécessaires, le créateur du jeu les renseigne et la session reprend ces paramètres. À zéro, l’écran principal change de sous-panneau. À la fin de la durée effective du sous-panneau de fin de temps, le JavaScript de l’écran principal envoie au moteur une consigne de passage à la suite, selon le [contrat de fin de chronomètre](engine-plugin_timer_expired.md). Le plugin indique les conséquences pour son activité et le moteur effectue les transitions autorisées.

Le plugin définit les panneaux de son activité et expose les possibilités de paramétrage du chronomètre pour chacun. Le moteur gère le sous-panneau de fin de temps sur l’écran principal et applique la tolérance de réception définie dans le [cadrage](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps).

## Paramètres universels

- Lorsque le plugin expose le chronomètre, son option est activée par défaut pour la famille activité interactive et désactivée par défaut pour les familles présentation, contribution et restitution. Le mode examen désactive l’option par défaut pour toutes les familles. Le créateur peut l’activer pour limiter le temps par question.
- La durée du chronomètre est obligatoire lorsqu’un chronomètre est demandé.
- Le pré-chronomètre ne comporte pas de paramètre dans le jeu. Sa durée reste configurée côté moteur dans `config.ini`.
- Lorsque le plugin autorise des réponses modifiables et demande l’arrêt anticipé après toutes les réponses attendues, le délai tampon est paramétrable par le plugin et vaut 5 secondes par défaut dans ce cas. Le délai tampon canonique vaut 0 seconde par défaut hors de ce cas. La session utilise la valeur retenue selon le [contrat de configuration](engine-plugin_configure.md#champs-canoniques-du-moteur).

Si le plugin demande l’avancement après toutes les réponses attendues, une valeur de 0 seconde permet la transition immédiate. Le plugin décide si son activité autorise la modification d’une réponse. Le moteur applique la condition et le délai demandés à partir des nouvelles tentatives admissibles, sans comparer leur contenu métier.

## Phases et affichage

Lorsque le chronomètre géré par le moteur est utilisé, son déroulement comporte trois phases :

1. Un pré-chronomètre sous forme de compte à rebours, de 3 secondes par défaut et configurable dans `config.ini`.
2. Le chronomètre dont la durée est paramétrée.
3. La zone de tolérance définie pour la réception des réponses.

Le moteur gère ces phases. Les réponses des participants ne sont pas acceptées pendant le pré-chronomètre. Le chronomètre paramétré démarre automatiquement à la fin du pré-chronomètre. Le plugin doit prévoir l’affichage du chronomètre dans la vue principale à l’aide d’un emplacement universel, par exemple un élément Jinja ou une balise universelle. Le mécanisme exact reste à définir.

## Arrêt anticipé

L’animateur peut demander le panneau suivant avant l’échéance. Un plugin de la famille activité interactive ou contribution peut aussi demander explicitement au moteur d’avancer lorsque tous les participants attendus ont répondu. Le moteur réévalue cette condition à partir des réponses reçues et des participations encore attendues, notamment après un retrait ou un bannissement. La condition est remplie dès que tous les participants encore attendus ont répondu, y compris si le dernier participant attendu est retiré ou banni et qu’il n’en reste aucun. Lorsque la condition est remplie et que le délai tampon éventuel est écoulé, il demande le panneau suivant. Si un chronomètre est en cours, il l’arrête sans afficher le sous-panneau de fin de temps. Si le plugin a également demandé un délai tampon, l’intervalle démarre lorsque la condition est remplie, à la réception de la dernière réponse attendue ou lors du retrait ou du bannissement qui remplit cette condition. Chaque nouvelle tentative admissible enregistrée relance cet intervalle depuis zéro. Le renvoi d’une tentative déjà enregistrée ne le relance pas. Une intervention autorisée de l’animateur peut interrompre l’attente. À l’échéance du chronomètre, la procédure de [fin de chronomètre](engine-plugin_timer_expired.md) prend le relais. Le délai tampon ne prolonge ni le chronomètre ni sa marge de réception. Les [règles de participation](CADRAGE_ECHANGES.md#réponses-attendues-et-déconnexion) déterminent qui reste attendu.

## À préciser

La forme de la demande et de sa réponse, les identifiants, les erreurs, l’annulation, la reprise et la concurrence restent à définir.
