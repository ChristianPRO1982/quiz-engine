# Cookies and privacy policy

**Last updated:** {{ privacy_updated_at }}

This page explains what personal data {{ site_name }} uses, why, how long it
is retained and what your rights are. This site uses Quiz Engine to create,
prepare and share games made up of stages. It describes the features currently
available; live sessions are still under development.

## 1. Data controller

The data controller for this site is **{{ privacy_controller_name }}**.
For questions about your data or to exercise your rights, contact
**{{ privacy_contact_email | email_link }}**. This address is available to people both with
and without an account.

[TO COMPLETE IF APPLICABLE: contact details for the data protection officer.]

## 2. Data used

### 2.1. Account data

When creating and using an account, the site uses your unique username, your
optional email address (unique if provided), first and last name, display-name
preference, and information needed to authenticate you and protect your
account. Your password and security answer are stored as Argon2id hashes.

You can edit your account information in your profile, subject to validation
and uniqueness rules. Your username and chosen display name may be visible to
other users. Your email address is not displayed to ordinary users.

### 2.2. Games and content

When you create, edit or share a game, the site stores its contents, settings,
stages, owner and sharing or editing permissions. Visibility is selected when
the game is created and also depends on the owning group's permissions.
Publicly accessible games can be viewed by visitors without an account.

**Free-text fields can contain personal data**, such as names, email addresses
or telephone numbers. Before adding or requesting such information, check that
it is necessary and that the people concerned are properly informed. Do not
put personal information in a public game unless you intend it to be visible.

### 2.3. Technical data

The site uses technical information needed for operation and security,
including account authentication and management.

Technical log information: **{{ technical_logs_information }}**.

## 3. Why we use data

Data is used to manage accounts and access, recover accounts, store display
preferences, create and share games, manage permissions, protect accounts and
the site, respond to requests and communicate about the service when needed.

[TO COMPLETE ACCORDING TO AVAILABLE FEATURES: other email communications.]

### Legal bases

The legal bases for this installation are listed below:

- account management and requested features: **{{ legal_basis_account }}**;
- security and abuse prevention: **{{ legal_basis_security }}**;
- requests concerning personal data rights: **{{ legal_basis_rights }}**;
- emails: **{{ legal_basis_email }}**;
- other installation-specific uses: **{{ legal_basis_other }}**.

## 4. What Quiz Engine does not do

Quiz Engine has no feature for selling personal data, sharing it for
advertising, advertising tracking, commercial profiling, personalised game
recommendations, or training or feeding artificial intelligence with user data.
Technical operations necessary for the site and its security remain automated,
including sign-in checks and account blocking and deletion rules.

## 5. Who can access data?

Depending on their roles and permissions, data may be accessible to you, to
visitors or users who can see your information or games, to technical
administrators as needed, and to technical providers according to their
services. Moderators can view an email address supplied by a person when
handling an account recovery request.

### Hosting and providers

The site is hosted by **{{ hosting_provider }}** in **{{ hosting_location }}**.

{% if backup_enabled %}
Backups are stored with **{{ backup_provider }}** in **{{ backup_location }}**.
[TO CHECK: actual location, transfers outside the European Economic Area and
applicable safeguards.]
{% endif %}

{% if email_provider_enabled %}
The operator declares that **{{ email_provider }}** is used for some emails
sent outside Quiz Engine. The application does not yet send emails automatically.
[TO COMPLETE: categories of data, provider's role, location and transfers.]
{% endif %}

[TO COMPLETE: other providers actually used and applicable transfer safeguards.]

## 6. Retention periods

### Account

Account data is kept as long as needed for service use and management, subject
to the deletion rules below and applicable obligations.

[TO COMPLETE: retention criteria for externally managed accounts and data
kept by Quiz Engine.]

### Games

Games have no expiry date of their own. They may be deleted by their owner or
when the owning account or group is deleted. Associated data is deleted in
accordance with the features actually implemented.

### Technical logs

Technical log information: **{{ technical_logs_information }}**.

{% if backup_enabled %}
### Backups

Backups are retained for **{{ backup_retention_duration }}**. Data deleted
from the site may remain in a backup until that backup expires.

[TO COMPLETE AFTER IMPLEMENTATION: restoration procedures, including deletions
made since the backup was created.]
{% endif %}

## 7. Deleting your account

You can delete your account from your profile. This deletes games you own and
their associated data, including games shared with others. Such games may
contain information about other people: consider the consequences for them
before deleting your account.

Deletion cannot necessarily identify personal data entered in free-text fields
elsewhere on the site. To request an examination of data concerning you,
contact **{{ privacy_contact_email | email_link }}**.

{% if standalone_mode %}
{% include 'standalone.en.md' %}
{% endif %}

## 8. Cookies and local storage

Cookies are stored by your browser. Local storage also lets the site retain
some preferences on your device.

| Name | Purpose | Duration |
| --- | --- | --- |
| `qe_access` | Maintains your sign-in. | Up to 12 hours. |
| `qe_language` | Remembers your language. | One year. |

Local storage remembers your theme (`qe-theme`), catalogue sort order
(`qe-catalog-sort`) and whether automatic saving is enabled in the game editor
(`qe-autosave`). You can remove this data in your browser's
site settings; this may reset preferences and sign you out.

[TO CHECK: consent exemptions and actual retention of each local preference.]

## 9. External services and links

The site displays a version badge loaded from **Shields.io**. Your browser
connects to that service to retrieve the image.

[TO COMPLETE AFTER VERIFICATION: data received by Shields.io and its privacy
policy.]

The site may link to **GitHub** and, depending on configuration,
**cARThographie**. Following an external link takes you to a site with its own
privacy and cookie rules.

## 10. Your rights

Subject to applicable law, you can request access, correction, erasure or
restriction of your personal data, object to some processing and request data
portability where applicable. When processing relies on consent, you can
withdraw it at any time without affecting earlier processing.

To exercise your rights, contact **{{ privacy_contact_email | email_link }}**. A response
will be provided within the applicable time limits, generally one month, which
may be extended where permitted.

If you believe your rights have not been respected, you can complain to the
competent supervisory authority:

**{{ privacy_supervisory_authority_name }}**  
{{ privacy_supervisory_authority_url | external_link }}

[For an installation subject to the CNIL: Commission nationale de
l’informatique et des libertés — <https://www.cnil.fr/fr/adresser-une-plainte>]

## 11. Changes to this policy

This page may be updated to reflect changes to the site, its features or data
processing. The last update date appears at the top of the page.
