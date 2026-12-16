# D1 — plan zapisów turniejowych

**Status:** warsztat i backlog; brak zgody na zbieranie zgłoszeń produkcyjnych.  
**Zakres:** plan wspólnego systemu zgłoszeń dla Tęczowego Pucharu Polski, G.O.A.T. Cup i PaletCup.  
**Poza zakresem:** obsługa płatności, zarządzanie członkostwem, rzeczywiste formularze i dane uczestników.

Właściciel uznał obecne demo za wystarczające i polecił kontynuować. Traktuję to jako zgodę na **planowanie D1**, nie jako zgodę na wdrożenie formularzy, publikację ani produkcyjne przetwarzanie danych.

## Potwierdzone decyzje właściciela

| Wydarzenie | Potwierdzony format | Dane edycji | Otwarte decyzje |
|---|---|---|---|
| V. Tęczowy Puchar Polski | Siatkówka; zgłoszenie drużyny przez kapitana; kapitan podaje skład. | 28–29 maja 2027 (piątek–sobota), doprecyzowane przez właściciela; rok 2027 wynika z poprzedniego pytania. | Brak miejsca, okna zapisów, kategorii/poziomów i limitów. Wolni zawodnicy nie są jeszcze zatwierdzeni. |
| G.O.A.T. Cup | Squash; zgłoszenie indywidualne. | Termin i miejsce nieustalone. | Poziomy/kategorie, okno zapisów, limity, oczekiwanie i rezygnacje. |
| PaletCup | Badminton; pary. | Termin i miejsce nieustalone. | Czy dopuścić singiel, osoby bez pary lub dobieranie par; kategorie/poziomy i limity. |
| Inne turnieje | Organizator ma móc utworzyć wydarzenie i konfigurować typowe zasady. | Bez dodatkowych zatwierdzonych edycji. | Zakres dostępnych trybów zgłoszeń i kategorii. |

- Osoby małoletnie nie mogą uczestniczyć.
- Poziomy, kategorie, limity i lista oczekujących mają być ustalane indywidualnie dla turnieju.
- Zasady rezygnacji i anulowania pozostają do ustalenia.
- Płatności w systemie są wykluczone. Organizator ma móc wybrać, czy wydarzenie jest bezpłatne, oraz opisać informację o opłacie i jej rozliczeniu poza stroną; informacja ma być widoczna przy końcu formularza.
- Historia 2026 jest źródłem historycznym, nie obowiązującymi zasadami. Nie kopiować z niej dat, cen, kategorii ani limitów.

## Model konfiguracji wydarzenia

Organizator powinien konfigurować reguły per edycja i kategorię, zamiast wymagać osobnego kodu formularza dla każdego turnieju.

| Ustawienie | Zakres |
|---|---|
| Edycja | Nazwa, dyscyplina, rok/edycja, publiczny opis, regulamin, miejsce i daty. |
| Publikacja i zapisy | Szkic / ogłoszony / otwarty / zamknięty / zakończony / odwołany; otwarcie i zamknięcie zapisów egzekwowane po stronie serwera. |
| Tryb zgłoszenia | Indywidualny, drużyna, para; wolny zawodnik/dobieranie oraz osoby towarzyszące tylko po osobnym zatwierdzeniu dla wydarzenia. |
| Kategorie | Konfigurowalne poziomy/kategorie; każda z własnym limitem i jednostką miejsca (osoba, para lub drużyna). |
| Limit i oczekiwanie | Limit per kategoria; jawnie wybrana lista oczekujących i sposób awansu. Bez domyślnego automatycznego przydzielania miejsca. |
| Wiek | Udział wyłącznie osób pełnoletnich. Nie zbierać pełnej daty urodzenia bez wykazanej konieczności; metoda potwierdzenia 18+ do zatwierdzenia. |
| Rezygnacje | Zasady zastępstw, zwolnienia miejsca i anulowania ustalane per wydarzenie. |
| Informacja o opłacie | Brak opłaty albo zatwierdzona kwota i instrukcja rozliczenia poza systemem. To treść informacyjna, nie status ani obsługa płatności. |

### Pierwszy przyrost CMS

