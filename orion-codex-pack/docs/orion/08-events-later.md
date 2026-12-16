# Post-demo brief — Orion Events & People

**Not an implementation authorization.** After demo, workshop all three: Tęczowy Puchar Polski (team/free agent/companion flows as required), G.O.A.T. Cup (individual), PaletCup (pairs/free agent if confirmed). Verify edition, dates, eligibility, fees, discount, category limits, cancellation/refund, reserve rules, venue, language, communication, privacy. Historic 2026 details are reference only, not current rules. Each event shares one data model with configurable modes and edition-specific rules.

## Registration requirements for D1
- Public detail with clear status (draft/announced/open/closed/completed/cancelled), dates and pricing; open/close enforced backend using timezone. No registration from hidden/draft events.
- Individual/team/pair/companion workflows only if approved; minimal data, versioned notices/rules, optional separate consents, verify contact via expiring tokens. Evaluate captain invitations for third-party entrant data.
- Transactional capacity by category with concurrency tests. Define what consumes a slot (team vs participant), reservation expiry, duplicate policy, priority and automatic/manual promotion. Never exceed approved cap. State machine: submitted → verified → reserved/ waitlisted → payment pending → confirmed; cancelled/expired branches; finalize with organizers. Do not promise slot before actual policy permits.
- Payment initially manual bank transfer + unique reference, manual reconciliation by authorized staff; no card data stored; provider integration optional after separate review. Amounts and discounts calculated server-side; changes audited. Confirmation mails minimal data, retry safely, no bulk open recipient lists.
- Organizer dashboard filtered by event/category/status, safe scoped exports, status changes, cancellations, communication templates, finance reconciliation. Public results and names only if separately approved; default aggregate/team-level data. Automated testing of IDOR, CSV injection, last slot, retries, mail failure, no-access and role changes.

## People module (D2, D1 only minimal entrant records)
- Separate private Person, membership application, Member term/dues/status, Team affiliation, optional training attendance; distinguish tournament entries and formal membership. Member conversion requires explicit process/statutory approval; no automatic pooling across purposes.
- Admin features: authorized create/update, search, status, audit, duplicate review, restricted export/deletion/retention. No collection of orientation, health data or full birth dates by default. No public athlete roster by default. Define legal basis and required fields first, privacy notices and retention per purpose. No self-service login before need established. Staff scope tests and approval as for event data.

## Next workshop output
For each of three events produce event configuration table, user flow, exact fields + purpose/legal basis, category/capacity state rules, payment/return policy, communications, organizer role matrix, acceptance tests, production gate checklist and fallback plan. Ask for confirmed rules only after D0; do not guess.
