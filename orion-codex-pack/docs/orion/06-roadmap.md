# Delivery plan — demo first

D0 is the first acceptance milestone; no firm calendar estimates until repo/host/asset review. Owners: Adam (product acceptance), club board (brand/legal/content), Codex (implementation under review), technical maintainer (to designate). P0 means demo critical here; prior audit priorities superseded.

| ID | Stage | Deliverable / acceptance | Dependency |
|---|---|---|---|
| D00 | 00 | Repo inventory, ADR, exact commands, local/CI plan, no production changes | existing repo |
| D01 | 01 | Reproducible app/db startup, admin login, health endpoint, migration, seed and tests | D00 |
| D02 | 02 | Brand tokens + header/footer + home and section on desktop/mobile, approved assets or visible placeholders | D01 |
| D03 | 03 | Public sport/schedule, news, success/team/history, club/join/contact/partners, event placeholder, key PL/EN journeys | D02 design gate |
| D04 | 04 | Actual CMS workflow, roles, dashboard and event drafts, no live submission | D01–03 |
| D05 | 05 | End-to-end test, accessibility, links, draft isolation, role tests, responsive visual QA, reproducible demo | D04 |
| D06 | 06 | Independent review, fix findings, release tag/notes, private demo or local walkthrough, product signoff | D05 |
| E01 | 07+ | Confirm three real event requirements and deadline; ADR and backlog | D0 accepted |
| E02 | D1 | Real event pages, approved config/registration flow and notifications | E01 |
| E03 | D1 | Organizer views, waiting list/payments, controlled export, permissions | E02 |
| E04 | D1 | Legal, operational and technical gates, staging, production decision | E03 |
| M01 | D2 | Member/athlete registry, dues and training feasibility | legal/process decision |
| M02 | D2 | Results, leagues, advanced reporting, self-service as justified | M01 or separate approval |

## D0 definition of done (manual + automated)
- Clean clone setup documented and repeated: dependencies, migrate, seed twice (idempotent), create admin, start. No external service needed for local demo.
- Home, section, calendar, news, achievements, team, club/join, event placeholder, partners, contact render; links and 404 work; no fake open registration.
- PL/EN navigation and equivalent key pages; structured facts shared, fallback not misleading.
- Admin: news draft invisible, published article visible; edit one session updates calendar and section; add a sourced achievement updates counter/list; create event draft invisible to public; scoped coordinator cannot modify other section (HTTP tests).
- At 390/768/1440 px no horizontal overflow; keyboard menu/focus/forms; contrast target AA, alt text; run axe or equivalent where tooling allows, record manual limitations. Target LCP <=2.5s, CLS <=0.1 in representative lab/field where applicable, do not claim field metrics from lab. Optimize images, fonts, avoid trackers.
- Automated tests pass, lint/build pass, migration check clean, no real PII/secrets, non-local demo restricted, public submit blocked; report exact commands/results and unresolved findings.
- Owner reviews desktop/mobile and admin walkthrough; accepts known placeholders; any critical security or core functional defect blocks release. This is demo signoff only.

## Demo walkthrough for Adam
1. Open home on mobile and desktop; find first tennis or volleyball activity and contact.
2. Switch EN and navigate to sport/club/join; return PL.
3. Browse achievements by year/sport and verify sources.
4. Log in as authorized editor, create “Aktualność demo”, preview draft and publish; see it on home and archive. Archive after test.
5. Edit a sample schedule as authorized coordinator; compare section and calendar. Try another section; request denied.
6. Add a fictitious medal labeled demo; verify counter; remove/archive after test.
7. Create event draft, confirm no public submission endpoint. View dashboard counts.
8. Confirm no real participant data or payment processing. Capture issues with screenshot, route, expected/actual, priority.
