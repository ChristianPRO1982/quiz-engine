# Contrats moteur–plugin

Ces fichiers décrivent les mécanismes identifiés et les décisions déjà prises. Les formats et points ouverts restent à définir avant leur utilisation comme contrats techniques. Le [cadrage des échanges](CADRAGE_ECHANGES.md) contient les décisions communes et les points à spécifier. Le [glossaire](../VOCABULAIRE.md) définit les termes employés.

Les contrats appliquent les [principes de fonctionnement](../VISION.md#principes-de-fonctionnement) du projet : poursuivre la session autant que possible en signalant les erreurs, et réserver la logique des activités aux plugins.

Le nom indique l’initiateur, le destinataire et l’objectif de l’échange. Un fichier décrit aussi les réponses à cet échange. Pour chaque session, le moteur communique avec un seul plugin à la fois. Les sessions sont indépendantes et peuvent communiquer simultanément avec leurs plugins respectifs.

| Fichier | Objectif |
| --- | --- |
| [engine-plugin_identify.md](engine-plugin_identify.md) | Identifier un plugin |
| [engine-plugin_configure.md](engine-plugin_configure.md) | Configurer une étape de jeu |
| [engine-plugin_initialize.md](engine-plugin_initialize.md) | Initialiser une étape de session |
| [engine-plugin_handle_action.md](engine-plugin_handle_action.md) | Transmettre une action |
| [engine-plugin_next_panel.md](engine-plugin_next_panel.md) | Demander le panneau suivant |
| [engine-plugin_timer_expired.md](engine-plugin_timer_expired.md) | Signaler la fin d’un chronomètre |
| [engine-plugin_recalculate.md](engine-plugin_recalculate.md) | Demander un recalcul |
| [engine-plugin_finalize.md](engine-plugin_finalize.md) | Terminer une étape de session |
| [plugin-engine_update.md](plugin-engine_update.md) | Transmettre une mise à jour |
| [plugin-engine_request_timer.md](plugin-engine_request_timer.md) | Demander un chronomètre |
| [plugin-engine_publish_panel.md](plugin-engine_publish_panel.md) | Fournir un panneau et ses vues |
| [plugin-engine_publish_data.md](plugin-engine_publish_data.md) | Transmettre des données et résultats |
| [engine-plugin_deliver_data.md](engine-plugin_deliver_data.md) | Transmettre du contenu opaque à un plugin |