W demo konfiguracja jest edytowana na szkicu strony turnieju w Wagtail. Obejmuje dyscyplinę, zakres dat, miejsce, planowane okno zapisów, tryb i opis opłaty oraz kategorie z formatem, poziomem, limitem, planem kolejki i flagą zgłoszeń bez drużyny/pary. Wartości te nie otwierają formularza ani nie zapisują zgłoszeń.

## Status D1

- **Konfiguracja CMS:** zaimplementowana jako pierwszy nieaktywny przyrost; test obejmuje zapis szkicu z kategorią i ustawieniami.
- **Prywatne zgłoszenia, wysyłka poczty i realne limity:** niezaimplementowane.
- **Warunek dalszego wdrożenia:** zamknięcie zasad edycji oraz zatwierdzenie prywatności, hostingu i bezpieczeństwa.
- **Walidacja konfiguratora:** `manage.py test home` — 28 testów; `manage.py check`, kontrola migracji, Ruff i `git diff --check` — powodzenie. Migracja konfiguratora została zastosowana lokalnie.

## Proponowany przebieg

1. Uprawniony organizator tworzy szkic edycji i ustawia dyscyplinę, tryby, kategorie, limity, terminy, miejsce, zasady oraz informację o opłacie.
2. Opublikowana strona wydarzenia pokazuje stan i regulamin. Zgłoszenie jest dostępne wyłącznie, gdy edycja jest opublikowana, zatwierdzona do zapisów i mieści się w oknie zapisów.
3. Formularz pokazuje tylko pola potrzebne danemu trybowi. Przy TPP kapitan wprowadza skład; dokładny obowiązek poinformowania członków drużyny jest blockerem prawnym.
4. Zapis i przydział miejsca są wykonywane atomowo. Jeśli kategoria jest pełna, wynik wynika z zatwierdzonej polityki kolejki, a nie z licznika w przeglądarce.
5. Uczestnik dostaje minimalną wiadomość transakcyjną. Sposób i moment weryfikacji adresu oraz treści wiadomości wymagają zatwierdzenia przed implementacją.
6. Organizator zarządza wyłącznie przypisanymi wydarzeniami: przegląda zgłoszenia, zmienia dozwolone stany, obsługuje anulowania i kolejkę. Eksport danych jest ograniczony, audytowany i niepubliczny.

## Minimalizacja danych — propozycja do akceptacji prawnej

| Pole / kategoria | Cel roboczy | Rozstrzygnięcie |
|---|---|---|
| Imię i nazwisko uczestnika | Identyfikacja zgłoszonej osoby oraz skład drużyny/pary. | Podstawa prawna, zakres publikacji i okres przechowywania do zatwierdzenia przez administratora danych. Brak publicznego rosteru domyślnie. |
| E-mail kontaktowy zgłaszającego/kapitana | Potwierdzenie zgłoszenia i kontakt organizacyjny. | Podstawa, moment weryfikacji, okres retencji i odbiorcy do zatwierdzenia. |
| Nazwa drużyny/pary oraz kategoria | Organizacja rozgrywek i kontrola limitów. | Nie publikować nazwisk ani składu bez osobnej decyzji. |
| Potwierdzenie pełnoletności | Kontrola zasady „bez osób małoletnich”. | Preferować minimalne potwierdzenie 18+ zamiast pełnej daty urodzenia; sposób weryfikacji i podstawa wymagają decyzji. |
| Telefon | Brak wykazanego celu na teraz. | Nie zbierać domyślnie. |
| Zdrowie, orientacja, marketing, wizerunek | Niepotrzebne do zgłoszenia. | Nie zbierać w formularzu; ewentualne odrębne procesy wymagają osobnej oceny i nie mogą warunkować udziału bez podstawy. |
| Informacja o opłacie | Przekazanie instrukcji organizatora. | Publiczna treść wydarzenia; bez potwierdzenia wpłaty, dowodów, salda, numeru transakcji czy integracji płatniczej. |

Podstaw prawnych, okresów retencji ani zgodności z RODO nie ustala się przez samo wdrożenie checkboxa. Wymagana jest decyzja administratora danych i przegląd prawny. W TPP kapitan wprowadza dane osób trzecich — obowiązek informacyjny z art. 14 RODO i bezpieczny sposób przekazania informacji muszą być rozstrzygnięte przed przyjmowaniem zgłoszeń. Nie należy zbierać danych szczególnych kategorii ani wnioskować o orientacji uczestników.

