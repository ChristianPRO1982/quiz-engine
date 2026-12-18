# Signaler la fin d’un chronomètre

Statut : en cours de définition.

## Échange

Le moteur assure le fonctionnement du chronomètre demandé par le plugin et lui signale son expiration. Le plugin définit les conséquences de l’expiration et indique la suite de son activité. Le moteur effectue les transitions autorisées. L’expiration change le panneau sans changer l’étape de session.

Le panneau commun de fin de temps est fourni par le moteur sur l’écran principal. Son affichage et la période de réception après échéance sont configurables. Si la durée du panneau est inférieure à la tolérance de réception, le moteur utilise cette dernière pour les deux durées effectives.

Le moteur accepte les tentatives reçues jusqu’à la fin de la tolérance incluse. Il conserve le temps réel de réception et transmet aussi un temps retenu plafonné à la durée du chronomètre. Les détails et exemples figurent dans le [cadrage](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps).

## À préciser

Les identifiants de chronomètre, son annulation et sa reprise, l’ordre des événements concurrents, la déduplication et la représentation des temps restent à définir.
