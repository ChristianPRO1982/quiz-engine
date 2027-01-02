# Cookies et politique de confidentialité

**Dernière mise à jour :** {{ privacy_updated_at }}

Cette page explique quelles données personnelles sont utilisées par
{{ site_name }}, pourquoi elles le sont, combien de temps elles sont
conservées et quels sont vos droits.

{{ site_name }} utilise Quiz Engine, une application permettant notamment
de créer, préparer et partager des jeux composés d’étapes.

Les informations de cette page concernent le fonctionnement actuellement
proposé par ce site. Les fonctionnalités de sessions en direct sont encore
en développement.

## 1. Responsable du traitement

Le responsable du traitement des données personnelles pour ce site est :

**{{ privacy_controller_name }}**

Pour toute question concernant vos données personnelles ou pour exercer vos
droits, vous pouvez écrire à :

**{{ privacy_contact_email | email_link }}**

Cette adresse est accessible aux personnes disposant d’un compte comme
à celles qui n’en disposent pas.

[À COMPLÉTER SI APPLICABLE : coordonnées du délégué à la protection des
données.]

## 2. Données utilisées

### 2.1. Données du compte

Lors de la création et de l’utilisation de votre compte, le site utilise
notamment :

- votre pseudonyme unique, qui sert également d’identifiant ;
- votre adresse e-mail, facultative et unique lorsqu’elle est renseignée ;
- votre nom et votre prénom ;
- votre choix de nom affiché : pseudonyme, nom puis prénom, prénom puis nom
  ou prénom ;
- les informations nécessaires à votre authentification, dont votre mot
  de passe et votre réponse secrète sous forme de condensats Argon2id ;
- les informations nécessaires à la gestion et à la sécurité de votre compte.

Vous pouvez modifier les informations de votre compte depuis votre espace
personnel, sous réserve des règles de validation et d’unicité applicables.

Votre pseudonyme et le nom correspondant à votre choix d’affichage peuvent
être visibles par d’autres utilisateurs. Votre adresse e-mail n’est pas
affichée aux autres utilisateurs ordinaires.

### 2.2. Jeux et contenus

Lorsque vous créez, modifiez ou partagez un jeu, le site conserve les
informations nécessaires à son fonctionnement, notamment :

- le contenu et les paramètres du jeu ;
- ses étapes et les données associées ;
- son propriétaire et les droits de partage ou de modification.

La visibilité est choisie lors de la création du jeu et dépend aussi des
droits liés au groupe propriétaire. Les jeux accessibles publiquement peuvent
être consultés par toute personne qui visite le site, même sans compte.

**Attention : les champs libres d’un jeu peuvent contenir des données
personnelles.** Par exemple, une personne peut y écrire un nom, une adresse
e-mail ou un numéro de téléphone. Avant d’ajouter ces informations ou de les
demander à d’autres personnes, vérifiez qu’elles sont nécessaires et que les
personnes concernées sont correctement informées.

Les personnes qui créent et partagent des jeux doivent tenir compte des
paramètres de visibilité choisis. Ne placez pas d’informations personnelles
dans un jeu public si vous ne souhaitez pas qu’elles soient visibles de tous.

### 2.3. Données techniques

Le site utilise des informations techniques nécessaires à son fonctionnement
et à sa sécurité, notamment pour l’authentification et la gestion des comptes.

Informations sur les journaux techniques : **{{ technical_logs_information }}**.

## 3. Pourquoi utilisons-nous ces données ?

Les données sont utilisées pour les besoins du site, notamment pour :

- créer et gérer votre compte ;
- vous permettre de vous connecter et de retrouver l’accès à votre compte ;
- enregistrer vos préférences et votre choix d’affichage ;
- créer, enregistrer, consulter et partager des jeux ;
- gérer les droits d’accès et de modification ;
- protéger le site et les comptes, notamment contre les tentatives de
  connexion incorrectes ;
- répondre à vos demandes et communiquer avec vous au sujet du service ;
- vous informer, si nécessaire, d’un incident de sécurité ou d’un changement
  important concernant le site.

