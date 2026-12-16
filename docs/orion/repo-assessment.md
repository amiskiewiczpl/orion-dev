# Orion Poznań 2.0 — ocena repozytorium i plan

Data przeglądu: 2026-12-13
Zakres: prompt `00-start.md`, instrukcje `AGENTS.md` i komplet dokumentacji produktu w pakiecie Orion.
Cel: przygotowanie D00; bez zmian w aplikacji, WordPressie, DNS ani środowisku produkcyjnym.

Ustalenia w głównej części dokumentu opisują stan repozytorium podczas audytu D00, przed rozpoczęciem implementacji D01.

## Podsumowanie

Repozytorium nie zawiera jeszcze aplikacji. To świeży, niezatwierdzony szkielet Git z dokumentacją wdrożeniową i jednym plikiem logo. Nie ma kodu, manifestu zależności, konfiguracji, README projektu, testów ani komend uruchomieniowych. Nie ma więc istniejącej architektury ani kompatybilności, którą należałoby zachować.

**Decyzja architektoniczna:** dla pustego repozytorium przyjąć na D01 proponowany w dokumentacji stos Python 3.13, Django 5.2 LTS, Wagtail 7.4 LTS, PostgreSQL i renderowanie po stronie serwera. To odpowiednie dopasowanie do wymogu rzeczywistego CMS-a, edycji przez wolontariuszy i braku potrzeby budowania osobnego SPA/API. Przed utworzeniem manifestów należy potwierdzić aktualne poprawki bezpieczeństwa i macierz zgodności tych wydań, a następnie przypiąć konkretne wersje i wygenerować lock. To rekomendacja na podstawie dokumentacji projektu, nie wynik instalacji ani testu kompatybilności w tym repozytorium.

## Ustalenia z repozytorium

- Aktywna gałąź: `main`; nie ma żadnego commita ani śledzonych plików.
- `origin` wskazuje `https://github.com/amiskiewiczpl/orion-dev.git`, ale lokalny status pokazuje `origin/main [gone]`; nie ustalono dostępnej gałęzi bazowej do pracy ani nie tworzono nowej gałęzi.
- Nieśledzone i zachowane bez zmian:
  - `orion-codex-pack/` — `AGENTS.md`, `START-HERE.md`, dziewięć plików `docs/orion/` i prompty `00–07`.
  - `Orion logo.jpeg` w katalogu głównym.
- Żądana dokumentacja była w `orion-codex-pack/docs/orion/`, a nie w `docs/orion/` katalogu głównym. Ten raport utworzono w docelowej ścieżce `docs/orion/repo-assessment.md`, nie przenosząc ani nie nadpisując zawartości pakietu.
- Nie znaleziono aplikacji ani plików `README`, `pyproject.toml`, `requirements*.txt`, `package.json`, konfiguracji CI, testów, migracji czy wdrożenia. Repo nie ma zatem zadeklarowanych zależności ani istniejących komend build/test/lint.
- Dostępne narzędzia obejmują `git` i `uv`; launcher `py` nie jest dostępny. `python.exe` wskazuje na alias WindowsApps, więc nie potwierdzono działającej instalacji CPythona ani wersji interpretera.
- Logo JPEG jest nieśledzone. W podglądzie białe elementy znaku mają bardzo niski kontrast na białym tle. Nie zmieniano pliku ani nie uznawano go za zatwierdzony wariant produkcyjny. Przed użyciem potrzebne są oryginalne, zatwierdzone warianty i potwierdzenie praw/zgody; wariant biały powinien być prezentowany na odpowiednim tle.

## Wymagania i granice zakresu

Dokumentacja określa demo D0 jako publiczną, responsywną stronę PL/EN z prawdziwym CMS-em i panelem administracyjnym. Zakres treści obejmuje sekcje sportowe, wspólny grafik, aktualności, osiągnięcia i drużyny, klub/dołączenie, partnerów oraz strony turniejów w uczciwym stanie informacyjnym.

W D0 nie ma aktywnych zapisów ani zbierania danych zawodników/członków; wysyłka prawdziwych maili jest wyłączona, a szkice i podglądy pozostają niedostępne publicznie. Zapisy turniejowe są planowane na późniejszą fazę z kontrolą uprawnień, prywatności i retencji. Obsługa płatności — online ani ręczna — jest poza zakresem projektu na stałe. Nie wolno publikować niezweryfikowanych terminów, kosztów, danych kontaktowych, partnerów ani osiągnięć jako aktualnych faktów.

