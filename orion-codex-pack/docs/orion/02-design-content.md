# Creative brief & content system

## Identity
Keep existing Orion goat logo with rainbow horns, official blue and white variants. Reference: https://orionpoznan.pl/logo/ (official variants; club website states written board approval required for use). Obtain original assets and photo permissions via club. Extract exact colors from approved brand assets; record tokens in design-tokens file, contrast-test them. Until then use clearly provisional colors, not a declared brand palette. Do not redraw logo, stretch it, make rainbow a generic gradient background or recolor the horns.

## Visual direction
European sports editorial: confident typography, strong photography of actual activity, clear hierarchy, score/medal accents and generous negative space. Blue/white primary, deep navy if compatible with brand, rainbow used deliberately. Avoid endless rounded cards, glassmorphism, generic stock fitness models, AI pictures pretending to be club members, excessive motion and full-screen splash blocking mobile. Typography with Polish diacritics; prefer locally hosted licensed font or system fallback. Hero desktop editorial split or wide image with contrast overlay; mobile image + short copy + CTA without scrolling forever. Responsive design at 390 / 768 / 1440 widths; respect reduced motion. Keyboard focus, semantic headings, visible labels, no color-only status.

## Public homepage — order and content
1. Navigation + logo + PL/EN + Dołącz CTA.
2. Hero: sample headline “Sport, który nas łączy.” supporting copy explains purpose. Authentic approved team/venue photo; main CTA Dołącz, secondary Poznaj sekcje.
3. Event spotlight only for verified published upcoming event; in D0 show general link or clear placeholder, no open-registration CTA.
4. Sports: real section names, audience, one useful detail, link to detail. Voyage separate where appropriate.
5. This week: next sessions from same schedule records as section pages, not duplicated text. Show cancellations visibly.
6. Achievements: two sourced sample entries, link to hall of fame. Club awards separate; counters derived from approved published records and not extrapolated to all time.
7. Community/history, recent news, approved sponsors and join/contact CTA. Footer legal name, official identifiers verified, accessibility/contact/privacy, social links.

## Page contracts
- Section: title/summary, who can join, skill levels, times + location + price, equipment, first visit, contact and regulations. Unknown fields display “do potwierdzenia” only in restricted demo; omit or clearly state pending publicly.
- News: headline, lead, date, author display if authorized, body blocks, approved image with alt, related section, preview/SEO; drafts never public.
- Achievement: year/date, competition, sport, team/category, placing/medal, source URL, photo rights, display order; filter by sport/year; no private names by default.
- Event template: edition/year, discipline, venue/date/timezone, categories, rules links, organizer contact, status, results archive. Real editions and registration after D0.
- Partner: approved logo, display title, link, type, validity window. No unsupported endorsement claims.
- Join page: explain first training vs formal membership, links to official processes; no fake join form. Keep approved Facebook/Messenger routes during transition; offer verified non-social contact.

## Seed content & provenance
Use a small approved/public factual sample set from audit, not a full scrape. Historic references: https://orionpoznan.pl/ (club registration 06.07.2021, sports listed); https://orionpoznan.pl/orion-na-dragon-balls-krakow-cup/ (2024 two silvers); https://orionpoznan.pl/trzy-turnieje-w-pol-roku-tak-dziala-orion/ (2026 aggregate participant entries, not unique club members); https://orionpoznan.pl/orion-poznan-dolacza-do-eglsf/. Do not publish historical contact, schedules, costs, partners or logos as current without verification. Use fixtures with deterministic identifiers; fake operational names e.g. Zawodnik Demo 01, email demo01@example.invalid. Images placeholders visibly marked until approved. Record asset source, rights/approval, alt text and content verification date. No bulk download without approval.

## Design review deliverables
Homepage and one section rendered in desktop and mobile, public typography/color/components sheet, navigation open/closed, empty/error states, screenshots or URLs from local demo, keyboard interaction check. Owner signs off before scaling styling to remaining templates. No stock mockup passed as functioning page.
