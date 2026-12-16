# ADR-002 — proposed technical foundation

Status: recommended for empty repo; hosting decision pending. D0 independent of production infrastructure. Inspect existing project before adopting.

## Stack
Python 3.13 + Django 5.2 LTS + Wagtail 7.4 LTS (compatible series per https://docs.wagtail.org/en/stable/releases/upgrading.html ; check latest security patches and lock versions at implementation). PostgreSQL for realistic development/test/prod. Docker Compose for web/db and optional local mail catcher; server-rendered Django templates, modest JS, CSS tokens/Tailwind only where useful. Wagtail editorial UI as primary `/admin/`, custom admin views or viewsets for relational operations, Django authorization with explicit object scope. No separate SPA/API unless justified. Built-in CMS permissions are not a substitute for event-scoped checks. Keep admin translations PL where possible. If repo is already a different stack, write comparison ADR and preserve existing work; if no need to change, propose equivalent CMS/admin/security.

## Modules
`core` site config/navigation/contact/SEO; `sports` sections, schedules, teams; `news` pages; `achievements` awards and results; `events` public event edition models, later registration service; `people` later private member registry; `accounts` groups/scopes; `audit` sensitive actions (later). Public views access explicitly published public records only. Private models are not Wagtail public Pages and not exposed via API. Uploaded public media and protected attachments separated; no public access to exports. Business rules in service layer with unit/integration tests. Use timezone-aware timestamps, Europe/Warsaw display, date-only when appropriate, decimal PLN amounts or integer grosz in later finance models. IDs stable, slugs unique with redirects on changes.

## Domain model
| Object | Key fields | Scope |
|---|---|---|
| SportSection | title/slug PL+EN, summary, levels, status, rules, contact | D0 |
| WeeklySession | section FK, weekday, start/end, venue, cost, validity, exceptions | D0 |
| Team | section FK, name, season/status, approved public image | D0 |
| Article | locale, title, lead, body, date, image, publication/revisions | D0 |
| Achievement | section/team optional, category, event, date/year, rank, kind, source, publication | D0 |
| Partner | title, logo, URL, type, active dates | D0 |
| EventEdition | sport, edition, title, dates/venue, public status, content/rules link | D0 template/draft only |
| StaffScope | user, group, section/event FK as applicable | D0 for scoped content; D1 event ops |
| Person/Member | private contact, lifecycle, verified basis and retention metadata | D2 or justified D1 subset; no shared public profile |
| Registration/Entrant/Payment | edition/category, applicant, entrants, status, amount/reference | D1; not collected in demo |
| PolicyVersion/ConsentRecord/AuditEvent | versions, purpose, timestamp, actor/action, retention | D1 where required |

Content models support drafts and publication where needed; relational records with changes visible only when approved (implement revision or explicit draft/published record; document choice). Draft/scheduled content must not leak via sitemap/search/preview. PL/EN shared structured values (times, results, amounts) should not be copied independently; locale-specific text linked to common entity.

## Environments and delivery
Local: reproducible setup, `.env.example` no secrets, migrations, idempotent demo seed, documented create admin; no outbound emails. CI: lint, tests on PostgreSQL, migrations check, build, dependency/secret scanning where available. Nonlocal demo behind access control and noindex; demo flags hard-block submissions. Production later: TLS proxy, private DB, persistent storage, transactional SMTP, backups and recovery, monitored updates. Choose EOG hosting subject to contracts/operations; never assume current WP plan supports Docker/Python. If PHP-only, either new suitable host or evaluate WP custom implementation before committing production migration. Keep live WP until go/no-go. No vendor-specific production dependency in D0.
