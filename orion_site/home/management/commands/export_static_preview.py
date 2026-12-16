import shutil
from html import escape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit, urlunsplit

from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.management.base import BaseCommand, CommandError
from django.test import Client
from wagtail.models import Site

from home.models import PartnerPage, TeamPage


class PreviewHTMLParser(HTMLParser):
    def __init__(self, base_path):
        super().__init__(convert_charrefs=False)
        self.base_path = base_path
        self.output = []
        self.asset_paths = set()

    def _rewrite_url(self, value):
        if not value or not value.startswith("/") or value.startswith("//"):
            return value

        parsed = urlsplit(value)
        asset_path = parsed.path.lstrip("/")
        if asset_path.startswith(self._static_prefix()) or asset_path.startswith(
            self._media_prefix()
        ):
            self.asset_paths.add(asset_path)

        if parsed.path.startswith(self.base_path):
            return value

        return urlunsplit(
            (
                parsed.scheme,
                parsed.netloc,
                f"{self.base_path}{parsed.path.lstrip('/')}",
                parsed.query,
                parsed.fragment,
            )
        )

    @staticmethod
    def _static_prefix():
        return urlsplit(settings.STATIC_URL).path.lstrip("/")

    @staticmethod
    def _media_prefix():
        return urlsplit(settings.MEDIA_URL).path.lstrip("/")

    def _rewrite_srcset(self, value):
        candidates = []
        for candidate in value.split(","):
            parts = candidate.strip().split(maxsplit=1)
            if parts:
                parts[0] = self._rewrite_url(parts[0])
                candidates.append(" ".join(parts))
        return ", ".join(candidates)

    def _render_start_tag(self, tag, attrs, closing):
        rendered_attrs = []
        for name, value in attrs:
            if value is None:
                rendered_attrs.append(f" {name}")
                continue
            if name in {"href", "src", "poster"}:
                value = self._rewrite_url(value)
            elif name == "srcset":
                value = self._rewrite_srcset(value)
            rendered_attrs.append(f' {name}="{escape(value, quote=True)}"')
        suffix = " />" if closing else ">"
        self.output.append(f"<{tag}{''.join(rendered_attrs)}{suffix}")

    def handle_starttag(self, tag, attrs):
        self._render_start_tag(tag, attrs, closing=False)

    def handle_startendtag(self, tag, attrs):
        self._render_start_tag(tag, attrs, closing=True)

    def handle_endtag(self, tag):
        self.output.append(f"</{tag}>")

    def handle_data(self, data):
        self.output.append(data)

    def handle_entityref(self, name):
        self.output.append(f"&{name};")

    def handle_charref(self, name):
        self.output.append(f"&#{name};")

    def handle_comment(self, data):
        self.output.append(f"<!--{data}-->")

    def handle_decl(self, decl):
        self.output.append(f"<!{decl}>")

    def unknown_decl(self, data):
        self.output.append(f"<![{data}]>")

    def handle_pi(self, data):
        self.output.append(f"<?{data}>")


