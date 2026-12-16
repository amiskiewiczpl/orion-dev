# D05 — raport QA demo

Data: 2026-12-13  
Zakres: lokalne demo Orion Poznań 2.0, Django/Wagtail, SQLite.  
Decyzja: **D05 zakończone; demo jest gotowe do niezależnego przeglądu D06.** Właściciel zaakceptował demo wyłącznie po polsku; angielski zostaje odłożony na później. To zmienia zakres językowy demo, nie oznacza gotowości produkcyjnej.

## Podsumowanie wyników

| Obszar | Status | Wynik / ograniczenie |
|---|---|---|
| Django, migracje, Ruff | **PASS** | `check` bez błędów; `makemigrations --check --dry-run` bez zmian; `ruff check .` i `git diff --check` przechodzą. |
| Testy aplikacji | **PASS** | `manage.py test home`: 25 testów. Obejmują m.in. publikację treści, zapis grafiku przez koordynatora, zakresy ról, prywatny szkic turnieju i blokadę publicznych POST. |
| Migracja i dane demo | **PASS** | `migrate --noinput`: brak oczekujących migracji. `seed_demo` uruchomiono dwa razy; strony i role pozostają idempotentne. Seed nie tworzy kont. |
| E2E treści i role | **PASS** | Testy Django potwierdzają szkic i publikację aktualności/sukcesu, zmianę i publikację terminu przez koordynatora oraz brak dostępu do strony innej sekcji. |
| Prywatność i zgłoszenia | **PASS** | Nieopublikowany szkic turnieju zwraca publicznie 404. Publiczne `POST` na `/`, `/turnieje/` i `/zapisy/` zwracają 405. Indeksy drużyn i partnerów nie ujawniają niezatwierdzonych treści. |
| Trasy i responsywność | **PASS** | 15 tras sprawdzono przy szerokościach 390, 768 i 1440 px — 45 odpowiedzi 200, bez poziomego overflow. Sprawdzono też 18 unikalnych linków wewnętrznych; bez błędów. |
| Podstawy dostępności | **PASS — kontrola częściowa** | Na 15 trasach po jednym `h1` i `main`, brak obrazów bez atrybutu `alt`. Pierwszy Tab przenosi do skip-linku; Enter otwiera menu mobilne i udostępnia linki. |
| Kontrast | **PASS — próbki** | Obliczone przykładowe pary: tekst podstawowy 15,14:1; tekst pomocniczy 5,47:1; link niebieski na białym 8,18:1; biel na niebieskim pasku 10,06:1; CTA 16,04:1. To nie jest pełny audyt wszystkich stanów ani pikseli gradientów. |
| Sekrety i dane uczestników | **PASS — ograniczona kontrola** | W śledzonych plikach nie znaleziono typowych wzorców kluczy prywatnych ani tokenów; śledzony jest tylko `.env.example`, nie lokalny `.env`. Baza ma 0 użytkowników; demo nie zawiera zapisów, członkostw ani modeli uczestników. To nie zastępuje dedykowanego skanera ani przeglądu praw do materiałów. |
| Konta lokalne | **PASS** | Konto administratora utworzone do przeglądu zostało usunięte. Po czyszczeniu baza zawiera 0 użytkowników i 0 superuserów. |
| Czysty klon / odtworzenie zależności | **NOT RUN** | Kontrole wykonano w istniejącym środowisku roboczym. Nie odtwarzano zależności, bo manifesty się nie zmieniły i wszystkie narzędzia były dostępne. |
| PostgreSQL | **NOT RUN** | Docker Engine nie działa, a `.env` nie zawiera `DATABASE_PASSWORD`. Nie dopisywano hasła ani nie zmieniano konfiguracji użytkownika. |
| Axe / pełny audyt czytnika ekranu | **NOT RUN** | Nie ma skonfigurowanego automatycznego narzędzia a11y. Kontrole semantyki i klawiatury są ograniczonym smoke testem. |
| LCP / CLS i urządzenia fizyczne | **NOT RUN** | Nie mierzono wydajności laboratoryjnej ani na urządzeniach mobilnych. Widoki 390/768/1440 to emulowane szerokości przeglądarki. |
| Zewnętrzne linki i GitHub Actions | **NOT RUN** | Sprawdzono linki wewnętrzne. Nie uruchamiano CI zdalnie ani nie wdrażano zmian. |

### Rzeczywiste komendy

