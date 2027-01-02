# Modèle de données de la refonte

Ce modèle conceptuel et relationnel décrit les données dont le moteur a besoin. Les noms de relations ci-dessous sont des propositions. Les types complets, les modèles SQLAlchemy et les migrations seront développés progressivement. Les règles métier restent définies dans la [vision](VISION.md), le [cadrage des échanges](contracts/CADRAGE_ECHANGES.md) et les [contrats](contracts/README.md).

## Existant examiné

| Source | Constat utile pour la refonte |
| --- | --- |
| cARThographie, DDL fourni pour `users.users` | L’UUID `id` est la clé primaire et la référence des appartenances. Le DDL fourni prévaut sur la copie de `db/users/sql.sql`. |
| cARThographie, DDL fourni pour `common` | `g_groups`, `g_group_user` et `g_group_user_ask_to_join` portent les groupes, les appartenances et les demandes d’adhésion. Le DDL fourni prévaut sur la copie de `db/common/sql.sql` pour ces trois tables. |

## Contrat des tables partagées

| Table | Colonnes et contraintes à respecter |
| --- | --- |
| `users.users` | `id` de type UUID est la clé primaire. `username`, `first_name`, `last_name` et `email` sont des `varchar` facultatifs. Le DDL ne déclare pas de contrainte d’unicité sur `username`. `enabled` et `email_verified` sont obligatoires, avec pour valeurs par défaut respectives `true` et `false`. `synced_at` et `last_login_at` sont des `timetz` facultatifs. Ils portent une heure avec décalage horaire, sans date. |
| `common.g_groups` | `group_id` est une clé primaire entière générée par identité. `name` est obligatoire et son unicité est imposée sur `lower(name)`. `info` et `secret_ciphertext` sont des textes facultatifs. `status` est obligatoire, vaut `open` par défaut et n’accepte que `open` ou `private`. Il est indexé. |
| `common.g_group_user` | Clé primaire composée de `group_id` et `member_id`. Les clés étrangères vers le groupe et l’utilisateur suppriment l’appartenance en cascade. `is_group_admin` et `am_access` sont des booléens obligatoires, indexés et initialisés à `false`. Après suppression d’une appartenance, le déclencheur appelle `common.delete_group_join_request_on_membership_delete()` pour nettoyer la demande d’adhésion correspondante. |
| `common.g_group_user_ask_to_join` | Clé primaire composée de `group_id` et `member_id`. La suppression du groupe ou de l’utilisateur efface la demande en cascade. Une demande ne constitue pas une appartenance. |

Quiz-engine lit les utilisateurs partagés par leur UUID et accepte l’absence de données de profil. Il utilise `is_group_admin` pour la gestion des membres. `am_access` reste propre à l’autre application et n’est pas utilisé pour accorder des droits dans quiz-engine.

## Identités, groupes et droits

Le mode autonome supprime les comptes restés bloqués pendant le délai `accounts.blocked_retention_days` de `config.ini` (62 jours par défaut), ainsi que leurs jeux et les sessions associées. Un tiers connaissant l’identifiant d’un compte peut provoquer son blocage par des tentatives incorrectes ; la modération doit surveiller les échéances.

Cette maintenance est réservée à l’installation autonome et exclut les comptes liés à une identité ou un utilisateur externe. En mode intégré, les règles de suppression des comptes sont du ressort du système externe ; leur intégration et les éventuelles conséquences sur les données propres à Quiz Engine restent à définir séparément.

Les limitations de tentatives retenues s’appliquent au compte. Aucune limitation distincte fondée sur l’adresse réseau n’est prévue.

Les compteurs de tentatives et les échéances des pauses temporaires sont persistés en base afin de continuer à s’appliquer après un redémarrage de l’application.

Le modèle métier se réfère à un identifiant interne de compte stable. Une référence d’identité externe est unique pour son fournisseur et son sujet. Le pseudo, le nom de connexion et l’adresse e-mail ne sont pas des clés de rapprochement. En autonome, les informations de profil et d’authentification restent séparées des relations métier. En intégré, le référentiel externe fait autorité sur le profil et `users.users` est consulté en lecture seule. La connexion d’un participant invité ne crée pas de compte.