class Command(BaseCommand):
    help = "Eksportuje opublikowane strony Wagtail do statycznego podglądu GitHub Pages."

    def add_arguments(self, parser):
        parser.add_argument(
            "--output-dir",
            default=str(settings.BASE_DIR.parent / "site-preview"),
        )
        parser.add_argument(
            "--base-path",
            default="/orion-dev/site-preview/",
        )

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError(
                "Eksport demo działa wyłącznie przy DJANGO_DEBUG=true."
            )

        repository_root = settings.BASE_DIR.parent.resolve()
        output_dir = Path(options["output_dir"])
        if not output_dir.is_absolute():
            output_dir = repository_root / output_dir
        if output_dir.is_symlink():
            raise CommandError(
                "Katalog eksportu nie może być dowiązaniem symbolicznym."
            )
        output_dir = output_dir.resolve()
        if output_dir.parent != repository_root:
            raise CommandError(
                "Katalog eksportu musi być bezpośrednim, niesymbolicznym "
                "podkatalogiem repozytorium."
            )
        if output_dir.exists() and not output_dir.is_dir():
            raise CommandError("Katalog eksportu istnieje i nie jest katalogiem.")

        base_path = self._normalize_base_path(options["base_path"])
        site = Site.objects.filter(is_default_site=True).first()
        if site is None:
            raise CommandError("Brak domyślnej witryny Wagtail do eksportu.")

        pages = list(
            site.root_page.get_descendants(inclusive=True)
            .live()
            .public()
            .specific()
        )
        pages = [
            page
            for page in pages
            if not isinstance(page, (PartnerPage, TeamPage))
            or page.is_publicly_visible()
        ]
        if output_dir.exists():
            shutil.rmtree(output_dir)
        output_dir.mkdir(parents=True)

        client = Client()
        asset_paths = set()
        exported = 0
        for page in pages:
            route = self._page_route(page, site.root_page)
            response = client.get(route, HTTP_HOST=site.hostname)
            if response.status_code != 200:
                raise CommandError(
                    f"Eksport strony {route} zwrócił HTTP {response.status_code}."
                )

            parser = PreviewHTMLParser(base_path)
            parser.feed(response.content.decode(response.charset or "utf-8"))
            parser.close()
            asset_paths.update(parser.asset_paths)

            target = self._page_target(output_dir, route)
            target.parent.mkdir(parents=True, exist_ok=True)
            document = "".join(parser.output)
            normalized_document = "\n".join(
                line.rstrip(" \t") for line in document.splitlines()
            )
            target.write_text(f"{normalized_document}\n", encoding="utf-8")
            exported += 1

        for asset_path in sorted(asset_paths):
            self._copy_asset(output_dir, asset_path)

        (output_dir / ".nojekyll").touch()
        self.stdout.write(
            self.style.SUCCESS(
                f"Wyeksportowano {exported} stron i {len(asset_paths)} zasobów "
                f"do {output_dir}."
            )
        )

    @staticmethod
    def _normalize_base_path(value):
        parsed = urlsplit(value)
        if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
            raise CommandError("--base-path musi być lokalną ścieżką URL.")
        parts = [part for part in parsed.path.split("/") if part]
        if not parts or any(part in {".", ".."} for part in parts):
            raise CommandError("--base-path musi wskazywać bezpieczny podkatalog.")
        return f"/{'/'.join(parts)}/"

    @staticmethod
    def _page_route(page, root_page):
        if page.pk == root_page.pk:
            return "/"
        if not page.url_path.startswith(root_page.url_path):
            raise CommandError(
                f"Strona {page.title!r} znajduje się poza korzeniem witryny."
            )
        relative_path = page.url_path[len(root_page.url_path) :]
        if not relative_path or ".." in PurePosixPath(relative_path).parts:
            raise CommandError(f"Nieprawidłowa ścieżka strony {page.title!r}.")
        return f"/{relative_path}"

    @staticmethod
    def _page_target(output_dir, route):
        relative_path = PurePosixPath(route.lstrip("/"))
        if any(part in {".", ".."} for part in relative_path.parts):
            raise CommandError(f"Nieprawidłowa ścieżka eksportu: {route}")
        if not relative_path.parts:
            return output_dir / "index.html"
        return output_dir.joinpath(*relative_path.parts, "index.html")

    @staticmethod
    def _copy_asset(output_dir, asset_path):
        relative_path = PurePosixPath(asset_path)
        if any(part in {".", ".."} for part in relative_path.parts):
            raise CommandError(f"Nieprawidłowa ścieżka zasobu: {asset_path}")
        parts = relative_path.parts
        if len(parts) < 2:
            raise CommandError(f"Nieprawidłowa ścieżka zasobu: {asset_path}")

        area = parts[0]
        asset_name = PurePosixPath(*parts[1:])
        if area == "static":
            source = finders.find(str(asset_name))
            if not source:
                raise CommandError(f"Nie znaleziono pliku statycznego: {asset_name}")
            source_path = Path(source)
        elif area == "media":
            source_path = settings.MEDIA_ROOT.joinpath(*asset_name.parts)
            if not source_path.is_file():
                raise CommandError(f"Nie znaleziono pliku media: {asset_name}")
        else:
            raise CommandError(f"Nieobsługiwany zasób statyczny: {asset_path}")

        target_path = output_dir.joinpath(*relative_path.parts)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_path, target_path)
