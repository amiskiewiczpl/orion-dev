# Panel redakcyjny Orion — instrukcja demo

Panel działa lokalnie pod adresem `http://127.0.0.1:8000/admin/`. Wymaga uruchomienia aplikacji, migracji i polecenia `seed_demo` zgodnie z [README](../../README.md).

## Konto i role

Seed tworzy grupy redakcyjne, ale nie tworzy użytkowników ani haseł. Administrator zakłada konta ręcznie i przypisuje użytkownikom odpowiednią grupę w panelu użytkowników Wagtail. Wszystkie grupy mają dostęp do panelu; zakres stron nadal ogranicza operacje.

| Grupa | Zakres |
|---|---|
| `Orion — redaktor treści` | Tworzenie i edycja aktualności, sukcesów, drużyn, partnerów i stron informacyjnych; bez publikowania. |
| `Orion — publikujący` | Tworzenie, edycja i publikacja stron w obrębie serwisu. |
| `Orion — szkice turniejów` | Tworzenie i edycja stron turniejów; bez publikowania. |
| `Orion — koordynator siatkówki` (analogicznie dla squasha, badmintona i tenisa) | Edycja i publikacja wyłącznie strony własnej sekcji, w tym jej grafiku. |

Przypisuj każdej osobie wyłącznie niezbędną grupę. Nie używaj kont administratora do codziennej redakcji. Uprawnienia demo nie oznaczają, że konta redakcyjne zostały już utworzone.

## Codzienna redakcja

1. Zaloguj się do `/admin/`. Panel Oriona pokazuje liczniki i skróty tylko dla stron dostępnych Twojej grupie.
2. Wybierz skrót, np. **Dodaj aktualność** albo **Dodaj sukces**. Uzupełnij tytuł, datę, zajawkę i treść. Zapisz szkic, aby wrócić do niego później; opublikuj dopiero po sprawdzeniu treści.
3. Aby zmienić trening, wybierz sekcję w **Zmień grafik sekcji**. Edytuj termin w sekcji terminów tygodniowych. Grafik staje się publiczny dopiero po zaznaczeniu **Potwierdzone przez klub** i publikacji strony. Niepotwierdzone zmiany pozostają niewidoczne publicznie.
4. Zmiany jednorazowe dodaj jako wyjątek do terminu. Przed potwierdzeniem wyjątku musi być potwierdzony termin tygodniowy.
5. Drużyny i partnerzy wymagają dodatkowego zatwierdzenia pola **Zatwierdzone do publikacji**. Samo opublikowanie strony nie wystarcza do pokazania jej publicznie. Umieszczaj wyłącznie zatwierdzone informacje i materiały. W lokalnym demo bezpośredni dostęp do plików mediów jest ograniczony do obrazów używanych przez widoczne strony; staff może podglądać szkice.
6. Do wycofania opublikowanej treści użyj dostępnej w Wagtail akcji cofnięcia publikacji. Sprawdź stronę publiczną po każdej publikacji lub zmianie.

## Szkic turnieju i granice demo

Użyj **Utwórz szkic turnieju**, uzupełnij treść informacyjną i zapisz jako szkic. W konfiguracji możesz ustawić dyscyplinę, zakres dat, planowane okno zapisów, grafikę wydarzenia z tekstem alternatywnym, kategorie, format (singiel/para/drużyna), poziom, limit, plan listy oczekujących i informację o opłacie rozliczanej poza stroną. Dopuszczanie osób bez drużyny/pary ustawiaj wyłącznie po zatwierdzeniu zasad wydarzenia.

Po publikacji strona wydarzenia pokazuje ustawioną dyscyplinę, termin, miejsce, grafikę, informację o opłacie oraz skonfigurowane kategorie. Limity są opisane jako planowane; okno zapisów, lista oczekujących i wolni zawodnicy nie uruchamiają żadnych procesów.

Te ustawienia są na razie redakcyjną konfiguracją szkicu — nie uruchamiają formularza, nie rezerwują miejsc i nie zbierają danych. Demo nie przyjmuje zgłoszeń. Grupa turniejowa nie może opublikować szkicu; nieopublikowana strona nie jest dostępna publicznie, a jej bezpośredni adres zwraca 404. Publikowanie wydarzeń powinno pozostać pod kontrolą uprawnionej osoby.

Demo nie zbiera zgłoszeń ani danych uczestników, nie obsługuje członkostw i płatności oraz nie wysyła wiadomości e-mail. Nie dodawaj prawdziwych danych osobowych. Zapisy turniejowe wymagają osobnego etapu projektowania i akceptacji.

## Sprawdzenie ograniczeń

- Zaloguj się kontem przypisanym tylko do roli redaktora treści i potwierdź, że możesz utworzyć szkic, ale nie opublikować go.
- Dla koordynatora jednej sekcji sprawdź edycję własnej strony, a następnie spróbuj otworzyć i wysłać zmianę do strony innej sekcji. Odmowa lub przekierowanie jest poprawne, o ile strona nie zostaje zmieniona.
- Zapisz prywatny szkic turnieju i sprawdź, że nie jest dostępny publicznie.

Testy automatyczne obejmują te ograniczenia i bezpośrednie próby GET/POST; nie zastępują ręcznego przeglądu panelu przed dalszym etapem.

Ograniczenie mediów dotyczy lokalnej ścieżki Django przy `DEBUG=True`. Przed stagingiem lub produkcją analogiczną kontrolę trzeba skonfigurować w używanym storage/CDN; nie wystawiaj bezpośrednio całego prywatnego katalogu mediów.
