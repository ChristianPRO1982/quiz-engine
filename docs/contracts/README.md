# Contrats moteur–plugin

Ces fichiers décrivent les mécanismes identifiés et les décisions déjà prises. La préparation dispose de contrats techniques en Python. Les formats de session seront affinés à partir des premiers retours d’intégration. Le [cadrage des échanges](CADRAGE_ECHANGES.md) contient les décisions communes et les points à spécifier. Le [glossaire](../VOCABULAIRE.md) définit les termes employés.

Les contrats appliquent les [principes de fonctionnement](../VISION.md#principes-de-fonctionnement) du projet : poursuivre la session autant que possible en signalant les erreurs, et réserver la logique des activités aux plugins.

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
| Interaction | [Transmettre une action](engine-plugin_handle_action.md) | Le moteur identifie la participation et transmet l’action ou la tentative admissible. Le plugin en détermine le sens. |
| Interaction | [Transmettre une mise à jour](plugin-engine_update.md) | Le plugin fournit une mise à jour. Le moteur la distribue selon les permissions. |
| Chronométrage | [Demander un chronomètre](plugin-engine_request_timer.md) | Le plugin demande les mécanismes de chronométrage applicables au panneau. Le moteur les exécute. |
| Chronométrage | [Signaler la fin d’un chronomètre](engine-plugin_timer_expired.md) | Le moteur gère l’échéance, la tolérance de réception et le déclenchement de la transition. |
| Transition | [Demander le panneau suivant](engine-plugin_next_panel.md) | Le moteur fournit les données actualisées. Le plugin retourne le panneau suivant ou signale la fin de l’étape. |
| Publication | [Transmettre des données et résultats](plugin-engine_publish_data.md) | Le plugin fournit des données universelles, une liste complète de résultats ou du contenu opaque. |
| Fin d’étape | [Terminer une étape](engine-plugin_finalize.md) | Le moteur finalise les résultats en fin normale ou les écarte lors d’un saut, puis passe à l’étape suivante. |
| Recalcul | [Demander un recalcul](engine-plugin_recalculate.md) | Le moteur sollicite le plugin concerné avec les données autorisées, puis applique le résultat recalculé. |
| Transport entre étapes | [Transmettre du contenu opaque](engine-plugin_deliver_data.md) | Le moteur remet à un plugin autorisé du contenu déjà publié, dans un échange distinct. |

### Retours d’intégration

L’intégration de la slide dans le moteur de préparation permet de vérifier sa déclaration, l’édition de sa configuration et la présentation des erreurs. Les premiers essais en session permettront ensuite de préciser les formats sur des cas observables :

- Fournir les vues d’une slide, puis vérifier que le moteur complète un écran omis, termine l’étape sur une réponse valide sans template et signale une réponse invalide.
- Vérifier les motifs de transition et le traitement d’une réponse tardive lors d’un changement de panneau ou d’un saut d’étape.
- Éprouver la déduplication, la restauration des vues et du chronomètre après une coupure, ainsi que la coordination entre workers, lors de l’intégration du moteur de session.
- Éprouver le [parcours de référence](CADRAGE_ECHANGES.md#parcours-de-référence), notamment les collectes distinctes, les restitutions ignorées et l’avancement automatique même après la déconnexion de l’écran principal.

Les retours complètent les contrats concernés à mesure que ces scénarios sont exercés. Le moteur de préparation et le premier plugin peuvent s’appuyer sur les contrats de préparation actuels.
