# Demander un chronomètre

Statut : en cours de définition.

## Échange

Le plugin peut demander au moteur de déclencher un chronomètre et en définir la durée. Le moteur assure son fonctionnement. À zéro, l’écran principal change de sous-panneau. À la fin de la marge de réception, le JavaScript de l’écran principal envoie au moteur une consigne de passage à la suite, selon le [contrat de fin de chronomètre](engine-plugin_timer_expired.md). Le plugin indique les conséquences pour son activité et le moteur effectue les transitions autorisées.

Le plugin définit les panneaux de son activité et la présence éventuelle d’un chronomètre pour chacun. Le moteur fournit le panneau commun de fin de temps et applique la tolérance de réception définie dans le [cadrage](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps).

## À préciser

La forme de la demande et de sa réponse, les identifiants, les erreurs, l’annulation, la reprise et la concurrence restent à définir.