Decyzja właściciela projektu z 2026-12-13 zastępuje wcześniejsze wzmianki o funkcjach płatniczych w dostarczonym pakiecie wymagań; przyszłe zapisy dotyczą wyłącznie zgłoszeń turniejowych, bez pobierania ani rozliczania płatności przez serwis.

Wymagany kierunek wizualny to sportowa redakcja, fotografie i treści zatwierdzone przez klub, zachowanie oficjalnego logo, niebiesko-białej identyfikacji i oszczędnych tęczowych akcentów. Kolory należy zmierzyć z zatwierdzonych materiałów i przetestować pod kątem kontrastu; nie deklarować palety na podstawie samego podglądu JPEG. Cel dostępności: WCAG 2.2 AA.

## Proponowana architektura D0

- **Aplikacja:** Django z Wagtail jako podstawowym CMS-em i panelem redakcyjnym; strony renderowane po stronie serwera. JavaScript ograniczyć do potrzeb interakcji. Nie wprowadzać SPA, mikroserwisów ani publicznego API bez uzasadnionej potrzeby.
- **Dane:** PostgreSQL także w lokalnym i testowym przepływie, aby testy odpowiadały docelowemu zachowaniu bazy. Wszystkie terminy świadome strefy czasowej; prezentacja czasu w `Europe/Warsaw`.
- **Moduły domenowe:** `core` (konfiguracja strony, nawigacja, SEO), `sports` (sekcje, zespoły i jeden źródłowy grafik), `news`, `achievements`, `events` (na D0 strony i szkice; zapisy dopiero w późniejszej fazie), `accounts` (role i zakresy uprawnień). Moduły osób/zawodników oraz zapisów nie wchodzą do D0. System płatności nie będzie rozwijany.
- **Redakcja:** wersjonowane/draftowe treści; tylko opublikowane rekordy mogą zasilać publiczne widoki, wyszukiwarkę i mapę strony. Wspólne fakty strukturalne, np. termin treningu, nie mogą być ręcznie dublowane między stronami.
- **Uprawnienia:** grupy i jawne przypisania zakresu do sekcji/treści; domyślna odmowa. Testować listy, szczegóły, edycję, POST i podgląd szkicu, a nie tylko ukrycie elementu menu.
- **Zasoby:** publiczne zatwierdzone media oddzielić od przyszłych plików prywatnych; walidować typ/rozmiar uploadu. Nie pobierać masowo mediów z WordPressa.
- **Konfiguracja i CI:** sekrety wyłącznie przez środowisko, `.env.example` bez wartości poufnych, idempotentne fikcyjne dane demo, tworzenie administratora poleceniem interaktywnym, migracje i testy w CI. Nie dodawać usług, hostingu ani integracji produkcyjnych na tym etapie.

### Proponowany układ plików

```text
manage.py
config/                 # settings, urls, ASGI/WSGI
apps/
  core/
  sports/
  news/
  achievements/
  events/
  accounts/
templates/
static/                 # CSS, JS, lokalne zatwierdzone zasoby
media/                  # lokalnie; ignorowane w Git
tests/                  # testy integracyjne i przekrojowe
requirements/           # przypięte zależności bazowe i developerskie
.env.example
```

Nazwy aplikacji i rozdzielenie katalogów należy ostatecznie dopasować do generatora Wagtail w D01; nie warto tworzyć pustych modułów dla późniejszych funkcji.

## Zależności i lokalne uruchamianie

**Zależności obecne:** brak.
**Zależności proponowane:** przypięte wersje Django 5.2 LTS i Wagtail 7.4 LTS, sterownik PostgreSQL zgodny z wybraną konfiguracją, oraz minimalne narzędzia testowe/lintujące wybrane w D01. Nie dodawać frameworka JS, narzędzi analitycznych ani wysyłki maili na potrzeby demo. Żadna faza nie dodaje obsługi płatności.

Po przygotowaniu aplikacji w D01, przewidywany lokalny przepływ Windows PowerShell:

