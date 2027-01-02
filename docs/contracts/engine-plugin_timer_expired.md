# Signaler la fin d’un chronomètre

Statut : en cours de définition.

## Échange

Le moteur assure le fonctionnement du chronomètre demandé par le plugin. Le chronomètre est visible uniquement sur l’écran principal. Le moteur communique son expiration au plugin comme motif de la [demande de panneau suivant](engine-plugin_next_panel.md#motif-de-la-demande).

### Affichage simple et restitution autorisée

Le moteur déclenche lui-même la transition dès l’échéance du panneau actif. Cette transition fonctionne lorsque l’écran principal est fermé, déconnecté ou que son JavaScript est défaillant.

### Interaction avec les joueurs

Quand le chronomètre atteint zéro, l’écran principal change de sous-panneau. La marge de réception des réponses reste ouverte. Le sous-panneau reste affiché pendant la plus longue des deux durées : durée d’affichage configurée ou marge de réception. À la fin de cette durée effective, le JavaScript de l’écran principal envoie au moteur une consigne de passage à la suite, qui fait avancer l’étape au panneau suivant.

Si le moteur ne reçoit aucune consigne valide, notamment en cas de fermeture, de déconnexion ou de défaillance du JavaScript de l’écran principal, il déclenche lui-même le passage au panneau suivant après une marge de secours de 2 secondes suivant la fin de la durée effective d’affichage. Cette marge de secours est configurable. La consigne concerne le panneau et le chronomètre qui l’ont déclenchée. Une consigne tardive visant un panneau déjà quitté est ignorée.

La durée d’affichage de fin de temps et la marge de réception sont configurables. La réception se termine à l’expiration de sa propre marge, même si le sous-panneau reste affiché plus longtemps.

Le moteur accepte les tentatives reçues jusqu’à la fin de la tolérance incluse. Il conserve le temps réel de réception et transmet aussi un temps retenu plafonné à la durée du chronomètre. Les détails et exemples figurent dans le [cadrage](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps).

## À préciser

Les identifiants de chronomètre, son annulation et sa reprise, l’ordre des événements concurrents, la déduplication et la représentation des temps restent à définir.
