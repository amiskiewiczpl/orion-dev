# Orion Poznań 2.0

Fundament aplikacji publicznej strony klubu i systemu redakcyjnego. To lokalne demo: nie przyjmuje zapisów turniejowych, danych uczestników ani płatności i nie wysyła poczty.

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

Domyślna baza SQLite ułatwia uruchomienie demo bez dodatkowej usługi. Seed `seed_demo` jest idempotentny i tworzy wyłącznie przykładową stronę startową Oriona.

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
