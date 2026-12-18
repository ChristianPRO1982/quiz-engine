# Demander un recalcul

Statut : en cours de définition.

## Échange

Le moteur orchestre le recalcul et fournit au plugin concerné les données autorisées, les résultats et paramètres nécessaires à son calcul. Le plugin applique ses propres règles et renvoie ses résultats. Les données nécessaires dépendent de l’activité et restent à préciser pour chaque plugin.

Après un bannissement, les données de participation du joueur sont supprimées immédiatement. Les résultats et statistiques affectés doivent pouvoir être recalculés sans elles. Un total agrégé ne suffit pas nécessairement à ce calcul.

Un seul recalcul peut être exécuté à la fois pour une session. Un bannissement pendant un recalcul ou un échec remet l’indicateur de recalcul en attente. Un bannissement pendant le calcul empêche la publication de ce calcul et ne déclenche pas automatiquement un nouveau calcul à sa fin. Les moments de déclenchement sont décrits dans le [cadrage](CADRAGE_ECHANGES.md#recalcul-après-bannissement).

## Erreurs et conservation

En cas d’échec ou d’indisponibilité du plugin, les résultats disponibles restent affichés avec une erreur et la session peut continuer ou se terminer. L’animateur dispose d’une commande de relance. Un recalcul réussi remplace les résultats précédents et efface l’indication d’erreur.

Une relance après clôture reste possible si les éléments nécessaires existent encore et si les règles de conservation l’autorisent. Les données ne sont pas conservées plus longtemps à cette fin. Le code du plugin peut avoir changé depuis le calcul initial, ce qui peut modifier le résultat.

Les entrées exactes, la publication après clôture, les permissions de relance et les garanties de synchronisation restent à définir.