## Backlog D1

| ID | Priorytet | Zadanie | Kryterium akceptacji / zależność |
|---|---|---|---|
| D1-01 | P0 | Zatwierdzić reguły każdej edycji | Znamy daty, miejsce, okno zapisów, kwalifikację, kategorie, jednostkę i limit miejsc, kolejkę, anulowanie, kwotę/informację o opłacie. Bez tego nie otwierać zapisów. |
| D1-02 | P0 | Zatwierdzić prywatność i pola | Administrator danych zatwierdza cele, podstawy, informację art. 13/14, retencję, wiek, odbiorców i procedurę praw osób. Bez opinii prawnej nie zbierać realnych danych. |
| D1-03 | P1 | Skonfigurować edycję i kategorie | Organizator tworzy szkic; ustawia dozwolony format per kategoria, limity, okno i publiczną informację o opłacie; szkic nie przyjmuje zgłoszeń. |
| D1-04 | P1 | Zbudować prywatny model zgłoszeń | Dane uczestników poza publicznymi stronami Wagtail; dostęp wyłącznie dla przypisanych organizatorów; brak API/listy publicznej. |
| D1-05 | P1 | Zaimplementować bezpieczny formularz i potwierdzanie kontaktu | Walidacja serwerowa, CSRF, limity antyspamowe, idempotencja, krótkotrwałe jednorazowe tokeny; nie zapisuje się danych w URL-ach ani logach. |
| D1-06 | P1 | Zapewnić limit miejsc i kolejkę | Transakcyjne przyjęcie ostatniego miejsca; równoległe próby nie przekraczają limitu; awans z kolejki zgodny z regułą edycji i audytowany. |
| D1-07 | P1 | Dodać role organizatorów i audyt | Każdy organizator widzi tylko przypisane wydarzenie; eksporty ograniczone i rejestrowane; akcje na zgłoszeniach pozostawiają ślad bez zapisywania payloadu. |
| D1-08 | P1 | Dodać komunikację transakcyjną | Bezpieczne potwierdzenia i zmiany statusu, idempotentne ponawianie, brak listy odbiorców w widocznej kopii; wysyłka wyłączona w lokalnym demo. |
| D1-09 | P0 | Przejść bramkę przedprodukcyjną | PostgreSQL, TLS/HSTS, backup i restore, hosting/procesorzy, retencja, testy współbieżności, obsługa incydentu i akceptacja klubu. |

## Testy akceptacyjne i blokery

- Ukryta, nieopublikowana, zamknięta lub odwołana edycja nie przyjmuje POST nawet przy ręcznym żądaniu.
- Równoległe zgłoszenia ostatniego miejsca nie przekraczają limitu; retry tego samego zgłoszenia nie tworzy duplikatu.
- Kategorie i jednostki limitów działają odrębnie; wejście do kolejki i awans nigdy nie obiecują miejsca bez zatwierdzonej reguły.
- Organizator nie może odczytać ani wyeksportować zgłoszeń innej edycji; próby IDOR, CSV injection, tokenów wygasłych/użytych i dostępu anonimowego kończą się odmową.
- Błąd poczty nie duplikuje zgłoszenia ani potwierdzenia; payload nie trafia do logów.
- Niepełnoletni nie mogą przejść zatwierdzonej walidacji; dokładna metoda musi być wcześniej określona.
- W systemie nie ma bramki, rekordu, statusu ani endpointu płatności. Wyświetlana jest wyłącznie konfiguracja informacyjna organizatora.

**Blokery:** brak miejsca i reguł TPP; nieustalone kategorie/limity/kolejka/rezygnacje dla edycji; brak podstaw i okresów retencji; obowiązek informacyjny dla składu TPP; brak potwierdzonej infrastruktury PostgreSQL, poczty, TLS i magazynu danych.

**Awaryjny wariant przy krótkim terminie:** użyć wyłącznie istniejącego, zatwierdzonego przez klub narzędzia zgłoszeń po weryfikacji dostawcy, informacji prywatności, limitów i uprawnień. Alternatywnie opublikować informację i zatwierdzony kontakt organizatora bez przyjmowania danych przez nową aplikację. Nie kopiować danych między systemami bez zatwierdzonego procesu.
