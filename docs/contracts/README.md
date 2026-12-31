# Contrats moteur–plugin

Ces fichiers décrivent les mécanismes identifiés et les décisions déjà prises. La préparation dispose de contrats techniques en Python. Les formats de session seront affinés à partir des premiers retours d’intégration. Le [cadrage des échanges](CADRAGE_ECHANGES.md) contient les décisions communes et les points à spécifier. Le [glossaire](../VOCABULAIRE.md) définit les termes employés.

Les contrats appliquent la [charte architecturale](../CHARTE_ARCHITECTURALE.md). Elle définit les responsabilités et la place des contrats au sein des références du projet.

Le nom indique l’initiateur, le destinataire et l’objectif de l’échange. Un fichier décrit aussi les réponses à cet échange. Pour chaque session, le moteur communique avec un seul plugin à la fois. Les sessions sont indépendantes et peuvent communiquer simultanément avec leurs plugins respectifs.

## Préparation

Les échanges d’identification et de configuration disposent d’[interfaces et d’objets Python](../../quiz_engine/contracts/preparation.py).

| Contrat | Moment |
| --- | --- |
| [Identifier un plugin](engine-plugin_identify.md) | Au démarrage, pour découvrir et vérifier la déclaration du plugin. |
| [Configurer une étape de jeu](engine-plugin_configure.md) | À l’édition et à la vérification d’une étape de jeu. Le contrat cadre aussi la [portabilité des jeux et l’assistance à la préparation](engine-plugin_configure.md#portabilité-des-jeux-et-assistance-à-la-préparation). |

## Session

| Moment | Contrat | Échange |
| --- | --- | --- |
| Ouverture de l’étape | [Initialiser une étape](engine-plugin_initialize.md) | Le moteur transmet la configuration figée et le contexte autorisé. Le plugin retourne les templates initiaux disponibles et les données de rendu. |
| Affichage | [Fournir un panneau et ses vues](plugin-engine_publish_panel.md) | Le plugin déclare la nature et les paramètres du panneau et fournit ses vues. Le moteur applique les permissions avant de les distribuer. |
| Collecte en direct | [Transmettre une action](engine-plugin_handle_action.md) | Le moteur valide l’enveloppe, enregistre les tentatives et diffuse les événements aux écrans autorisés. Le backend du plugin reçoit l’historique à la résolution. |
| Affichage en direct | [Transmettre une mise à jour](plugin-engine_update.md) | Le frontend du plugin interprète les événements diffusés. Le moteur achemine aussi les mises à jour autorisées. |
| Chronométrage | [Demander un chronomètre](plugin-engine_request_timer.md) | Le plugin demande les mécanismes de chronométrage applicables au panneau. Le moteur les exécute. |
| Chronométrage | [Signaler la fin d’un chronomètre](engine-plugin_timer_expired.md) | Le moteur gère l’échéance, la tolérance de réception et le déclenchement de la transition. |
| Transition | [Demander le panneau suivant](engine-plugin_next_panel.md) | Le moteur fournit les données actualisées. Le plugin retourne le panneau suivant ou signale la fin de l’étape. |
| Publication | [Transmettre des données et résultats](plugin-engine_publish_data.md) | Le plugin fournit des données universelles, une liste complète de résultats ou du contenu opaque. |
| Résolution et fin d’étape | [Terminer une étape](engine-plugin_finalize.md) | Après la collecte, le backend du plugin reçoit l’historique pour produire les résultats. Le moteur finalise les totaux ou écarte les résultats lors d’un saut. |
| Recalcul | [Demander un recalcul](engine-plugin_recalculate.md) | Le moteur sollicite le plugin concerné avec les données autorisées, puis applique le résultat recalculé. |
| Transport entre étapes | [Transmettre du contenu opaque](engine-plugin_deliver_data.md) | Le moteur remet à un plugin autorisé du contenu déjà publié, dans un échange distinct. |

### Retours d’intégration

L’intégration de la slide dans le moteur de préparation permet de vérifier sa déclaration, l’édition de sa configuration et la présentation des erreurs. Les premiers essais en session permettront ensuite de préciser les formats sur des cas observables :

- Fournir les vues d’une slide, puis vérifier que le moteur complète un écran omis, termine l’étape sur une réponse valide sans template ni désignation de panneau de fin et signale une réponse invalide.
- Vérifier les motifs de transition et le traitement d’une réponse tardive lors d’un changement de panneau ou d’un saut d’étape.
- Éprouver la déduplication, la restauration des vues et du chronomètre après une coupure, ainsi que la coordination entre workers, lors de l’intégration du moteur de session.
- Éprouver le [parcours de référence](CADRAGE_ECHANGES.md#parcours-de-référence), notamment les collectes distinctes, les restitutions ignorées et l’avancement automatique même après la déconnexion de l’écran principal.

Les retours complètent les contrats concernés à mesure que ces scénarios sont exercés. Le moteur de préparation et le premier plugin peuvent s’appuyer sur les contrats de préparation actuels.

### Scénarios de référence

| Scénario | Critère à vérifier |
| --- | --- |
| A. QCM sans représentation en direct | Le moteur stocke les tentatives et les diffuse à l’écran de contrôle. Aucun événement de réponse individuel n’est envoyé à l’écran principal. |
| B. QCM avec représentation en direct | Si le mode le permet et que le plugin le demande, l’écran principal reçoit chaque tentative enregistrée et le JavaScript du plugin déplace la représentation du joueur. Aucun appel de résolution ni aucune évaluation n’intervient par tentative. |
| C. Réponses modifiables | Les choix A, C et B restent présents dans l’historique dans leur ordre d’arrivée. Toute nouvelle tentative admissible relance le délai tampon applicable, sans prolonger la limite de réception. Un renvoi avec le même identifiant reste une seule tentative. |
| D. Mode examen | Les réponses arrivent à l’écran de contrôle et sont masquées par défaut. La commande par étape les révèle à l’examinateur sans les envoyer à l’écran principal ou à l’écran joueur. |
| E. Reconnexion | L’écran reconnecté rejoue les seuls événements qui lui sont autorisés et reprend le flux sans trou ni doublon, y compris si une tentative arrive pendant le rejeu. Le frontend reconstruit sa vue sans appel au backend du plugin. |
| F. Défaillance graphique | Une erreur du JavaScript du plugin laisse le moteur enregistrer les tentatives et piloter le chronomètre et la clôture. Les autres écrans continuent. L’animateur est informé si l’erreur est détectable. |
| G. Résolution | Le backend du plugin reçoit l’historique complet enregistré à la fermeture de chaque panneau de réponse. Il établit les résultats d’étape. Le moteur applique les règles de totalisation. Le classement et sa représentation restent du ressort du plugin. |

### Compatibilité et versionnement

Les contrats de session sont en cours de définition. La collecte suivie d’une résolution remplace l’ancien échange proposé qui déléguait chaque tentative au backend du plugin. Ce comportement est incompatible avec un prototype qui attend un appel serveur par tentative. L’enveloppe de session n’a pas encore de version publiée. Toute évolution incompatible d’un contrat une fois stabilisé devra être annoncée et signalée selon les [conventions de versionnement](../STACK_TECHNIQUE.md#versionnement-des-plugins), avec `BREAKING CHANGE` lorsqu’elle s’applique.

Le contrat Python de [préparation](../../quiz_engine/contracts/preparation.py) initialise actuellement le délai tampon à 0 seconde et ne reçoit pas les capacités nécessaires pour appliquer le nouveau défaut conditionnel. L’alignement attendu est suivi dans la [feuille de route](../ROADMAP.md). La forme des champs de configuration et les valeurs déjà enregistrées sont conservées dans ce cadrage.

### Arbitrages et formats ouverts

- Préciser la reprise de l’affichage d’une étape non validée lors d’un retour sans relance.
- Aligner les champs actuels de préparation et de lancement sur les [cinq modes](../VISION.md#paramètres-de-score-du-jeu-et-de-la-session). Le code de préparation déduit actuellement l’indicateur d’examen du mode de score pour initialiser le chronomètre. Une interrogation et un examen utilisent tous deux les notes seules et doivent rester distincts. Formaliser les permissions de consultation et de distribution par l’animateur, et les modes qui autorisent l’écran principal à recevoir les événements demandés par un plugin.
- Formaliser les objets et le protocole WebSocket, dont la déclaration des besoins de diffusion, l’identité et l’ordre des événements, les repères de rejeu, la portée du rejeu après une transition et le traitement des événements devenus caducs ou effacés pendant une resynchronisation.