[À COMPLÉTER SELON LES FONCTIONNALITÉS RÉELLEMENT DISPONIBLES : autres
communications par e-mail, notamment relances d’inactivité.]

### Bases légales

Les bases légales applicables à cette installation sont indiquées ci-dessous :

- gestion du compte et fourniture des fonctions demandées :
  **{{ legal_basis_account }}** ;
- sécurité du site et prévention des abus :
  **{{ legal_basis_security }}** ;
- traitement des demandes relatives aux droits des personnes :
  **{{ legal_basis_rights }}** ;
- communications par e-mail :
  **{{ legal_basis_email }}** ;
- autres usages propres à cette installation :
  **{{ legal_basis_other }}**.

## 4. Ce que nous ne faisons pas

Quiz Engine ne propose pas de fonction de vente des données personnelles
ou de transmission à des fins publicitaires.

Quiz Engine ne propose pas de fonction de suivi publicitaire, de profilage
commercial ou de recommandation personnalisée de jeux.

Quiz Engine ne propose pas de fonction d’entraînement ou d’alimentation
d’une intelligence artificielle avec les données des utilisateurs.

Ces engagements ne font pas obstacle aux opérations techniques automatisées
nécessaires au fonctionnement et à la sécurité du site, par exemple la
vérification d’une connexion ou l’application des règles de blocage et de
suppression des comptes.

## 5. Qui peut accéder aux données ?

Selon leurs fonctions et leurs habilitations, les données peuvent être
accessibles :

- à vous-même, pour les informations de votre compte ;
- aux autres visiteurs ou utilisateurs, pour les informations que vous
  rendez visibles et les contenus des jeux auxquels ils ont accès ;
- aux personnes chargées de l’administration technique du site, dans la
  mesure nécessaire à leurs interventions ;
- aux prestataires techniques qui interviennent pour le fonctionnement du
  site, selon leurs prestations et les conditions applicables.

Dans le cadre d’une demande de récupération de compte, les modérateurs
peuvent consulter l’adresse e-mail renseignée afin de contacter la personne.

### Hébergement et prestataires

Le site est hébergé par **{{ hosting_provider }}**,
à **{{ hosting_location }}**.

{% if backup_enabled %}
Les sauvegardes sont conservées auprès de **{{ backup_provider }}**,
à **{{ backup_location }}**.

[À VÉRIFIER : localisation effective, éventuels transferts hors de l’Espace
économique européen et garanties applicables.]
{% endif %}

{% if email_provider_enabled %}
L’installation déclare utiliser **{{ email_provider }}** pour certains e-mails
envoyés en dehors de Quiz Engine. L’application n’envoie pas encore d’e-mails
automatiquement.

[À COMPLÉTER : catégories de données transmises, rôle du prestataire,
localisation et éventuels transferts hors de l’Espace économique européen.]
{% endif %}

[À COMPLÉTER : autres prestataires réellement utilisés et, le cas échéant,
garanties applicables aux transferts hors de l’Espace économique européen.]

## 6. Durées de conservation

### Compte

Les données de votre compte sont conservées pendant la durée nécessaire à
l’utilisation et à la gestion du service, sous réserve des règles de
suppression décrites ci-dessous et des éventuelles obligations applicables.

[À COMPLÉTER : durée ou critères de conservation applicables aux comptes
gérés par un système d’identité externe et aux données conservées par
Quiz Engine.]

### Jeux

Les jeux n’ont pas de date d’expiration propre. Ils peuvent être supprimés
par leur propriétaire ou à la suite de la suppression du compte ou du groupe
qui en est propriétaire.

La suppression d’un jeu entraîne celle des données associées selon le
fonctionnement effectivement mis en place.

### Journaux techniques

Informations sur les journaux techniques : **{{ technical_logs_information }}**.

{% if backup_enabled %}
### Sauvegardes

Les sauvegardes sont conservées pendant
**{{ backup_retention_duration }}**.

Lorsqu’une donnée est supprimée du site, elle peut rester présente dans une
sauvegarde jusqu’à l’expiration de celle-ci.

[À COMPLÉTER APRÈS MISE EN PLACE : procédure applicable en cas de restauration
d’une sauvegarde, notamment pour les suppressions intervenues depuis sa
création.]
{% endif %}

