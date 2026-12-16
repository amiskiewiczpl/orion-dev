# Security & privacy requirements

## Demo boundary (mandatory)
No public submissions, payment processing, personal roster, external email sending, third-party tracking, production credentials or WP participant exports. Private preview/staging with authentication plus noindex; robots.txt/noindex not access control. Fictional data only for operational examples. Use approved public club content/assets. Create admin locally with unique password; no seed credentials. Validate permissions, protect CSRF, default escaping and upload types/size. Restrict allowed hosts, admin/session cookies, private DB. Disable debug in nonlocal demo; TLS and MFA required for nonlocal staff access. No open signup endpoint even if UI is hidden. Secret scanning and dependencies checked.

## Production threat model and controls
| Risk | Control and verification |
|---|---|
| Exposure of participant identity or inferred private traits | Separate private tables/media, minimize data, no public roster by default, object-scoped access, no logs of payloads, private exports; test unauthorized access |
| Account takeover | Individual users, MFA, login throttling, secure recovery, revocation, secure sessions; verify with real config |
| XSS/CSRF/injection | Escape templates, sanitize rich text, CSRF, ORM parameterization, CSP and security headers; test malicious input |
| Malicious files | Allowlist extensions and content types, size limits, image re-encoding where appropriate, no executable uploads; private documents served after authorization |
| Oversubscription, duplicate payments or entries | DB transaction and lock/constraint, idempotency, tested parallel submissions, payment reconciliation; no reliance on frontend counters |
| Misdelivery or scraping | Rate limits, verification and expiring single-use tokens, generic responses, no BCC mistakes, no PII in URL, sanitized CSV (formula injection), export authorization/audit |
| Loss or downtime | Encrypted backups, restore drill, rollback strategy, monitored error rates, tested email failure and safe retry |
| Supply chain | Locked dependencies, CI security/secret scans, regular updates and responsible maintainer |

## Privacy and legal gate (not a certification)
Club must identify controller, purposes, lawful basis per purpose and fields, recipients, processors (art. 28 contracts), transfers outside EOG if any, retention and deletion, rights handling, incident response (including art. 33 notification where required), information notices art. 13/14. For event participation context, assess potential revelation of special-category data under art. 9; do not infer orientation or collect it. Document risk and assess DPIA requirement before launch. If captains provide others' data, assess direct notice and minimize collection, prefer invite links where appropriate. Separate optional marketing/image permissions from participation; assess photo publication basis and Polish image rights separately. Review age requirements and minors before supporting them. Do not copy outdated 2026 regulation as new legal text. No universal legal checkbox or claim that consent solves everything. No nonessential cookies by default; review privacy/ePrivacy obligations before adding analytics. Establish retention by purpose (including backups and finance obligations), not arbitrary blanket duration. Admin exports time-limited, no personal data in Git, logs or staging. Document policies and obtain responsible board/legal review. References: https://eur-lex.europa.eu/eli/reg/2016/679/oj ; https://owasp.org/projects/ASVS/ .

## Release gate
Production registrations require separate D1 approval: reviewed regulations/notices, field inventory, art. 9/14 assessment, processor/hosting checks, role tests, penetration/security review appropriate to risk, concurrency/load tests, mail delivery, restore test, incident and support owners, written club acceptance. No claim of full RODO compliance from demo or unit tests alone. If deadline cannot be met, choose reviewed existing solution as bridge rather than unsafe release.
