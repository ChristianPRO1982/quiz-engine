# Transmettre une action

Statut : en cours de définition.

## Échange

Le moteur transmet au plugin de l’étape de session les actions de l’animateur et les tentatives des participants autorisées pour cette activité. Il établit l’identité de la participation et rattache l’action à son contexte de session, d’étape et de panneau. Les modalités exactes de l’enveloppe restent à définir.

Le moteur reçoit les tentatives dans les délais autorisés et les transmet au plugin. L’ordre et les temps de réception nécessaires au traitement restent disponibles selon les règles de conservation de la session. Le moteur confirme la réception dans les délais ou informe le participant qu’elle est trop tardive. La confirmation de réception ne détermine pas le résultat métier.

Le plugin interprète les tentatives et décide de la réponse retenue. Un plugin à clic définitif peut, par exemple, retenir des tentatives identiques avec le temps le moins favorable et considérer une réponse différente comme une anomalie. La règle et son traitement lui appartiennent.

Seul un [panneau d’interaction](plugin-engine_publish_panel.md#nature-du-panneau) peut collecter des réponses. Le moteur conserve chaque tentative admissible avec la participation et l’identifiant du panneau de collecte, de façon à distinguer plusieurs collectes pour la même étape. À la résolution, il peut fournir au plugin l’historique complet des tentatives admissibles du panneau concerné, avec leur ordre et leurs temps de réception, selon les permissions et règles de conservation. Le format et les modalités de remise de ces historiques restent à préciser. Les autres actions autorisées, dont la contestation, suivent leurs propres règles.

## Identifiant et renvoi d’une action

Chaque envoi de réponse possède un identifiant unique. Si le navigateur renvoie le même message, notamment après une coupure avant confirmation, il conserve cet identifiant. Le moteur reconnaît le renvoi comme la même action afin de ne pas créer une nouvelle tentative pour le plugin. Si la réponse a déjà été enregistrée mais que sa confirmation a été perdue, le moteur renvoie cette confirmation lorsque c’est possible, y compris après le passage au panneau suivant. Un nouveau clic constitue une nouvelle tentative avec un nouvel identifiant ; le plugin l’interprète selon ses règles.

## Retour au participant

Lors de l’envoi d’une réponse, définitive ou modifiable, une première coche apparaît sur le bouton du QCM et une notification dans la zone commune en haut de l’interface indique que l’envoi est fait. Lorsque le moteur confirme l’enregistrement de la réponse, une seconde coche apparaît et la notification est mise à jour. La confirmation d’enregistrement reste distincte de l’interprétation métier par le plugin.

Si le moteur ne parvient pas à enregistrer la réponse, une notification d’erreur est affichée au participant, qui peut réessayer de l’envoyer. Après un rechargement complet, l’interface retrouve le fait que la réponse a été envoyée et affiche les coches et le sous-panneau correspondant à son état de confirmation.

La présentation dépend du panneau. Un QCM à réponse définitive peut afficher immédiatement un sous-panneau après le clic : celui-ci présente la première coche, puis la seconde à réception de la confirmation. La zone commune de notification reste au même emplacement et montre l’action. Les détails d’affichage pour les autres activités restent à définir.

## Notifications du participant

Le participant dispose d’une zone commune de notification, sous la forme d’une barre immuable en haut de l’interface. Une notification contient un code et un message à afficher dans cette barre. Le panneau joueur peut interpréter le code pour afficher cette notification ou une variation, selon le développement du plugin. La barre reste en place lorsque le panneau change.

## Échec de transmission au plugin

Si le moteur a enregistré une réponse mais ne parvient pas à la transmettre au plugin, il signale l’erreur à l’animateur et la session continue autant que possible. Les erreurs constatées pour l’étape sont notifiées avec les détails disponibles, aussi précisément que possible : la participation concernée, la réponse, le temps et les score et note potentiels lorsqu’ils sont disponibles.

La reprise automatique de ces cas dans les scores officiels n’est pas possible selon la règle actuelle. Leur traitement reste à décider à partir de cas réels. Les informations affichées respectent les permissions et les règles de conservation de la session.

## Limites temporelles et reprise

La réception est ouverte pour le panneau de collecte concerné selon ses paramètres. À l’échéance d’un chronomètre interactif, elle se poursuit jusqu’à la fin de la [marge de réception](CADRAGE_ECHANGES.md#tolérance-et-panneau-de-fin-de-temps). Une transition avant cette limite ferme la réception pour le panneau quitté. Une nouvelle tentative hors de la période autorisée est refusée et n’est pas transmise pour évaluation, y compris après un échec d’enregistrement. La retransmission d’une confirmation pour une tentative déjà enregistrée reste possible selon les règles de renvoi.

Après reconnexion, le participant retrouve sa participation et l’état correspondant à l’activité. Les modalités techniques de restauration des coches et du sous-panneau correspondant restent à définir. Les modalités techniques des identifiants, de la déduplication, de l’ordre et de la concurrence restent à spécifier.
