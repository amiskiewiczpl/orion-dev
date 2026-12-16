# Orion 2.0 — pakiet wdrożeniowy dla Codex
Wersja 1.0 · 13.12.2026 · decyzja: demo najpierw, turnieje operacyjne później.

## Jak użyć
1. Rozpakuj ZIP. Skopiuj `START-HERE.md`, `docs/orion/` oraz `prompts/` do głównego katalogu swojego repozytorium. Jeśli katalogi już istnieją, scal je bez nadpisywania cudzych plików.
2. Skopiuj `AGENTS.md` do katalogu głównego repo. Jeśli już istnieje, ręcznie scal instrukcje. Nie zastępuj istniejącego kodu ani README.
3. W GitHub Desktop lub terminalu utwórz branch `docs/orion-product-brief`, dodaj pliki i zrób commit. Możesz użyć `git add AGENTS.md docs/orion prompts START-HERE.md` (jeśli skopiowałeś ten plik) i `git commit -m "docs: Orion 2.0 product and delivery brief"`. Nie używaj force push. Wypchnij branch, otwórz PR i scal po przeglądzie.
4. W Codex otwórz repo, wybierz gałąź z dokumentacją i wklej prompt z `prompts/00-start.md`. Każdy następny prompt to oddzielne zadanie; przeglądaj PR i uruchamiaj testy po każdym etapie.
5. Po etapie 02 obejrzyj stronę na szerokości 390 i 1440 px, zatwierdź kierunek graficzny. Po etapie 04 sprawdź edycję i publikację w panelu. Po etapie 05 zatwierdź demo. Dopiero wtedy wracamy do specyfikacji trzech turniejów i zapisów.

## Zawartość
- AGENTS.md — stałe zasady dla agenta.
- docs/orion/01-product.md — zakres, użytkownicy, struktura i mierniki.
- docs/orion/02-design-content.md — brief UX/UI, PL/EN i migracja treści.
- docs/orion/03-architecture.md — technologia, moduły, dane i hosting.
- docs/orion/04-admin.md — panel, uprawnienia, scenariusze.
- docs/orion/05-security.md — granica demo/produkcja, bezpieczeństwo i prywatność.
- docs/orion/06-roadmap.md — backlog, kamienie milowe i odbiór.
- docs/orion/07-migration-release.md — WP, staging, DNS, checklista wdrożenia.
- docs/orion/08-events-later.md — zakres przyszłych turniejów i zawodników.
- docs/orion/00-audit-historyczny.md — wcześniejszy audyt, zachowany jako materiał historyczny; jego priorytety są zastąpione przez aktualną roadmapę.
- prompts/00–07 — gotowe polecenia do Codex, w tym przegląd niezależny i etap po demo.

**To dokumentacja, nie gotowa aplikacja.** Nie wymaga dostępu do WordPressa, nie zmienia strony publicznej, nie wysyła danych i nie zawiera sekretów. Hostingu nie wybrano. Demo nie przyjmuje prawdziwych zapisów i nie wykorzystuje rzeczywistych danych członków. Jeżeli termin zapisów wyprzedzi gotowość systemu, wracamy do osobnej decyzji pomostowej.