```powershell
uv venv --python 3.13 .venv
.\.venv\Scripts\Activate.ps1
uv pip install --requirement requirements\dev.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Wymaga to uprzedniego utworzenia plików D01, działającego CPythona 3.13, lokalnego PostgreSQL i przygotowania lokalnego `.env`; komend seed oraz plików zależności jeszcze nie ma, więc powyższe to kontrakt do wdrożenia, a nie komendy wykonane w tym audycie. Po utworzeniu projektu wymagane komendy walidacyjne powinny obejmować co najmniej `python manage.py check`, kontrolę brakujących migracji, testy aplikacji i lint przypięty w manifeście. Nie uruchamiano instalacji ani usług.

## Plan realizacji i bramki akceptacyjne

| Etap | Zakres i kryterium przejścia |
|---|---|
| **D00 — ocena** | Ten raport: stan repo, decyzja stosu, układ, ryzyka, zależności i kolejne etapy. Nie zmienia aplikacji ani środowiska produkcyjnego. |
| **D01 — fundament** | Powtarzalny lokalny start aplikacji i PostgreSQL, logowanie do admina bez domyślnych haseł, migracje, sprawdzenie health, idempotentny seed wyłącznie z danymi fikcyjnymi, testy oraz instrukcja startu. |
| **D02 — kierunek wizualny** | Strona główna i jedna strona sekcji na desktopie i telefonie; responsywność, dostępność, zatwierdzone materiały oraz akceptacja właściciela dla hierarchii, gęstości kart i języka wizualnego przed D03. |
| **D03 — strony publiczne** | Działające strony sportów i wspólnego grafiku, aktualności, sukcesów/drużyn, klub/dołączenie, partnerzy, kontakt oraz placeholder turniejów; kluczowe ścieżki PL/EN bez mylącego fallbacku. Zapisy pozostają nieaktywne. |
| **D04 — CMS/admin** | CRUD i publikacja treści, dashboard z rzeczywistymi licznikami, role i uprawnienia zakresowe, szkice wydarzeń; publikacja zmienia widok publiczny, a formularze zapisów pozostają wyłączone. |
| **D05 — QA demo** | Testy end-to-end, prywatność szkiców, odmowa dostępu poza zakresem, sprawdzenie linków, responsywności 390/768/1440, klawiatury, kontrastu i dostępności; raport rzeczywistych komend i ograniczeń. |
| **D06 — niezależny przegląd i akceptacja** | Usunięcie istotnych usterek, notatki wydania, demo lub walkthrough i formalna akceptacja D0. |
| **D07 — zapisy turniejowe** | Osobny etap po akceptacji D0: zatwierdzone zasady turnieju, formularze i minimalny zakres danych, limity/miejsca, lista oczekujących, role organizatorów, ochrona i retencja danych oraz testy. Bez obsługi płatności. |

Warunki blokujące odbiór D0 obejmują krytyczne problemy bezpieczeństwa lub funkcjonalności, wyciek szkiców/prywatnych danych, przypadkowo aktywne formularze zapisów albo brak powtarzalnego uruchomienia. Cele użytkowe to m.in. odnalezienie pierwszego treningu w teście w mniej niż 60 sekund i publikacja aktualności przez osobę nietechniczną w mniej niż 5 minut.

## Założenia, ryzyka i blokery

1. **Położenie pakietu:** wymagane instrukcje są obecnie w `orion-codex-pack/`, a nie w katalogu głównym. Nie przenoszono ich, by zachować istniejące nieśledzone pliki. Przed D01 trzeba zdecydować, czy i jak scalić pakiet do standardowych ścieżek repozytorium; nie kopiować automatycznie nad istniejącymi plikami.
2. **Brak bazy Git:** nie ma commitów ani lokalnie dostępnej gałęzi bazowej, mimo skonfigurowanego `origin`. Nie tworzono gałęzi ani nie zmieniano zdalnego repozytorium. Ustal i przygotuj bazowy commit/gałąź przed właściwą implementacją zgodnie z polityką projektu.
3. **Środowisko:** nie potwierdzono działającego Pythona 3.13 ani PostgreSQL. Launcher `py` jest nieobecny, a alias `python` wskazuje na WindowsApps. Nie instalowano runtime'u ani bazy.
4. **Marka i media:** potrzebne zatwierdzone warianty logo, dokładne tokeny kolorów, prawa do fotografii i zgoda zarządu. Dostarczony JPEG ma niski kontrast przy podglądzie na białym tle.
5. **Treść i właściciele:** trzeba zweryfikować aktualne nazwy sekcji, harmonogramy, koszty, kontakty funkcyjne, partnerów, sukcesy/źródła i dostępność wersji angielskich. Potrzebni są właściciel akceptacji produktu, redaktorzy i osoba technicznie odpowiedzialna.
6. **Hostowanie:** hosting, umowy z procesorami, staging i strategia wdrożenia nie są wybrane. Nie można zakładać, że obecny hosting WordPress obsłuży Python/PostgreSQL.
7. **Brak produkcyjnej zgody:** dokumentacja nie daje zgody na zmianę WordPressa, DNS, publikację publicznego stagingu ani zbieranie danych. Te obszary pozostają poza tym planem.

## Wykonane sprawdzenia

- Przeczytano `orion-codex-pack/AGENTS.md`, `prompts/00-start.md`, `START-HERE.md` oraz wszystkie pliki `orion-codex-pack/docs/orion/00–08`.
- Sprawdzono drzewo plików, status Git, konfigurację `origin`, dostępne gałęzie i log. Brak commitów potwierdzono komunikatem Git; nie ma testów/builda do uruchomienia.
- Sprawdzono dostępność poleceń Python: `py` nie znaleziono; `python.exe` rozwiązuje się do aliasu WindowsApps. Nie wykonano testów, builda, linta, instalacji zależności ani migracji — w repo nie ma aplikacji.
- W ramach D00 nie dokonano żadnych zmian w kodzie, logo, pakiecie dokumentacji, WordPressie, DNS ani produkcji. Jedynym utworzonym wtedy plikiem był ten raport.

## Rekomendowany następny krok

Zgodnie ze stanem D00 następnym krokiem było `prompts/01-foundation.md`. Zrealizowano je na gałęzi `feat/orion-foundation`; aktualny stan prac po D01 opisuje poniższy aneks.

## Aneks — wynik D01

- Utworzono fundament Wagtail/Django w `orion_site/`; użyto Python 3.13.12, Django 5.2.20 i Wagtail 7.4.5. Zgodność rodzin wersji potwierdzają [uwagi wydania Django 5.2](https://docs.djangoproject.com/en/5.2/releases/5.2/) i [tabela zgodności Wagtail 7.4](https://docs.wagtail.org/en/v7.4/releases/upgrading.html#compatible-django-python-versions); rozstrzygnięte dokładne wersje zapisano w `uv.lock`.
- Dodano lokalne SQLite, opcjonalny Compose/PostgreSQL, przykład konfiguracji bez sekretów, logowanie redakcyjne Wagtail, stronę startową CMS, healthcheck bazy i idempotentne fikcyjne seedowanie dostępne tylko przy `DJANGO_DEBUG=true`.
- Publiczny serwis jest tylko do odczytu, odpowiedzi otrzymują `X-Robots-Tag: noindex, nofollow`, a poczta jest wyłączona. W D01 nie dodano formularzy ani zapisów i nie przechowuje się danych zawodników; płatności pozostają poza zakresem na stałe.
- Kontrole zakończone powodzeniem: `uv sync --locked`, `manage.py check`, `makemigrations --check --dry-run`, 8 testów aplikacji i `ruff check .`; seed uruchomiono dwukrotnie. Smoke test HTTP potwierdził stronę i healthcheck `200`, przekierowanie niezalogowanego panelu do logowania `302` oraz odmowę publicznego `POST` `405`.
- `docker compose config --quiet` przechodzi, ale nie wykonano migracji/testów na PostgreSQL, ponieważ Docker Desktop daemon nie działa. Nie utworzono konta administratora, nie uruchomiono usług produkcyjnych ani nie zmieniono WordPressa/DNS.

**Rekomendowany następny krok po D01:** D02 — kierunek wizualny. Wynik etapu opisuje poniższy aneks.

## Aneks — wynik D02

- Zbudowano responsywną stronę główną, indeks sportów i podstronę siatkówki w Wagtail; edytowalne treści i grafika pochodzą ze stron CMS, a seed pozostaje idempotentny.
- Dodano wspólny nagłówek i stopkę, menu desktopowe i mobilne, sekcje sportowe, neutralną informację o niepotwierdzonym grafiku, wyróżnione osiągnięcie oraz zapowiedź turniejów. W D02 nie uruchomiono zapisów, formularzy ani członkostw; system płatności nie jest planowany.
- Dostarczone logo JPEG pozostawiono bez zmian; strona używa odrębnego PNG do prezentacji na niebieskim tle. Zdjęcia z aktualnych stron klubu są lokalnymi zasobami demo, a ich wersje wyświetlane na stronie są generowane do WebP (`quality=84`).
- Bazowy niebieski `#0047b5` odczytano z CSS aktualnej strony, a granat i tęczowe akcenty zastosowano oszczędnie. To dopasowanie do istniejącej witryny, nie formalnie zatwierdzona księga identyfikacji.
- Przegląd przeglądarkowy potwierdził stronę główną i siatkówkę oraz brak poziomego przewijania przy szerokości 390, 768 i 1440 px; na telefonie menu można rozwinąć, a na desktopie nawigacja jest widoczna. W trakcie kontroli poprawiono błąd ukrywający menu desktopowe.
- Kontrole D02 przechodzą: seed demo, `makemigrations --check --dry-run`, `manage.py check`, 10 testów aplikacji `home` i `ruff check .`. W przeglądarce lokalne grafiki WebP ładują się prawidłowo. Docker Desktop nadal nie działa, więc PostgreSQL nie był weryfikowany.
- Dodano `export_static_preview`: eksportuje tylko opublikowane/publiczne strony Wagtail, przepisuje linki pod `/orion-dev/site-preview/` i kopiuje wymagane zasoby. Test sprawdza adresy, obrazy i brak dostępu do CMS-a w podglądzie. CI buduje również taki eksport.
- Statyczny podgląd opublikowano na [GitHub Pages](https://amiskiewiczpl.github.io/orion-dev/site-preview/); sprawdzono publicznie stronę główną, podstronę siatkówki, CSS, obrazy i zachowanie menu w przeglądarce przy szerokościach 390, 768 i 1440 px. CI dla commita `ecc66fe` zakończyło się sukcesem.
- Właściciel wstępnie zaakceptował kierunek D02 i poprosił o usunięcie dekoracyjnych monogramów „O”. Usunięto plakietkę ze zdjęć, a znacznik grafiku zastąpiono liczbą czterech sekcji; oficjalne logo pozostaje bez zmian.
- Właściciel potwierdził cztery obecne sekcje: squash, siatkówka, badminton i tenis. Osobna lista informacji do dostarczenia znajduje się w [content-checklist.md](./content-checklist.md); brakujących danych nie należy uzupełniać domysłami.
- Podgląd po usunięciu plakietki opublikowano na GitHub Pages w commicie `8c6e7a7`; bieżąca aktualizacja zastępuje dekoracyjny monogram oznaczeniem „04 / SEKCJE ORIONA”. Lokalnie sprawdzono układ strony przy szerokościach 390, 768 i 1440 px. Testy aplikacji, Django check, migracje, Ruff, CI i poprzednie wdrożenie Pages zakończyły się powodzeniem.
- Rejestr zasobów w `docs/orion/assets.md` opisuje źródła i alty. Użytkownik potwierdził zgodę na publiczne pokazanie zdjęć w demo; nie weryfikowano odrębnych licencji ani zgód osób na zdjęciach, przed szerszym wykorzystaniem produkcyjnym trzeba potwierdzić ich zakres.
- Udostępniany podgląd pozostaje statyczny i bez CMS-a. Nie zmieniano WordPressa, DNS ani produkcji.

## Aneks — rozpoczęcie D03

- Właściciel przekazał podstawowe godziny, poziomy i sposób pierwszej wizyty dla czterech sekcji. Dni i miejsca części treningów uzupełniono z publicznej, dotychczasowej strony klubu; przed użyciem produkcyjnym należy potwierdzić ich aktualność. Wspólne wskazówki sprzętowe są ogólne i nie obiecują wypożyczenia.
- Dodano edytowalne w Wagtail podstrony squasha, siatkówki, badmintona i tenisa oraz lokalne zdjęcia z publicznych materiałów klubu.
- Dodano archiwum aktualności z czterema skróconymi, datowanymi relacjami z 2025–2026 i odnośnikami do źródeł, archiwum sukcesów z historią Dragon Balls Kraków Cup 2024 oraz stronę turniejów bez aktywnych zapisów. Profile zawodników pozostają na później; płatności nie będą wdrażane.
- W stopce dodano publiczny e-mail oraz oficjalne profile Facebook i Instagram. Wagtail umożliwia redakcję i publikację stron; rozbudowa panelu, dashboardu i ról redakcyjnych pozostaje w D04.
- Testy `home` (12), `manage.py check`, kontrola migracji, Ruff i `git diff --check` przechodzą. Eksport statyczny generuje 14 stron i 12 zasobów.

**Następny krok:** właściciel powinien sprawdzić godziny i miejsca zaciągnięte z publicznych stron oraz treści D03 w podglądzie. Potem można uzupełniać kolejne materiały przez Wagtail; zapisy turniejowe pozostają poza D03.

## Aneks — wynik D04

- Rozbudowano Wagtail o wspólny grafik z terminami tygodniowymi i wyjątkami; rekordy są publiczne dopiero po potwierdzeniu przez klub. Niepotwierdzone godziny i miejsca pozostają ukryte.
- Dodano indeksy i typy treści do aktualności, sukcesów, drużyn, partnerów i stron informacyjnych. Drużyny i partnerzy mają dodatkową bramkę zatwierdzenia; niezatwierdzone strony nie są serwowane ani uwzględniane w eksporcie statycznym.
- Panel redakcyjny pokazuje liczniki zakresowe i skróty zależne od uprawnień. Utworzono grupy treści, publikacji, szkiców turniejów oraz oddzielnych koordynatorów czterech sekcji. Seed tworzy grupy idempotentnie, ale nie tworzy kont ani haseł.
- Redaktor treści może edytować treści w przypisanych indeksach bez publikacji; redaktor turniejów może tworzyć wyłącznie szkice; koordynator ma prawa do własnej sekcji. Wagtail egzekwuje zakres na zapytaniach i akcjach; testy obejmują bezpośrednie GET i POST poza zakresem. Szkic turnieju jest niedostępny publicznie.
- Dodano instrukcję obsługi i weryfikacji ról w [admin-guide.md](./admin-guide.md). Demo nadal nie obsługuje zgłoszeń, danych uczestników, członkostw, płatności ani poczty.
- Walidacja lokalna: `manage.py check`, `makemigrations --check --dry-run`, `manage.py test home` (**22 testy**), `ruff check .` i `git diff --check` zakończyły się powodzeniem. Testy obejmują zapis szkicu sukcesu przez redaktora i jego publikację przez publikującego, publikowanie aktualności, ukrywanie niepotwierdzonego grafiku, ograniczenia koordynatora i prywatność szkicu turnieju. Wygenerowano lokalny eksport statyczny: 18 stron i 12 zasobów. Nie przeprowadzono jeszcze ręcznego przeglądu interfejsu admina przez właściciela.

**Następny krok:** właściciel powinien przejrzeć dashboard Wagtail, formularze edycji grafiku oraz tworzenie szkicu turnieju na lokalnym demo. Po akceptacji można przejść do D05 — QA demo. Nie commitowano ani nie wypychano zmian w ramach D04.

## Aneks — wynik D05

- D05 walidacji lokalnej, smoke testów przeglądarkowych i ról zakończony. Szczegóły PASS/NOT RUN, ryzyka, reprodukcje i ograniczenia są w [demo-qa.md](./demo-qa.md).
- Właściciel zaakceptował demo wyłącznie po polsku; angielski odkładamy na później. Oryginalny wymóg PL/EN dla demo został jawnie zmieniony.
- Niezależny przegląd D06 wykrył dwa problemy P2: publiczny dostęp do mediów niezatwierdzonych drużyn oraz brak nowych godzin wyjątków grafiku w widokach. Oba poprawiono lokalnie; szczegóły i ponowna walidacja są w [demo-review.md](./demo-review.md) i [demo-qa.md](./demo-qa.md).
- Po poprawkach D06 oczekuje na niezależny ponowny odbiór. PostgreSQL nie był dostępny, a `check --deploy` zgłasza brak HSTS; te punkty pozostają do rozwiązania przed stagingiem. Nie ma wdrożenia, tagu ani zmian WordPressa/DNS.

## Aneks — planowanie D1

- Właściciel zaakceptował kontynuowanie po demo i wskazał, że płatności nigdy nie będą obsługiwane przez system; dopuszcza wyłącznie konfigurowalną informację o opłacie rozliczanej poza aplikacją.
- Backlog wymagań i otwartych decyzji: [d1-events-backlog.md](./d1-events-backlog.md). Proponowana architektura: [adr-003-event-registration.md](./adr-003-event-registration.md).
- Dodano nieaktywny konfigurator w CMS i migrację; formularzy ani kolekcji zgłoszeń nie ma. Właściciel doprecyzował termin V. TPP na 28–29 maja 2027; przed przyjmowaniem zgłoszeń pozostają do potwierdzenia miejsce, zasady kategorii/limitów, kolejka i rezygnacje oraz bramka prawna i hostingowa.
