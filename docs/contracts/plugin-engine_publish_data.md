# Transmettre des données et résultats

Statut : en cours de définition.

## Échange

Le plugin confie au moteur des données universelles, des résultats ou du contenu opaque produits par son activité. Le moteur gère leur accès, leur distribution, leur conservation et leur effacement selon les règles de la session. Une donnée individuelle est rattachée à la participation concernée pour permettre sa suppression sans interpréter le contenu opaque.

Le plugin choisit quand transmettre ses résultats, y compris éventuellement lorsqu’il signale la fin de son étape. Les notes et scores destinés aux totaux et à l’historique sont des données comprises par le moteur. Le moteur a déjà enregistré l’action, la réponse et le temps associé. La famille définit si le plugin est autorisé à produire une note ou un score. La famille lecture ne permet ni note ni score. Si un plugin transmet une note ou un score interdit par sa famille, le moteur refuse ces données et journalise l’anomalie. Elle reste invisible pour l’animateur et les joueurs. Le développeur du plugin respecte les règles de sa famille. Le plugin calcule les notes et scores autorisés de son activité. Lorsque le jeu impose « note seule obligatoire », le moteur refuse les scores transmis par les plugins. Pour un résultat noté, il transmet une note obtenue entière et un maximum entier. Le moteur additionne séparément les notes obtenues et les maximums, sans plafonner le total. Un maximum nul est possible : `0/0` peut représenter une activité sans note et `1/0` un bonus. Le score et la valeur utilisée pour son calcul lié au temps sont entiers ; leur calcul relève du plugin.

Chaque note et chaque score transmis par le plugin sont rattachés à une participation et à une étape de session. Si le plugin transmet une nouvelle note ou un nouveau score pour la même participation et la même étape, la nouvelle valeur remplace la précédente. Le moteur met à jour le score général et la note générale lorsqu’il effectue le passage à l’étape suivante, que le plugin ait indiqué qu’il n’a plus de panneau ou que l’animateur ait confirmé un passage direct. Il prend en compte les résultats déjà reçus et enregistrés pour l’étape. Les totaux tiennent compte des valeurs retenues pour chaque étape afin de rester justes. Pendant une étape, le score général affiché comprend uniquement les scores des étapes déjà terminées. Les actions, les résultats et les informations nécessaires au recalcul sont tracés dans un journal complet afin de permettre le rejeu, dans les limites des données disponibles et des règles de conservation. Les éléments exacts de cette trace restent à définir.

Si des résultats transmis sont problématiques, le moteur conserve ceux qui sont valides et signale les problèmes, afin que la session continue autant que possible. Les règles propres aux données interdites par la famille du plugin continuent de s’appliquer. Le moteur confirme au plugin la prise en compte des résultats après leur enregistrement selon les règles de la session. En cas d’échec, il lui signale une erreur. La forme de la confirmation et les modalités de nouvelle tentative restent à définir.

Les données de plusieurs participations peuvent alimenter des statistiques globales selon les permissions. Le calcul métier de l’activité reste sous la responsabilité du plugin.

## À préciser

Les structures des données universelles, les métadonnées des contenus opaques, l’agrégation des scores, les confirmations et les erreurs restent à définir. Le moteur ne doit pas dépendre de l’interprétation du contenu opaque pour appliquer les règles de gestion.
