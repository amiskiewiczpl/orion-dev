# ADR-003 — wspólna architektura zapisów turniejowych

- **Status:** proponowana; plan D1, bez implementacji.
- **Kontekst:** obecny `TournamentPage` jest publiczną stroną redakcyjną Wagtail. Trzy wydarzenia wymagają różnych, konfigurowalnych trybów; zgłoszenia i dane uczestników muszą pozostać prywatne. Właściciel wykluczył obsługę płatności, ale chce konfigurowalnej informacji o opłacie i rozliczeniu poza stroną.
- **Decyzja:** utrzymać `TournamentPage` jako kanoniczną stronę publiczną i miejsce edycji niesensytywnej konfiguracji wydarzenia. Kategorie są uporządkowanymi rekordami inline Wagtail. W późniejszym D1 wydzielić prywatne zgłoszenia i uczestników do modułu Django `events`, który będzie odwoływał się do istniejącej strony/kategorii, bez dublowania tytułu ani treści. Zgłoszenia/uczestników przechowywać w prywatnych tabelach, nigdy jako publiczne strony Wagtail.

## Model D1

- **TournamentPage w CMS:** dyscyplina, data początku/końca, miejsce, planowane okno zapisów i informacyjny tryb/opis opłaty. Te pola nie uruchamiają formularza.
- **TournamentCategory w CMS:** kategoria, format (indywidualny/para/drużyna), poziom, limit, plan listy oczekujących i opcjonalne zgłoszenia osób bez drużyny/pary. Limit interpretuje się zgodnie z formatem.
- **Event configuration w przyszłym `events`:** egzekwowany status przyjmowania zgłoszeń i relacja z opublikowaną stroną/kategorią; nie powiela pól redakcyjnych.
- **Registration:** zgłoszenie, stan, klucz idempotencji, czas i audyt działań; nie zawiera statusu płatności ani danych transakcji.
- **Entrant:** minimalne dane osoby powiązanej ze zgłoszeniem. Dane kontaktowe tylko gdy zatwierdzony cel ich wymaga. Brak publicznych profili/rosterów.
- **Waitlist:** stan kolejki powiązany z kategorią i zatwierdzoną regułą awansu; ręczne zarządzanie jako propozycja startowa, do potwierdzenia.
- **Fee disclosure:** wyłącznie treść informacyjna: bezpłatny udział lub organizatorski opis kwoty i rozliczenia poza aplikacją. Brak Payment modelu, bramki, statusu wpłaty, dowodów i rozliczeń.

Nie tworzyć drugiego źródła prawdy dla daty i miejsca. Jeżeli po potwierdzeniu reguł potrzebny będzie zakres wielodniowy, rozbudować pola strony Wagtail w migracji, nie duplikować ich w prywatnej konfiguracji.

## Ochrona i spójność

1. Otwarty formularz wymaga jednocześnie opublikowanej strony, zatwierdzonej konfiguracji, stanu `open` oraz bieżącego czasu w oknie zapisów. Warunek egzekwuje backend.
2. Przyjęcie miejsca odbywa się w transakcji PostgreSQL z blokadą/ograniczeniem dla kategorii i idempotencją; licznik w UI nie jest źródłem prawdy. SQLite pozostaje lokalną bazą demo i nie potwierdza bezpiecznej współbieżności.
3. Stany wydarzenia: szkic, ogłoszone, otwarte, zamknięte, zakończone, odwołane. Proponowane stany zgłoszenia: oczekujące na potwierdzenie kontaktu, potwierdzone, lista oczekujących, anulowane, wygasłe. Brak stanu „oczekuje na płatność”. Przejścia i terminy wygaśnięcia wymagają dopasowania do zasad wydarzenia.
4. Role organizatorów mają zakres przypisany do edycji; dostęp do widoku, akcji i eksportu testuje się osobno. Eksport prywatny wymaga uprawnienia, audytu i ochrony przed formułami CSV.
5. Potwierdzenia i zmiany wysyła się pojedynczo, minimalną treścią, bez list odbiorców. W lokalnym demo poczta pozostaje wyłączona; produkcja wymaga zatwierdzonego dostawcy i testów ponawiania.
6. Pełna data urodzenia, zdrowie, orientacja, zgody marketingowe i zgody wizerunkowe nie są polami domyślnymi. Uczestnicy są pełnoletni; minimalna metoda sprawdzenia wieku wymaga zatwierdzenia.
7. Podstawa prawna, treść informacji, retencja, obsługa praw osób, obowiązek art. 14 przy zgłoszeniu składu przez kapitana oraz ocena art. 9/DPIA są bramką administratora danych i prawnika; nie zastępuje ich checkbox ani kod.

## Rozważone warianty

| Wariant | Decyzja | Powód |
|---|---|---|
| Każdy turniej z osobnym formularzem i tabelami | Odrzucony | Powiela błędy walidacji i pojemności, komplikuje role i utrzymanie. |
| Dane zgłoszeń jako strony Wagtail | Odrzucony | Treści redakcyjne i prywatne rekordy mają inne uprawnienia, cykl życia i ryzyko ujawnienia. |
| Jedna konfiguracja wspólna, tryby/kategorie per edycja | Rekomendowany | Zachowuje wspólny bezpieczny przebieg, pozwala ustawiać squash jako singiel, badminton jako pary i siatkówkę jako drużyny bez kopiowania aplikacji. |
| Integracja płatności lub rejestr wpłat | Wykluczony | Właściciel zdecydował, że płatności nigdy nie będą wdrażane. Wymaganie dotyczy tylko informacyjnego bloku ustawianego przez organizatora. |

## Konsekwencje i warunki

- Pierwszy, nieaktywny przyrost konfiguratora znajduje się przy `TournamentPage` w CMS. Dalsza część D1 wymaga modułu `events`, migracji i odrębnych testów uprawnień; nie przyjmuje się zgłoszeń przed zamknięciem wymagań oraz akceptacją prywatności.
- Publiczne otwarcie zapisów nie może działać na SQLite ani w obecnym demo. Produkcja wymaga PostgreSQL, TLS/HSTS, stabilnej poczty, backupu/restore, kontroli dostawców i audytu.
- Dla drużyn TPP właściciel potwierdził wpisywanie składu przez kapitana. Przed implementacją trzeba opracować przekazanie informacji każdej osobie i ograniczyć zakres danych osób trzecich.
- Właściciel doprecyzował termin V. TPP na 28–29 maja 2027 (piątek–sobota; rok przyjęto z kontekstu pytania). Miejsce i okno zapisów pozostają nieustalone.
- Przy niedotrzymaniu bramki prawnej/technicznej użyć zweryfikowanego narzędzia zewnętrznego albo zatwierdzonego kontaktu organizatora; nie uruchamiać niezweryfikowanego formularza.
- Moduł członkostwa pozostaje osobnym D2 i nie może automatycznie przejmować danych zgłoszeń.

Powiązany backlog i macierz konfiguracji: [d1-events-backlog.md](./d1-events-backlog.md).
