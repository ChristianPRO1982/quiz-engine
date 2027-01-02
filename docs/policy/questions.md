# Questions ouvertes avant publication

- Quelles bases légales retenir pour la gestion des comptes, la sécurité, le partage des jeux, les demandes relatives aux droits et chaque type d’e-mail ?
- Nginx et Traefik enregistrent-ils des journaux ? Si oui, quelles données contiennent-ils, qui peut y accéder et combien de temps sont-ils conservés ?
- Où les sauvegardes OneDrive sont-elles effectivement stockées ? Des transferts hors de l’Espace économique européen sont-ils possibles, et sous quelles garanties ?
- Quelles données seront transmises à Brevo, et quelles conditions de traitement et de transfert s’appliqueront ?
- Quelles données Shields.io reçoit-il lors du chargement du badge, et quelle politique de confidentialité faut-il indiquer ?
- Quels cookies et éléments de stockage local nécessitent un consentement, compte tenu de leur usage réel ? Quelle est la durée de conservation effective de chaque préférence locale ?
- Quelles sont les règles de conservation et de suppression des comptes gérés par un système d’identité externe, ainsi que des données qui restent dans Quiz Engine ?
- Quels journaux d’infrastructure et applicatifs liés aux blocages et interventions de modération sont activés, quelles données contiennent-ils et combien de temps sont-ils conservés ?
- Quelles informations exactes faut-il conserver dans la trace réduite d’une demande d’effacement pour permettre son suivi tout en limitant l’identification ?
- Quelles coordonnées et quelle autorité de contrôle faut-il afficher pour chaque installation, notamment si elle ne relève pas de la CNIL ?

## Éléments vérifiés dans le code

- Les mots de passe et réponses secrètes sont hachés et vérifiés avec Argon2id ([accounts.py](../../quiz_engine/preparation/accounts.py)).
- Les modérateurs peuvent consulter l’adresse e-mail dans la file de récupération ([api.py](../../quiz_engine/preparation/api.py)).
- Les traces de modération comprennent les identifiants du compte et du modérateur, la date et l’attribution éventuelle d’un mot de passe provisoire. Elles expirent après trois mois ; les compteurs et dates de blocage sont conservés dans les identifiants du compte ([models.py](../../quiz_engine/preparation/models.py), [account_maintenance.py](../../quiz_engine/preparation/account_maintenance.py)). Les journaux d’infrastructure restent à vérifier.
- La présence et le lieu des sauvegardes ainsi que les prestataires d’e-mail dépendent de l’installation ; aucune intégration d’envoi ou de sauvegarde distante n’est fournie par le code actuel.

## Évolutions discutées, non implémentées

- Suppression des comptes autonomes inactifs : 62 jours par défaut, configurables, à partir de la dernière activité retenue ; avertissement et possibilité de transférer les jeux, ainsi que badge de suppression prochaine d’un jeu.
- Demandes d’effacement dans l’interface et traitement par les modérateurs habilités : 32 jours par défaut pour les données complètes d’une demande clôturée, puis 32 jours pour une trace réduite, avec deux paramètres distincts.
- Journalisation des suppressions et corrections à rejouer après restauration ; sauvegardes distantes chiffrées et orchestration par n8n.
- Résultats de session et liens individuels : sans conservation, 12 heures par défaut ; avec conservation, six mois calendaires par défaut, configurables dans `config.ini`. Le délai serait remis à zéro au lancement, à chaque changement d’étape et au panneau de fin.
- Filtre configurable des pseudonymes offensants et signalement, nouveaux panneaux d’information et de consentement.

Ces points relèvent de travaux futurs et ne décrivent pas des fonctionnalités disponibles. Leur mise en œuvre et leurs conditions restent à préciser.
