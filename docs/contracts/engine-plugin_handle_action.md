# Transmettre une action

Statut : en cours de définition.

## Échange

Le moteur transmet au plugin de l’étape de session les actions de l’animateur et les tentatives des participants. Il établit l’identité de la participation et rattache l’action à son contexte de session, d’étape et de panneau. Les modalités exactes de l’enveloppe restent à définir.

Le moteur reçoit les tentatives dans les délais autorisés et les transmet au plugin. L’ordre et les temps de réception nécessaires au traitement restent disponibles selon les règles de conservation de la session. Le moteur confirme la réception dans les délais ou informe le participant qu’elle est trop tardive. La confirmation de réception ne détermine pas le résultat métier.

Le plugin interprète les tentatives et décide de la réponse retenue. Un plugin à clic définitif peut, par exemple, retenir des tentatives identiques avec le temps le moins favorable et considérer une réponse différente comme une anomalie. La règle et son traitement lui appartiennent.

## Limites temporelles et reprise

Le passage à un autre panneau ferme la réception pour le panneau précédent, sauf pendant le panneau de fin de temps, où la tolérance définie dans le [cadrage](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps) s’applique. Après cette limite, la tentative est refusée et n’est pas transmise pour évaluation.

Après reconnexion, le participant retrouve sa participation et l’état correspondant à l’activité. Les modalités de restauration de l’état local de la vue restent à définir. Les identifiants d’action, l’ordre, la déduplication et la concurrence restent également à spécifier.
