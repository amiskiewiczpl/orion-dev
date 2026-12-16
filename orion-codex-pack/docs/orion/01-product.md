# Product brief — Orion 2.0

## Objective and product boundaries
Orion Poznań is a sports club bringing LGBT+ people together through sport. Present it as a credible, ambitious sporting institution and a welcoming community. The public website serves acquisition, events discovery, achievements, sponsors and reliable official information. The CMS serves volunteers and future administrators; operational modules are a later extension, not a second unrelated product.

**D0 demo:** public pages, approved brand, structured CMS, staff authentication, publish workflow, fake/sample data only for operational previews. Build all reusable page types, not all historical content. Turnieje landing may show an honest “informacje wkrótce” state; no fabricated dates and no forms accepting real submissions. Three concrete tournament pages and actual registration return after demo acceptance. No payment integrations, member self-service, external live scores, booking or automatic imports in D0.

**D1:** three event pages (Tęczowy Puchar Polski, G.O.A.T. Cup, PaletCup), when organizers supply requirements; shared registration workflow and staff event-scoped operations, production gating. **D2:** member/athlete management, training, dues, leagues and extended results only after separate process approval.

## User journeys
| Persona | Need | Primary path |
|---|---|---|
| New athlete | Find sport, beginner group, costs, location, first visit | Home → Sport → section → How to join |
| Returning athlete | Check weekly schedule and official changes | Sport → schedule, filter by section |
| International guest | Understand club/event without Polish | EN switch → English content → contact |
| Tournament participant | Find dates, rules and registration state | Turnieje → edition; registration later |
| Sponsor/media | Find credible results, reach, contacts | Sukcesy → O klubie → Współpraca |
| Editor | Write article without code | Admin → draft → preview → publish if authorized |
| Coordinator | Maintain section schedule, later manage own event | Admin → permitted section/event |
| Board | See club operation and own the data | Admin → dashboard → authorized modules |

## Information architecture
- `/` home: hero, next event if verified, sports, schedule highlights, achievements, community, news, partners, join CTA.
- `/sport/`, `/sport/<slug>/`, `/grafik/` (canonical single source of training sessions). Start: siatkówka, badminton, tenis, squash, Voyage (classify separately as social/travel if verified). Inactive/unconfirmed activities not promoted as active.
- `/turnieje/`, `/turnieje/<edition-slug>/`, archive/filter; D0 sample template only, no real registration.
- `/sukcesy/`: medals with sources, team list/detail, history, Gwiazdy Oriona as separate club awards not sports medals.
- `/klub/`, `/aktualnosci/`, `/aktualnosci/<slug>/`, `/czlonkostwo/`, `/dokumenty/`, `/wspolpraca/`, `/kontakt/`, `/dolacz/`, `/prywatnosc/`.
- `/en/` corresponding pages for core journeys (not a single outdated English page). Localized URLs, language links, no silent wrong-language fallback; incomplete translations remain drafts or clearly marked.
- `/admin/` single staff entry point. Public navigation: Sport | Turnieje | Sukcesy | Klub | Współpraca | PL/EN | Dołącz.

## Requirements and outcomes
Must: usable on mobile, actual admin CRUD for news/sports/schedule/achievements/teams/partners/event drafts, publication affects public view, no data leakage, links work, dates/status reliable, no dummy button posing as active feature. Accessibility target WCAG 2.2 AA. Use contact addresses approved by club, not volunteers' private numbers by default.
Success measures after release (baseline first): time to find first training <60 sec in user test; publish a news post <5 min without developer; zero conflicting schedule values; no critical accessibility or security findings; search visibility preserved; measure join CTA and inquiries only with privacy-reviewed analytics. No invented current member counts. Measure Core Web Vitals with field data when available; lab tests are separate.