```powershell
uv run --env-file .env python orion_site\manage.py check
uv run --env-file .env python orion_site\manage.py makemigrations --check --dry-run
uv run --env-file .env python orion_site\manage.py migrate --noinput
uv run --env-file .env python orion_site\manage.py test home
uv run --env-file .env python orion_site\manage.py seed_demo
uv run --env-file .env python orion_site\manage.py seed_demo
uv run ruff check .
git diff --check
```

Wszystkie powyższe kontrole zakończyły się powodzeniem. `manage.py test` uruchomione bez etykiety aplikacji zwróciło **0 testów**, więc za wynik testów przyjęto udokumentowaną komendę `manage.py test home`, identyczną z używaną w CI. Nie należy traktować nieopisanego wywołania jako potwierdzenia testów.

`manage.py check --deploy` przy `DJANGO_DEBUG=false` zgłosiło jedno ostrzeżenie `security.W004`: brak `SECURE_HSTS_SECONDS`. HSTS należy skonfigurować i zweryfikować przed stagingiem z TLS, po wyborze domeny i infrastruktury; lokalnego demo nie wystawiać poza `127.0.0.1`.

## Otwarte ustalenia

### D05-01 — zamknięte: demo wyłącznie po polsku

- **Oczekiwane:** zgodnie z kryterium D0, nawigacja PL/EN i równoważne kluczowe strony w obu językach.
- **Rzeczywiste:** `EN` w nagłówku i menu mobilnym jest nieaktywne (`aria-disabled="true"`); treść jest po polsku.
- **Reprodukcja:** otwórz stronę główną i menu; wybierz oznaczenie `EN`.
- **Decyzja właściciela (2026-12-13):** akceptuje demo tylko po polsku; angielski później.
- **Status:** zamknięte dla D0 po zmianie zakresu. Przełącznik EN pozostaje jawnie nieaktywnym oznaczeniem, nie działającą funkcją.

### D05-02 — P2 przed stagingiem: brak HSTS

- **Oczekiwane:** zabezpieczenia właściwe dla wybranej domeny HTTPS.
- **Rzeczywiste:** kontrola wdrożeniowa zgłasza brak `SECURE_HSTS_SECONDS`.
- **Status:** odłożone do wyboru hostingu i domeny; nie wdrażano przypadkowej polityki HSTS dla nieustalonego środowiska.

### Informacja o odkrywaniu testów

`python manage.py test` bez wskazania aplikacji znalazło 0 testów w repozytorium. README i CI wskazują jawnie `python manage.py test home`, które uruchomiło pełne 25 testów. Przy ręcznych kontrolach należy używać wskazanej etykiety.

## Zrzuty ekranu

- [Strona główna — desktop](./demo-qa-home-desktop.png)
- [Strona główna — mobile](./demo-qa-home-mobile.png)

Zrzuty pokazują lokalne demo, nie wersję produkcyjną. Nie wykonywano wdrożenia, nie zmieniano WordPressa ani DNS, nie dodano prawdziwych danych osób i nie włączono formularzy, poczty, członkostw ani płatności.

## Uzupełnienie po przeglądzie D06

Niezależny przegląd wskazał dwie usterki P2; obie poprawiono lokalnie:

- Bezpośrednie URL-e mediów nie udostępniają już anonimowo plików niezatwierdzonych drużyn. W trybie lokalnego demo publiczne są obrazy używane przez opublikowane treści, a staff może podglądać media. Test obejmuje oryginał publiczny, jego miniaturę Wagtail oraz bezpośredni URL zdjęcia niezatwierdzonej strony.
- Wyjątki grafiku pokazują nowy przedział godzinowy zarówno na stronie sekcji, jak i we wspólnym grafiku; test sprawdza oba widoki.

Po poprawkach `manage.py test home` przechodzi (**25 testów**), podobnie `manage.py check`, `makemigrations --check --dry-run`, `ruff check .` i `git diff --check`. Publiczny URL miniatury został dodatkowo sprawdzony lokalnym klientem Django (HTTP 200).

**Ograniczenie:** kontrola mediów dotyczy widoku serwującego `/media/` przez Django. Przed stagingiem trzeba skonfigurować analogiczną politykę w wybranym magazynie/CDN; tryb `DEBUG=False` nie serwuje mediów przez tę ścieżkę. PostgreSQL pozostaje nieweryfikowany, a HSTS wymaga domeny/TLS. D06 wymaga ponownego niezależnego odbioru po poprawkach; nie oznaczono go jako formalnie zaakceptowanego.

Przebieg prezentacji, notatki wydania i ograniczenia: [demo-review.md](./demo-review.md). Nie wdrażano, nie tagowano i nie wypychano zmian; potrzebna jest osobna zgoda właściciela.
