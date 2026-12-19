# Transmettre des données et résultats

Statut : en cours de définition.

## Échange

Le plugin confie au moteur des données universelles, des résultats ou du contenu opaque produits par son activité. Le moteur gère leur accès, leur distribution, leur conservation et leur effacement selon les règles de la session. Une donnée individuelle est rattachée à la participation concernée pour permettre sa suppression sans interpréter le contenu opaque.

Le plugin choisit quand transmettre ses résultats, y compris éventuellement lorsqu’il signale la fin de son étape. Les notes et scores destinés aux totaux et à l’historique sont des données comprises par le moteur. Le moteur a déjà enregistré l’action, la réponse et le temps associé. La famille définit si le plugin est autorisé à produire une note ou un score. La famille lecture ne permet ni note ni score. Si un plugin transmet une note ou un score interdit par sa famille, le moteur refuse ces données et journalise l’anomalie. Elle reste invisible pour l’animateur et les joueurs. Le développeur du plugin respecte les règles de sa famille. Le plugin calcule les notes et scores autorisés de son activité. Lorsque le jeu impose « note seule obligatoire », le moteur refuse les scores transmis par les plugins. Pour un résultat noté, il transmet une note obtenue entière et un maximum entier. Le moteur additionne séparément les notes obtenues et les maximums, sans plafonner le total. Un maximum nul est possible : `0/0` peut représenter une activité sans note et `1/0` un bonus. Le score et la valeur utilisée pour son calcul lié au temps sont entiers ; leur calcul relève du plugin.

Les données de plusieurs participations peuvent alimenter des statistiques globales selon les permissions. Le calcul métier de l’activité reste sous la responsabilité du plugin.

## À préciser

Les structures des données universelles, les métadonnées des contenus opaques, l’agrégation des scores, les confirmations et les erreurs restent à définir. Le moteur ne doit pas dépendre de l’interprétation du contenu opaque pour appliquer les règles de gestion.
