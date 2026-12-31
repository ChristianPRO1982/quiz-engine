# Demander un recalcul

Statut : en cours de définition.

## Échange

Le moteur orchestre le recalcul et fournit au plugin concerné les données autorisées, dont l’historique des tentatives encore disponible si le calcul le requiert, ainsi que les résultats et paramètres nécessaires. Le moteur actualise les totaux à partir des résultats d’étape retenus. Le plugin applique ses propres règles et renvoie ses résultats. Les données nécessaires dépendent de l’activité et restent à préciser pour chaque plugin. Une [étape sautée](engine-plugin_finalize.md#saut-détape) reste exclue des résultats de la session.

Après un bannissement, les données de participation du joueur sont supprimées immédiatement. Les résultats et statistiques affectés doivent pouvoir être recalculés sans elles. Un total agrégé ne suffit pas nécessairement à ce calcul.

Un seul recalcul peut être exécuté à la fois pour une session. Un bannissement pendant un recalcul ou un échec remet l’indicateur de recalcul en attente. Un bannissement pendant le calcul empêche la publication de ce calcul et ne déclenche pas automatiquement un nouveau calcul à sa fin. Les moments de déclenchement sont décrits dans le [cadrage](CADRAGE_ECHANGES.md#recalcul-après-bannissement).

## Erreurs et conservation

En cas d’échec ou d’indisponibilité du plugin, les résultats disponibles restent affichés avec une erreur et la session peut continuer ou se terminer. L’animateur dispose d’une commande de relance. Toutes les actions de recalcul sont journalisées. L’historique enregistre notamment la date et l’heure de chaque demande ainsi que son résultat, y compris les échecs. Il indique aussi qui a demandé le recalcul si la session n’est pas anonyme. Un recalcul réussi remplace les résultats précédents et efface l’indication d’erreur. Les participants ayant accès aux résultats voient les résultats corrigés ainsi que les données disponibles et l’historique des actions de ce type en lecture seule, selon les permissions et règles de conservation de la session.

Après clôture, l’animateur peut relancer le recalcul autant de fois qu’il le souhaite si les éléments nécessaires existent encore et si les règles de conservation l’autorisent. Les participants ne peuvent pas relancer de recalcul. Les calculs sont normalement déterministes pour des entrées et un code de plugin identiques. Les données ne sont pas conservées plus longtemps à cette fin. Si des données nécessaires ont été supprimées, le moteur indique à l’animateur que le recalcul est impossible. Le code du plugin peut avoir changé depuis le calcul initial, ce qui peut modifier le résultat.

Les entrées exactes, la publication après clôture, les permissions de relance et les garanties de synchronisation restent à définir.
