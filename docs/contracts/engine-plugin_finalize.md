# Terminer une étape de session

Statut : en cours de définition.

## Responsabilités

Le plugin indique au moteur lorsqu’il n’a plus de panneau. Le moteur vérifie et effectue la transition vers l’étape de session suivante. Le plugin ne modifie pas directement l’état de la session.

L’animateur peut passer à l’étape suivante ou arrêter la session à tout moment. Lorsqu’une étape se termine prématurément, le plugin interprète les données effectivement reçues. Le moteur ferme la période de réception du panneau précédent selon les règles de chronomètre et de tolérance du [cadrage](CADRAGE_ECHANGES.md#ouverture-et-fermeture-des-réponses).

La fin d’une étape est distincte de la clôture de la session. À la clôture, le moteur affiche l’écran commun de fin et applique les règles de conservation et d’effacement.

## À préciser

La nécessité d’un appel de clôture distinct, son contenu, les résultats à transmettre, les erreurs et la gestion d’une interruption anticipée restent à définir. Le présent document ne présuppose pas de message technique supplémentaire.