| Utilisateurs | Groupes | Source des appartenances |
| --- | --- | --- |
| Locaux | Locaux | Relation locale entre le compte et le groupe. |
| Partagés | Locaux | Relation locale vers le compte métier relié à l’UUID partagé. |
| Partagés | Partagés | `common.g_group_user` désigne directement l’utilisateur de `users.users`. |

Le mode avec groupes partagés exige des comptes partagés. La configuration doit refuser la combinaison comptes locaux et groupes partagés, car les appartenances de `common.g_group_user` référencent directement `users.users`.

| Relation proposée | Clés et liens |
| --- | --- |
| `account`, `account_identity` | Identifiant métier interne. Une référence externe est unique par couple fournisseur et sujet. |
| `account_role` | Couple compte et rôle applicatif. Le rôle de modérateur est distinct des responsabilités dans un groupe et des rôles de session. |
| `group`, `group_membership` | En mode local, les structures reprennent le modèle des groupes et des appartenances de cARThographie dans le schéma de quiz-engine. En mode partagé, le moteur utilise les groupes et appartenances de `common`. |
| `game_contributor` | Couple jeu et compte, avec une permission de lecture seule ou de modification applicable aux jeux individuels. |
| `game_group_grant` | Couple jeu et groupe, avec une permission de lecture seule ou de modification applicable aux jeux collectifs. La suppression d’un groupe supprime les droits qui lui ont été accordés. L’octroi d’un droit laisse la propriété du jeu à son titulaire. |

