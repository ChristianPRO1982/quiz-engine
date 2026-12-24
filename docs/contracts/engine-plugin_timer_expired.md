# Signaler la fin d’un chronomètre

Statut : en cours de définition.

## Échange

Le moteur assure le fonctionnement du chronomètre demandé par le plugin. Le chronomètre est visible uniquement sur l’écran principal. Quand il atteint zéro, l’écran principal change de sous-panneau. La marge de réception des réponses reste ouverte. Le sous-panneau reste affiché pendant la plus longue des deux durées : durée d’affichage configurée ou marge de réception. À la fin de cette durée effective, le JavaScript de l’écran principal envoie au moteur une consigne de passage à la suite, qui fait avancer l’étape au panneau suivant.

Si aucune consigne valide n’est reçue, par exemple si l’écran principal est fermé, déconnecté ou en retard, le moteur déclenche le passage au panneau suivant après une marge de secours de 2 secondes suivant la fin de la durée effective d’affichage. Cette marge de secours est configurable. La consigne concerne le panneau et le chronomètre qui l’ont déclenchée. Si la transition a déjà eu lieu, le moteur ignore la consigne arrivée en retard.

La durée d’affichage de fin de temps et la marge de réception sont configurables. La réception se termine à l’expiration de sa propre marge, même si le sous-panneau reste affiché plus longtemps.

Le moteur accepte les tentatives reçues jusqu’à la fin de la tolérance incluse. Il conserve le temps réel de réception et transmet aussi un temps retenu plafonné à la durée du chronomètre. Les détails et exemples figurent dans le [cadrage](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps).

Le moteur communique l’expiration au plugin comme motif de la [demande de panneau suivant](engine-plugin_next_panel.md#motif-de-la-demande). L’atteinte de zéro déclenche le sous-panneau de fin de temps et laisse la réception se poursuivre selon la marge prévue.

## À préciser

Les identifiants de chronomètre, son annulation et sa reprise, l’ordre des événements concurrents, la déduplication et la représentation des temps restent à définir.
