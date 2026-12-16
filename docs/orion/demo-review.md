# D06 — poprawki, walkthrough i notatki wydania

## Status przeglądu

Niezależny przegląd D00–D05 wskazał dwie usterki P2. Poprawki są w lokalnym drzewie i przechodzą walidację, ale wymagają jeszcze niezależnego ponownego odbioru. To nie jest formalna akceptacja wydania ani gotowość produkcyjna.

- **Dostęp do mediów szkiców:** bezpośredni URL niezatwierdzonego zdjęcia drużyny zwraca anonimowo 404; publiczne obrazy i ich miniatury nadal działają. Staff może podglądać pliki w lokalnym panelu. Ochrona dotyczy lokalnego widoku Django; wybrany storage/CDN musi mieć równoważną politykę przed stagingiem.
- **Godziny wyjątków grafiku:** podane nowe godziny są widoczne na stronie sportu i w zbiorczym grafiku. Puste godziny nie są renderowane.

Walidacja po poprawkach: `manage.py test home` — 25 testów; `manage.py check`, `makemigrations --check --dry-run`, `ruff check .` i `git diff --check` — powodzenie. Publiczny URL miniatury sprawdzono również bezpośrednio lokalnym klientem Django.

## Walkthrough demo

1. Uruchom aplikację lokalnie zgodnie z [README](../../README.md). Konto redakcyjne nie jest tworzone automatycznie; jeśli chcesz wejść do panelu, załóż konto samodzielnie poleceniem `createsuperuser`.
2. Przejdź publiczne strony: `/`, `/sport/squash/`, `/sport/siatkowka/`, `/sport/badminton/`, `/sport/tenis/`, `/grafik/`, `/aktualnosci/`, `/sukcesy/`, `/druzyny/`, `/turnieje/` i `/zapisy/`.
3. W `/admin/` pokaż dashboard i treści demo. Zmiana grafiku wymaga zatwierdzenia przez klub i publikacji; wyjątek z nową godziną jest widoczny w widoku sportu i wspólnym grafiku.
4. W panelu utwórz szkic drużyny i dodaj zdjęcie. Bez zatwierdzenia treść i plik nie powinny być widoczne anonimowo. Zatwierdź i opublikuj treść, aby udostępnić ją publicznie.
5. Potraktuj `/turnieje/` i `/zapisy/` jako informacyjne placeholdery. Demo nie przyjmuje zgłoszeń i nie zbiera danych uczestników.

Do prezentacji zewnętrznej używaj wyłącznie lokalnego lub osobno zatwierdzonego podglądu statycznego. Eksport statyczny nie zawiera panelu CMS ani aktywnych formularzy.

## Notatki wydania — propozycja, nieopublikowana

- **Proponowany identyfikator:** `demo-v0.1` — nie twórz tagu bez zgody właściciela.
- **Zakres:** polskojęzyczne demo publicznej strony klubu i CMS Wagtail; cztery sekcje sportowe, wspólny grafik, treści redakcyjne, drużyny i partnerzy.
- **Poprawki:** dostęp do mediów w lokalnym demo sprawdza, czy obraz należy do publicznej treści; wyjątki grafiku wyświetlają nowe godziny.
- **Poza zakresem:** rejestracja uczestników, rzeczywiste dane osób, płatności, członkostwa i wysyłka e-maili. Płatności nie są planowane.
- **Blokery przed stagingiem:** niezależny odbiór D06, decyzja o domenie/TLS i HSTS, wybór oraz konfiguracja magazynu mediów, weryfikacja PostgreSQL.
- **Dystrybucja:** brak wdrożenia, taga, commita i pushu w ramach tego uzupełnienia. Bieżące poprawki są lokalne.
