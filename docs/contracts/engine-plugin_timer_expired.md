# Signaler la fin d’un chronomètre

Statut : en cours de définition.

## Échange

Le moteur assure le fonctionnement du chronomètre demandé par le plugin. Le chronomètre est visible uniquement sur l’écran principal. Quand il atteint zéro, l’écran principal change de sous-panneau. La marge de réception des réponses reste ouverte. Le sous-panneau reste affiché pendant la plus longue des deux durées : durée d’affichage configurée ou marge de réception. À la fin de cette durée effective, le JavaScript de l’écran principal envoie au moteur une consigne de passage à la suite, qui fait avancer l’étape au panneau suivant.

Si l’écran principal est fermé ou déconnecté et ne transmet pas la consigne, le moteur déclenche lui-même le passage au panneau suivant après une marge de secours de 2 secondes suivant la fin de la durée effective d’affichage. Cette marge de secours est configurable. Si la consigne de l’écran principal arrive après que le moteur a déjà effectué cette transition, elle est ignorée afin d’éviter de sauter un panneau.

La durée d’affichage de fin de temps et la période de réception après échéance sont configurables. La durée effective d’affichage est la plus longue des deux durées. La réception des réponses prend fin à l’expiration de la marge de réception, même si le sous-panneau reste affiché plus longtemps.

Le moteur accepte les tentatives reçues jusqu’à la fin de la tolérance incluse. Il conserve le temps réel de réception et transmet aussi un temps retenu plafonné à la durée du chronomètre. Les détails et exemples figurent dans le [cadrage](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps).

## À préciser

Les identifiants de chronomètre, son annulation et sa reprise, l’ordre des événements concurrents, la déduplication et la représentation des temps restent à définir.