## 7. Suppression de votre compte

Vous pouvez supprimer votre compte depuis votre espace personnel.

La suppression du compte entraîne celle des jeux dont vous êtes propriétaire
et des données associées. Cela concerne également les jeux que vous avez
partagés avec d’autres personnes.

Ces jeux peuvent contenir des informations concernant d’autres utilisateurs.
Avant de supprimer votre compte, vérifiez les conséquences de cette
suppression pour les personnes avec lesquelles vous travaillez.

La suppression du compte ne permet pas nécessairement d’identifier
automatiquement toutes les données personnelles qui auraient été saisies dans
des champs libres ailleurs sur le site. Pour demander l’examen de données
qui vous concernent, vous pouvez contacter
**{{ privacy_contact_email | email_link }}**.

{% if standalone_mode %}
{% include 'standalone.md' %}
{% endif %}

## 8. Cookies et stockage local

Un cookie est une information enregistrée par votre navigateur. Le stockage
local du navigateur permet également au site de conserver certaines
préférences sur votre appareil.

### Cookies utilisés

| Nom | Rôle | Durée |
| --- | --- | --- |
| `qe_access` | Permet de maintenir votre connexion au site. | Jusqu’à 12 heures. |
| `qe_language` | Mémorise votre choix de langue. | Un an. |

### Stockage local du navigateur

Le site utilise le stockage local pour mémoriser :

- le thème choisi (`qe-theme`) ;
- l’ordre de tri du catalogue (`qe-catalog-sort`) ;
- l’activation ou non de la sauvegarde automatique lors de la préparation
  d’un jeu (`qe-autosave`).

Vous pouvez supprimer ces données depuis les paramètres de votre navigateur,
en effaçant les données associées à ce site. Cela peut réinitialiser vos
préférences et vous déconnecter.

[À VÉRIFIER : conditions d’exemption de consentement et durée effective de
chaque élément de stockage local.]

## 9. Services et liens externes

### Badge de version Shields.io

Le site affiche un badge de version dont l’image est chargée depuis
**Shields.io**. Lorsque la page contenant ce badge est affichée, votre
navigateur se connecte à ce service pour obtenir l’image.

[À COMPLÉTER APRÈS VÉRIFICATION : informations applicables au traitement de
la requête par Shields.io et lien vers sa politique de confidentialité.]

### Liens vers d’autres sites

Le site peut contenir des liens vers **GitHub** et, selon la configuration,
vers **cARThographie**.

Lorsque vous suivez un lien externe, vous quittez le présent site. Le site
visité applique ses propres règles en matière de données personnelles et de
cookies.

## 10. Vos droits

Dans les conditions prévues par la réglementation applicable, vous pouvez
notamment demander :

- l’accès aux données personnelles qui vous concernent ;
- leur rectification si elles sont inexactes ou incomplètes ;
- leur effacement ;
- la limitation de certains traitements ;
- vous opposer à certains traitements ;
- la portabilité de vos données lorsque ce droit s’applique.

Lorsque le traitement repose sur votre consentement, vous pouvez le retirer
à tout moment. Ce retrait ne remet pas en cause les traitements effectués
avant celui-ci.

Pour exercer vos droits, contactez :

**{{ privacy_contact_email | email_link }}**

Une réponse vous sera apportée dans les délais applicables. En principe,
le responsable répond dans un délai d’un mois ; ce délai peut être prolongé
dans les conditions prévues par la réglementation.

Si vous estimez, après avoir contacté le responsable, que vos droits ne sont
pas respectés, vous pouvez adresser une réclamation à l’autorité de contrôle
compétente :

**{{ privacy_supervisory_authority_name }}**  
{{ privacy_supervisory_authority_url | external_link }}

[Pour une installation relevant de la CNIL :
Commission nationale de l’informatique et des libertés —
<https://www.cnil.fr/fr/adresser-une-plainte>]

## 11. Évolution de cette politique

Cette page peut être mise à jour pour refléter les changements du site,
de ses fonctionnalités ou des traitements de données.

La date de dernière mise à jour figure en haut de cette page.