Le modèle et le fonctionnement des groupes en mode autonome prennent pour référence les structures et règles de cARThographie, notamment les groupes, les appartenances et les demandes d’adhésion. Le champ `is_group_admin` est porté par chaque appartenance. Plusieurs appartenances d’un même groupe peuvent le porter. Les responsables du groupe gèrent ses membres et administrent les jeux du groupe propriétaire selon la [vision](VISION.md#propriété-et-modification-des-jeux). Les appartenances et les droits sur les jeux ne donnent pas accès aux résultats. Le mode de stockage des identités et celui des groupes suivent la [stack technique](STACK_TECHNIQUE.md#contraintes-de-la-base-et-des-identités-pour-la-refonte). Les identités externes temporairement indisponibles restent distinctes des comptes effectivement supprimés.

## Préparation et catalogue des plugins

| Relation proposée | Clés et liens |
| --- | --- |
| Registre technique des plugins | Ensemble des plugins réellement installés, avec leurs identifiants, versions et métadonnées courantes. La découverte dans le déploiement fait autorité sur cet ensemble. |
| Références persistantes des plugins | Identité stable, dernière version connue et décision de modération. Elles restent accessibles aux étapes après le retrait d’un plugin. Le schéma actuel regroupe le registre et ces références dans `plugin_catalog`. |
| `game` | Un propriétaire obligatoire, personne ou groupe, et les paramètres universels du jeu. La confidentialité (`is_public`) et la validation éditoriale (`editorially_validated`) sont distinctes des partages et de l’état technique. Le transfert change le propriétaire. La suppression du compte ou du groupe propriétaire supprime ses jeux. |
| `game_transfer_request` | Au plus une demande en attente par jeu, sans échéance. Elle référence exactement une personne ou un groupe destinataire. La demande enregistre les partages dont la suppression a été confirmée par le propriétaire actuel. Une acceptation vérifie cette liste, supprime les partages concernés, remplace le propriétaire et efface la demande dans la même transaction. Une annulation ou la suppression du jeu ou du destinataire efface aussi la demande. |
| `game_edit_lock` | Au plus un verrou de modification actif par jeu, avec son détenteur et les informations nécessaires au calcul de son expiration après inactivité. |
| `game_stage` | Une étape appartient à un jeu. Sa position est unique dans ce jeu. Elle référence un plugin et porte sa configuration spécifique en JSONB ainsi que son état et sa version de vérification. |

Un jeu peut avoir plusieurs étapes du même plugin. Le moteur gère l’ordre, les paramètres canoniques, les droits et l’état de vérification. Le plugin valide la signification de ses propres champs. Une mise à jour déclenche une nouvelle vérification selon le [contrat de configuration](contracts/engine-plugin_configure.md). La déclaration courante n’est pas recopiée dans chaque étape.

### Reconstruction du registre au démarrage

Après la découverte et le succès de tous les [contrôles obligatoires](contracts/engine-plugin_identify.md#contrôles-au-démarrage), le moteur reconstruit le registre technique et applique la compatibilité des jeux dans une transaction PostgreSQL unique.

1. Relever les identifiants, les versions précédentes et les décisions de modération utiles à la reconstruction et à la comparaison.
2. Supprimer l’ensemble des anciennes entrées du registre technique et insérer une entrée pour chaque plugin découvert et contrôlé, même si sa version est inchangée. Un ensemble découvert vide produit un registre technique vide. L’état initial d’un plugin nouvellement installé est dévalidé. Les décisions déjà enregistrées sont conservées.
3. Appliquer les [règles de compatibilité](contracts/engine-plugin_configure.md#compatibilité-après-un-changement-de-version). Les jeux, leurs étapes, leurs configurations et leurs références persistantes restent disponibles. Un plugin retiré est absent du registre technique et ses références permettent toujours de signaler les jeux bloqués.
4. Valider la transaction puis autoriser la mise en service. Si une opération échoue, annuler toutes les modifications, préserver l’état antérieur et journaliser le refus de démarrage.

La clé étrangère `game_stage.plugin_id` cible `plugin_catalog`, qui conserve les références persistantes, les versions et les décisions de modération. La table distincte `plugin_installation` constitue le registre technique reconstruit au démarrage.

### Migration des modes de jeu

La migration `20270101_11` remplace les deux anciens réglages de score et de visibilité par l’un des cinq modes de la vision. Le score affiché en direct devient « Jeu » ; le score affiché à la fin ou masqué par défaut devient « Jeu avec résultats à la fin ». La note affichée en direct ou à la fin devient respectivement « Interrogation » ou « Interrogation avec résultats à la fin ». La note masquée, la note obligatoire ou une interdiction d’affichage devient « Examen ». Les combinaisons anciennes sans équivalent exact sont donc converties et ne peuvent pas être reconstituées exactement lors d’un retour arrière. Les chronomètres déjà enregistrés restent inchangés.

## Sessions, participations et résultats

| Relation proposée | Clés et liens |
| --- | --- |
| `session`, `session_stage` | Une session issue d’un jeu sauvegardé référence ce jeu, porte les paramètres de lancement, son animateur et son état. Ses étapes ordonnées contiennent la copie figée des configurations et les références des plugins. Une modification du jeu n’altère pas la copie. La suppression du jeu supprime ses sessions. |
| `panel_run` | Occurrence d’un panneau dans une étape de session. Ouverture, fermeture, motif de transition et informations de chronométrage utiles à la reprise et au journal. Le moteur suit aussi la section courante si le parcours en comporte. |
| `participation`, `participation_absence` | Une participation appartient à une session et peut être liée à un compte. Plusieurs participations d’un même compte dans une session restent possibles. Les absences connues et les éléments de reprise sont distincts du compte et de la connexion réseau. |
| `answer_attempt` | Une ligne par tentative admissible enregistrée, y compris les modifications. Elle référence la participation et l’occurrence du panneau dans la même étape de session. Le moteur enregistre l’identifiant de déduplication, l’ordre, le temps de réception serveur, le temps retenu si applicable et le contenu du plugin en JSONB. Les tentatives alimentent la résolution et le rejeu autorisé. Le modèle ne dérive aucune réponse finale. |
| `step_contest` | Au plus une contestation active par couple étape de session et participation. La contestation est rétractable depuis les panneaux autorisés. |
| `provisional_stage_result`, `stage_result` | La dernière liste provisoire est conservée pour la reprise et remplace intégralement la précédente. Les résultats applicables sont uniques par couple étape et participation. Les résultats d’une exécution remplacée par une relance restent identifiables dans le journal, hors des totaux. La représentation des exécutions et de l’état de validation des résultats reste à définir. Note obtenue, maximum et score sont des entiers. L’absence de résultat est distincte de zéro. |
| `session_event`, `recalculation_request` | Journal des événements nécessaires au suivi et à la reprise, et journal des demandes de recalcul. Les événements individuels peuvent être rattachés à leur participation et à leur panneau pour la reprise et l’effacement ciblé. Le moteur conserve de quoi reprendre le flux après le rejeu, sans état graphique de plugin. La représentation des repères de reprise et le lien entre le journal et les tentatives restent à définir. |
| `plugin_payload` | Contenu opaque en JSONB, rattaché à sa session, à son étape et, le cas échéant, à sa participation. Les liaisons facultatives entre étapes sont isolées par session. |

Après résolution, l’entrée dans le panneau de fin désigné par le plugin fixe les résultats validés et actualise les totaux des étapes validées, indépendamment de leur affichage. Un [saut d’étape](contracts/engine-plugin_finalize.md#saut-détape) écarte ses résultats, laisse une trace dans le journal et exclut l’étape du recalcul. Les totaux peuvent être recalculés à partir des valeurs finalisées. Les mises à jour d’une étape de session et de ses résultats doivent être cohérentes lors d’une reprise ou d’une nouvelle tentative de traitement. Les formats du rendu et le mécanisme de désignation du worker restent ouverts.

## Conservation et intégrité

- Prévoir des clés étrangères et des contraintes qui empêchent de rattacher une participation, une tentative, une contestation ou un résultat à un panneau d’une autre session.
- Prévoir la recherche des étapes par jeu et ordre, des tentatives par étape et panneau dans l’ordre de réception, des résultats par participation et des données arrivant à expiration.
- Traiter le bannissement, la clôture et l’expiration selon la [vision](VISION.md#choisir-lusage-des-données-du-jeu) et les [contrats](contracts/CADRAGE_ECHANGES.md#recalcul-après-bannissement). L’effacement doit couvrir aussi les références présentes dans les journaux et les correspondances d’identité. Pour une contestation soumise à l’anonymisation, supprimer le signal individuel, puis recalculer l’indicateur de l’étape à partir des contestations restantes.
- Enregistrer les décisions individuelles nécessaires pour la conservation et l’association à l’identité, avec leur périmètre et leur état. Le refus n’interdit pas de jouer. Les données de participation sans conservation sont effacées à la clôture, même si un état générique de fin de session subsiste.

### Suppression en cascade

La suppression d’un compte ou d’un groupe supprime les jeux qu’il possède. Pour les jeux dont le groupe bénéficie seulement de droits, la suppression du groupe révoque ces droits. La suppression d’un jeu entraîne celle de ses étapes de jeu, de ses droits de contribution et de groupe et de toutes ses sessions. La suppression d’une session entraîne celle de ses étapes, des occurrences de panneaux, des participations, des tentatives, des absences, des contestations, des notes et scores provisoires et finalisés, des contenus du plugin et des journaux liés, même si les résultats étaient encore dans leur période de conservation.

## Choix techniques à préciser lors de l’implémentation

La configuration exacte des clés et des migrations, la manière de traiter une suppression de compte propagée depuis le référentiel externe, les formats des données de reprise et la coordination entre workers seront précisés avec le moteur. Avant de figer les migrations, vérifier les trois modes pris en charge, le refus des comptes locaux avec groupes partagés, les suppressions et cascades, l’absence d’écriture dans `users.users` et le fonctionnement avec un nom de schéma personnalisé.

## Première migration de préparation

La refonte utilise le schéma PostgreSQL `qe` par défaut et y tient son historique Alembic. PostgreSQL est administré en externe, y compris en autonome. Renseigner les paramètres `DB_SCHEME`, `DB_USER`, `DB_NAME`, `DB_HOST` et `DB_PORT` dans `.env`. Le mot de passe est lu dans le fichier désigné par `DB_PASSWORD_FILE` ou `DB_PASSWORD_FILE_HOST`. Docker Compose monte ce dernier comme secret. Le schéma et les modes `local` ou `shared` sont définis dans [config.ini](../config.ini). Depuis la racine du dépôt, après `uv sync --locked`, charger les variables de `.env` dans le shell puis exécuter :

```sh
uv run alembic upgrade head
```

Pour lire le SQL avant de l’appliquer, utiliser `uv run alembic upgrade head --sql`. Pour utiliser un autre fichier de configuration, ajouter `-x config=chemin/config.ini` avant `upgrade`. Aucune reprise de données historiques n’est prévue.

Le schéma dédié doit être créé par l’administrateur PostgreSQL avant la migration. Le rôle de migration doit disposer des droits `USAGE` et `CREATE` sur ce schéma. En mode partagé, les tables de référence doivent exister et le rôle doit pouvoir référencer `users.users(id)` et, pour les groupes partagés, `common.g_groups(group_id)`. Les clés étrangères propagent la suppression d’un utilisateur partagé à son compte métier et aux jeux qu’il possède. La suppression d’un groupe est propagée aux jeux qu’il possède et aux droits qui lui ont été accordés. Les modifications de mode sur un schéma installé nécessitent une migration explicite des données.

La configuration d’une étape est stockée en JSONB par identifiant de champ, y compris les valeurs canoniques échangées sous `values`. La version de sa configuration et la version de sa dernière vérification sont enregistrées séparément.

Les tests d’intégration se lancent avec `uv run pytest tests/test_preparation_database.py`. Fournir `QUIZ_PREPARATION_TEST_DATABASE_URL` pour une base dédiée dans laquelle le rôle de test peut créer les schémas temporaires, y compris `users`, `common` et `qe`.

## Migration du catalogue des jeux

La révision `20261223_06` impose un propriétaire unique par jeu. `game.owner_id` référence un compte et `game.owner_group_id` référence un groupe, dans le schéma dédié ou dans `common` selon le mode de stockage des groupes. La suppression du propriétaire entraîne celle du jeu et de ses données liées.

Les jeux existants conservent leur propriétaire et leurs droits. Ils sont initialisés en privé et à zéro like. La colonne `is_public` utilise une valeur privée en base pour les écritures qui omettent ce champ. Le choix public proposé à la création sera transmis explicitement par l’application.

La table `game_favorite` associe un compte à un jeu. Un retrait de droit conserve le favori en base. La suppression du compte ou du jeu efface l’association. Le compteur `like_count` reste positif ou nul. Le recueil des likes sera intégré au moteur de session.

Le retour à la révision précédente exige de réattribuer les jeux appartenant à des groupes à des comptes. Il supprime la visibilité enregistrée, les favoris et les compteurs de likes.

## Migration de la validation éditoriale et des partages

La révision `20261224_07` initialise les jeux existants en « non validé » et attribue le niveau « modification » aux partages individuels existants. Elle conserve tous les jeux, leurs propriétaires, leur confidentialité et les lignes de partage. Les partages historiques incompatibles avec le type de propriétaire sont conservés et affichés comme inactifs aux personnes qui peuvent les gérer. Ils peuvent être retirés. Vérifier les partages avant un changement de type de propriétaire évite de réactiver un ancien partage par le seul effet du transfert.

Le retour à la révision précédente perd l’état de validation éditoriale et les demandes de transfert en attente. Il supprime les partages individuels en lecture seule, car l’ancien schéma leur donnerait un droit de modification.

La révision `20261224_08` ajoute la liste des partages dont la suppression est prévue à l’acceptation. Les demandes antérieures ont une liste vide. Si des partages devraient désormais être supprimés, ces demandes doivent être annulées et renouvelées.
