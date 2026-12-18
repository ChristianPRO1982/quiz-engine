# Transmettre des données et résultats

Statut : en cours de définition.

## Échange

Le plugin confie au moteur des données universelles, des résultats ou du contenu opaque produits par son activité. Le moteur gère leur accès, leur distribution, leur conservation et leur effacement selon les règles de la session. Une donnée individuelle est rattachée à la participation concernée pour permettre sa suppression sans interpréter le contenu opaque.

Le plugin calcule les notes et scores de son activité. Pour un résultat noté, il transmet une note obtenue entière et un maximum entier. Le moteur additionne séparément les notes obtenues et les maximums, sans plafonner le total. Un maximum nul est possible : `0/0` peut représenter une activité sans note et `1/0` un bonus. Le score et la valeur utilisée pour son calcul lié au temps sont entiers ; leur calcul relève du plugin.

Les données de plusieurs participations peuvent alimenter des statistiques globales selon les permissions. Le calcul métier de l’activité reste sous la responsabilité du plugin.

## À préciser

Les structures des données universelles, les métadonnées des contenus opaques, l’agrégation des scores, les confirmations et les erreurs restent à définir. Le moteur ne doit pas dépendre de l’interprétation du contenu opaque pour appliquer les règles de gestion.
