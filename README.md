# Orion Poznań 2.0

Fundament aplikacji publicznej strony klubu i systemu redakcyjnego. W obecnym demo zapisy turniejowe nie są jeszcze aktywne, nie zbieramy danych uczestników i nie wysyłamy poczty. Zapisy będą rozwijane w późniejszym etapie.

## Wymagania

- Python 3.13
- [`uv`](https://docs.astral.sh/uv/)
- Docker Desktop tylko wtedy, gdy zamiast domyślnego SQLite chcesz uruchomić lokalny PostgreSQL

Zależności aplikacji to Django 5.2 LTS i Wagtail 7.4 LTS; dokładne wersje poprawek i wszystkie zależności przypina `uv.lock`.

## Uruchomienie lokalne (PowerShell)

```powershell
uv sync --locked
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
if (-not (Select-String -Path .env -Pattern '^DJANGO_SECRET_KEY=.+$' -Quiet)) {
    $secret = uv run --env-file .env python -c "import secrets; print(secrets.token_urlsafe(50))"
    ((Get-Content .env -Raw) -replace '(?m)^DJANGO_SECRET_KEY=.*$', "DJANGO_SECRET_KEY=$secret") | Set-Content .env -NoNewline
}
```

Polecenie zapisuje losowy klucz do lokalnego `.env`. Ustaw tam też niepuste, unikalne `DATABASE_PASSWORD`, jeśli będziesz uruchamiać PostgreSQL; plik `.env` jest ignorowany przez Git.

```powershell
uv run --env-file .env python orion_site/manage.py migrate
uv run --env-file .env python orion_site/manage.py seed_demo
uv run --env-file .env python orion_site/manage.py createsuperuser
uv run --env-file .env python orion_site/manage.py runserver
```

Otwórz `http://127.0.0.1:8000/`, panel redakcyjny `http://127.0.0.1:8000/admin/` i kontrolę gotowości `http://127.0.0.1:8000/healthz/`. Administratora tworzy się wyłącznie interaktywnie; projekt nie zawiera domyślnego konta ani hasła.

Domyślna baza SQLite ułatwia uruchomienie demo bez dodatkowej usługi. Seed `seed_demo` jest idempotentny i tworzy stronę startową, przykładową sekcję siatkówki oraz lokalne wpisy mediów.

Panel tworzy też grupy redakcyjne, ale nie konta użytkowników. Instrukcja przypisywania ról i pracy z treściami znajduje się w [przewodniku panelu](docs/orion/admin-guide.md).

Podstrona demonstracyjna siatkówki: `http://127.0.0.1:8000/sport/siatkowka/`. Źródła i status wykorzystanych materiałów graficznych opisuje [rejestr zasobów](docs/orion/assets.md).

## Podgląd do udostępnienia

GitHub Pages nie uruchamia Django ani panelu Wagtail. Katalog `site-preview/` zawiera statyczny eksport opublikowanych stron i potrzebnych zasobów, który można otworzyć pod adresem:

`https://amiskiewiczpl.github.io/orion-dev/site-preview/`

Podgląd jest tylko do odczytu: nie zawiera CMS-a, bazy danych ani aktywnych formularzy zapisów. Po opublikowaniu zmian w lokalnym CMS-ie odśwież eksport:

```powershell
uv run --env-file .env python orion_site/manage.py export_static_preview
```

Przy pustej bazie najpierw wykonaj migracje i `seed_demo`. Następnie wypchnij zmiany wraz z katalogiem `site-preview/` na gałąź publikowaną przez GitHub Pages.

## PostgreSQL lokalnie (opcjonalnie)

Ustaw niepuste, lokalne `DATABASE_PASSWORD`, zmień `DATABASE_ENGINE=sqlite` na `DATABASE_ENGINE=postgres`, a następnie uruchom:

```powershell
docker compose up -d db
uv run --env-file .env python orion_site/manage.py migrate
uv run --env-file .env python orion_site/manage.py seed_demo
uv run --env-file .env python orion_site/manage.py runserver
```

Baza jest publikowana wyłącznie na lokalnym interfejsie `127.0.0.1`. Zatrzymanie usługi: `docker compose down`; wolumen bazy pozostaje zachowany. Nie używaj tych lokalnych ustawień jako konfiguracji produkcyjnej.

## Kontrole

```powershell
uv run --env-file .env python orion_site/manage.py check
uv run --env-file .env python orion_site/manage.py makemigrations --check --dry-run
uv run --env-file .env python orion_site/manage.py test home
uv run ruff check .
```

W GitHub Actions te kontrole działają na SQLite i Pythonie 3.13. Weryfikacja PostgreSQL wymaga uruchomionego Docker Desktop.

Wyniki kontroli responsywności, dostępności, ścieżek CMS i znane ograniczenia D05: [raport QA demo](docs/orion/demo-qa.md).

Przebieg prezentacji demo, podsumowanie poprawek D06 i niezatwierdzone notatki wydania: [demo-review.md](docs/orion/demo-review.md).

Planowanie zapisów turniejowych D1 (bez płatności): [backlog](docs/orion/d1-events-backlog.md) i [proponowana decyzja architektoniczna](docs/orion/adr-003-event-registration.md).
