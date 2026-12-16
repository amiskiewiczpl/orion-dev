# Orion 2.0 — repository instructions

## Product contract
- Read `docs/orion/01-product.md` through `08-events-later.md` before major changes. Current roadmap overrides historical audit.
- Build a sports club public website with an actual editable CMS and operational admin foundation. Demo first. Tournament registrations, real participants and payments are NOT in demo scope.
- Preserve Orion official logos, blue/white identity and rainbow accents. Do not invent a rebrand, club facts, dates, medals or partners. Use approved local media, clearly marked placeholder assets otherwise.
- Public Polish + English key journeys. Admin Polish by default. Mobile-first, accessible, fast, authentic sports editorial design. Do not build a generic SaaS landing page.
- Proposed stack for empty repo: Python 3.13, Django 5.2 LTS, Wagtail 7.4 LTS, PostgreSQL, server-rendered templates and lightweight CSS/Tailwind if useful. Verify supported patch versions and pin reproducibly. If existing code differs, assess and propose a migration ADR; do not overwrite it. No needless SPA, microservices or vendor lock-in.

## Safety and execution
- Never deploy to production, change DNS/WP, import real participant/member data, or enable public submissions without explicit approval and production gates. Demo is read-only for public visitors; admin writes fictional fixtures or approved public content only.
- Keep secrets out of Git, logs and UI. Never use real emails in seeds; use example.invalid. No default credentials. Create local admin via documented command. Never relax auth/CSRF to make tests pass. No hardcoded authorization in UI alone.
- Use private-by-default data, server-side permission checks including object scope, CSRF, safe template escaping, input validation. No public private-data API, no third-party tracking. Non-local demo must be access-restricted, noindex and clearly labeled.
- Keep changes small, review existing files, use feature branches/PRs; do not force-push, delete user work, change remotes, or claim commands were run when they weren't. Do not commit generated DBs/media, secrets, or dependency directories.
- For every task: inspect repository and relevant docs; implement only task scope; run appropriate tests/lint/build and browser checks where available; report exact commands/results, files, known defects and manual validation steps. Add regression tests and update docs when behavior changes. If unable to run a check, report it as not run.
- Use `docs/orion/06-roadmap.md` acceptance gates. Do not proceed to live registration simply because the public demo is approved.
