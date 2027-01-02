# Charte architecturale de Quiz Engine

Quiz Engine permet de développer des activités nouvelles en s’appuyant sur un moteur commun. Une séparation stable des responsabilités permet aux plugins d’évoluer indépendamment et au moteur de faire respecter les mêmes garanties pour chaque session.

## Dix principes

1. **Dumb engine, smart plugins.** Le moteur orchestre les sessions, les participations, les permissions, les transitions et la distribution des informations. Chaque plugin porte la logique de son activité, ses calculs, ses panneaux et l’expérience qu’il propose. L’ajout d’un plugin s’appuie normalement sur les capacités existantes. Une nouvelle capacité universelle exige une décision architecturale explicite avant de modifier les contrats.
2. **Show must go on.** Pendant une session, le moteur poursuit ce qui peut fonctionner, signale les erreurs aux personnes concernées et applique les règles de journalisation, de reprise et de secours. La continuité respecte la sécurité, l’intégrité des données et l’indépendance des sessions. Une défaillance critique peut imposer l’arrêt de la session concernée.
3. **Fail fast at startup.** Avant de devenir opérationnel, le moteur vérifie l’ensemble des plugins installés. Un échec obligatoire empêche la mise en service. Les vérifications indépendantes se poursuivent pour produire un bilan global. Le [contrat d’identification](contracts/engine-plugin_identify.md#contrôles-au-démarrage) définit les contrôles.
4. **Contract first.** Les contrats précèdent l’implémentation. Ils désignent les responsables, les informations connues de chacun, les décisions qu’ils prennent et les échanges autorisés, avec leurs moments, structures et règles. Une difficulté d’implémentation justifie d’examiner les options dans ce cadre. Toute modification du contrat exige une décision explicite.
5. **Single responsibility.** Chaque responsabilité architecturale a un propriétaire. Le moteur et les plugins respectent cette répartition et utilisent une seule autorité pour chaque mécanisme universel. Le choix des classes, des fonctions et des fichiers reste interne à chaque composant.
6. **Implementation freedom.** Les composants choisissent leurs algorithmes, structures internes, organisation, méthodes de calcul et techniques d’animation dans les limites fixées par les contrats et les exigences de sécurité, de compatibilité et d’intégrité.
7. **No architectural bypass.** Les composants empruntent les circuits de communication prévus et respectent les responsabilités attribuées. Le moteur échange avec un seul plugin à la fois au sein d’une session. Les échanges directs entre plugins sont interdits. Les développeurs, les tests et les revues participent à la vérification de ces frontières.
8. **Respect the intent.** La conformité concerne la formulation d’un contrat et le comportement qu’il vise. Déclarer un podium comme un panneau d’affichage simple est une erreur du plugin. Le moteur applique les règles de la nature déclarée sans interpréter le contenu métier ou graphique.
9. **UI consistency.** Les thèmes, composants et styles communs facilitent une expérience cohérente. La [charte graphique](CHARTE_GRAPHIQUE.md) est indicative pour les plugins. L’usage de ses ressources est libre et leur adoption ne conditionne pas le démarrage.
10. **Creative freedom.** Toute technique ou fonctionnalité interne est autorisée par défaut dans les limites des contrats, de la sécurité, de l’intégrité du moteur et de l’indépendance des sessions. La documentation fixe les frontières de responsabilité et laisse aux plugins l’espace nécessaire pour inventer leurs activités et leurs interfaces.

## Portée des contrôles

| Aspect | Vérification |
| --- | --- |
| Possibilité d’exécution | Le moteur vérifie au démarrage que le plugin se charge et que l’échange d’identification aboutit. |
| Conformité technique | Le moteur contrôle les exigences objectives du déploiement et la validité des échanges au moment où ils interviennent. Les tests approfondissent cette couverture. |
| Conformité fonctionnelle | Le développeur du plugin et les tests fonctionnels vérifient que l’activité produit le résultat attendu. |
| Conformité architecturale | Les développeurs humains et les LLM examinent le partage des responsabilités, l’autorité du moteur et le respect des circuits et de l’intention des contrats. |
| Qualité de l’implémentation | Les tests, les revues et l’usage permettent d’évaluer la qualité du code, les performances et l’ergonomie. |

Le moteur protège son fonctionnement, l’intégrité des échanges et les autres sessions. Un algorithme peu efficace, une question mal formulée ou une animation maladroite ne justifient pas à eux seuls un refus de démarrage. La possibilité de charger un plugin ne vaut ni validation par un modérateur ni approbation de sa qualité ou de son architecture. La [stack technique](STACK_TECHNIQUE.md#qualité-et-releases) précise le rôle de la CI/CD GitHub.

## Autorité temporelle et exemple

Le moteur fait autorité sur le [chronomètre officiel](contracts/plugin-engine_request_timer.md), l’ouverture et la fermeture de la collecte, l’arrêt anticipé universel, le délai tampon, les marges techniques et les transitions à l’échéance. Il fournit les horodatages et les temps de référence utilisés dans les échanges. Le plugin calcule les scores de son activité à partir des données autorisées.

Un plugin fictif de reconnaissance de signatures rythmiques peut synchroniser un métronome graphique, un compteur de battements et une animation au rythme qu’il génère. Ses compteurs internes peuvent utiliser les millisecondes. Le moteur gère indépendamment la durée officielle du panneau, exprimée en secondes entières, la réception des réponses et la transition. Le plugin peut représenter le chronomètre officiel à partir de l’état fourni par le moteur. Cet exemple illustre la frontière entre les deux composants.

Le plugin programme l’affichage de ses propres chronomètres et celui du chronomètre officiel. Pour ce dernier, il utilise l’élément Jinja fourni et imposé par le moteur selon le [contrat de chronométrage](contracts/plugin-engine_request_timer.md#phases-et-affichage).

## Hiérarchie des références

1. La **charte architecturale** et la philosophie du projet fixent les principes.
2. Les **contrats** définissent les responsabilités et les échanges entre composants.
3. Les **spécifications techniques** précisent les exigences de réalisation.
4. Les **implémentations** réalisent ces exigences.

Les tests vérifient les règles à ces différents niveaux. En cas de contradiction, identifier les références et les composants concernés, expliquer les conséquences et soumettre les décisions nécessaires à arbitrage. Une évolution de la charte ou des contrats est explicite, argumentée, documentée et validée avant d’être appliquée.

## Scénarios de référence

| Situation | Comportement attendu |
| --- | --- |
| Plugin conforme nouvellement installé | Contrôles réussis, ajout au registre des plugins installés et statut initial dévalidé. |
| Plugin inchangé | Entrée reconstruite sans nouvelle conséquence liée à sa version. |
| Hausse mineure ou corrective dans la même version majeure | Avertissement et vérification à effectuer. Un jeu déjà vérifié reste lançable si les autres conditions sont satisfaites. |
| Changement de version majeure, retour à une version antérieure ou ancienne version libre non comparable | Jeu conservé et lancement bloqué jusqu’à une vérification réussie. |
| Plugin volontairement retiré | Entrée technique supprimée et lancement des jeux concernés bloqué. Leurs données et références persistent. |
| Fichier obligatoire absent, JSON contractuel invalide ou point d’entrée obligatoire inexécutable | Anomalie journalisée et démarrage refusé. |
| Plusieurs plugins non conformes | Bilan de toutes les anomalies détectables et des contrôles empêchés, puis refus de mise en service. |
| Échec de la reconstruction du registre | Transaction annulée et démarrage refusé. |
| Algorithme métier inefficace | Aucun rejet automatique pour ce seul motif. |
| Boutons propres au plugin ou écart à la charte graphique | Autorisé sous réserve des exigences techniques et de sécurité. |
| Métronome ou compteurs internes en millisecondes | Autorisés dans le respect de l’autorité temporelle du moteur. |
| Compteur interne remplaçant le chronomètre officiel | Non-conformité architecturale. |
| Panneau de résultats déclaré comme affichage simple | Erreur du plugin. Le moteur applique la nature déclarée. |
| Défaillance graphique non critique pendant une session | Poursuite de ce qui reste utilisable et signalement selon les contrats. |
| Modification d’un contrat envisagée pour faciliter l’implémentation | Contradiction ou besoin signalé et décision soumise à arbitrage. |
