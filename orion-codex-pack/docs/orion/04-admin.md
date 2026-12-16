# Orion Admin — functional specification

## Navigation
Dashboard | Aktualności | Sekcje i grafik | Drużyny | Sukcesy | Turnieje | Partnerzy | Dokumenty i treści | Użytkownicy | Ustawienia. Later: Zgłoszenia, Płatności, Zawodnicy, Członkowie. Future sections either hidden or clearly labeled read-only preview in demo, never a misleading active tab.

## Dashboard
D0: published news, drafts pending, active sports, upcoming verified sessions, draft event count, missing translations, shortcuts “Dodaj aktualność”, “Dodaj sukces”, “Zmień grafik”, “Utwórz szkic turnieju”. Real counts from database, filtered by staff permissions. No fabricated production metrics. D1: registrations by event/category/status, capacity, waitlist, pending payment, organizer actions. D2: member lifecycle and aggregate statistics with appropriate permissions.

## Workflows
- News: create draft → title/lead/content/image/alt/locale → preview → request review (where required) → publish by authorized publisher → edit/version/restore/archive. Public pages show only live revision; publish updates homepage automatically.
- Sports: manage section and sessions, exception/cancellation, effective date; one change reflected on section and weekly calendar after publication. No conflicting duplicate schedules. Coordinator edits own section only.
- Success: choose sport/date/rank/source/team/award type → preview → publish; aggregates update automatically. Team metadata and public photo approved independently of private roster.
- Event: create a draft with edition, description, sport, date, place, rules and categories (if known). In demo no publishing real tournament signups, no collection. D1 adds actual forms, capacity, queue, payment marking, communications, exports.
- Members/athletes: later create/verify/update membership records; distinction between registered tournament entrant, athlete, applicant and formal member. Never auto-enroll tournament participants. Demo may include a noninteractive clearly labeled roadmap screen only; no real records or public athlete directory.

## Permission matrix (default deny; check server-side on each request)
| Role | CMS | Sport | Event drafts | D1 event private records | D1 payments | D2 people | User roles |
|---|---|---|---|---|---|---|---|
| System admin | all | all | all | only explicit operational grant, except technical break-glass | separate grant | separate grant | yes |
| Publisher / board delegate | publish assigned/all per grant | per grant | per grant | no by default | no | no | no |
| Editor | draft assigned pages | no unless granted | no unless granted | no | no | no | no |
| Sport coordinator | own content | own section | own section if granted | no unless event grant | no | no | no |
| Tournament organizer | event content by grant | no | own event | own event only | status visibility as needed, no unrestricted exports | no | no |
| Treasurer | no | no | no | minimum matching fields on granted events | granted events | dues subset later | no |
| Membership officer | no | no | no | no | no unless granted | approved registry scope | no |

A true technical superuser can access everything through infrastructure; restrict that account, MFA and break-glass procedure. Use groups + scoped assignments, not merely hidden menu items. Authorize list/detail/edit/delete/export and filter dashboard queries. Test cross-scope URL manipulation, direct POST and draft preview access. Publication and access-role changes audited. Use individual accounts, no shared admin. No user passwords in seeds. Roles not yet implemented must be identified as future, not claimed secure.

## Usability acceptance
A nondeveloper creates a draft, previews, publishes or requests review, adds a medal and changes one schedule; all public pages reflect authorized published changes. Editor cannot manage users; coordinator A cannot see/edit B's private or restricted records. Empty states, validation and confirmations are useful. Admin works on laptop and basic mobile, but advanced table management optimized for desktop. No default destructive deletion of historical results; archive instead where lawful/appropriate.
