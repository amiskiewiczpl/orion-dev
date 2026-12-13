from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.core.mail import get_connection
from django.core.mail.backends.dummy import EmailBackend
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import DatabaseError
from django.test import TestCase, override_settings
from orion_site.settings import base

from .models import HomePage, SportSectionPage, SportsIndexPage


@override_settings(DEBUG=True)
class DemoFoundationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_homepage_is_public(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h1>Sport, kt\u00f3ry nas \u0142\u0105czy.</h1>", html=True)
        self.assertNotContains(response, "Gramy razem.")
        self.assertNotContains(response, "Jesteśmy Orion.")
        self.assertContains(
            response,
            '<span class="schedule-band__marker-count">04</span>',
            html=True,
        )
        self.assertNotContains(
            response,
            '<span class="schedule-band__marker-count">O</span>',
            html=True,
        )
        self.assertNotContains(response, "płatno")
        self.assertContains(
            response,
            "Informacje o turniejach i zapisach pojawią się tutaj",
        )
        self.assertContains(
            response,
            '<nav class="primary-nav primary-nav--desktop" aria-label="Nawigacja główna">',
            html=False,
        )
        self.assertContains(response, "format-webp.webp")
        self.assertContains(response, "Dwa srebra na Dragon Balls Krak\u00f3w Cup")
        self.assertEqual(response["X-Robots-Tag"], "noindex, nofollow")

    def test_volleyball_page_is_published_and_marks_schedule_pending(self):
        response = self.client.get("/sport/siatkowka/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h1>Siatkówka</h1>", html=True)
        self.assertContains(response, "format-webp.webp")
        self.assertContains(response, "Do potwierdzenia")
        self.assertContains(response, "Aktualne dni, godziny i miejsce treningów czekają")
        self.assertNotContains(response, "section-hero__caption")

    def test_admin_requires_authentication(self):
        response = self.client.get("/admin/")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response["Location"])
        self.assertEqual(self.client.get(response["Location"]).status_code, 200)

    def test_public_post_is_rejected(self):
        response = self.client.post("/")

        self.assertEqual(response.status_code, 405)
        self.assertNotIn("POST", response["Allow"])

    def test_health_endpoint_checks_database(self):
        response = self.client.get("/healthz/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertEqual(response["Cache-Control"], "no-store")

    @patch("home.views.connection")
    def test_health_endpoint_hides_database_errors(self, database):
        database.cursor.side_effect = DatabaseError("sensitive connection detail")

        with self.assertLogs("home.views", level="ERROR"):
            response = self.client.get("/healthz/")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "unavailable"})
        self.assertNotContains(response, "sensitive connection detail", status_code=503)

    def test_demo_seed_is_idempotent(self):
        call_command("seed_demo", verbosity=0)
        call_command("seed_demo", verbosity=0)

        pages = HomePage.objects.filter(slug="home", depth=2)
        self.assertEqual(pages.count(), 1)
        self.assertEqual(
            pages.get().intro,
            "Klub sportowy LGBT+ z Poznania, który buduje wspólnotę przez sport.",
        )
        self.assertTrue(pages.get().live)
        self.assertEqual(
            SportsIndexPage.objects.child_of(pages.get()).filter(slug="sport").count(),
            1,
        )
        self.assertEqual(
            SportSectionPage.objects.filter(slug="siatkowka", live=True).count(),
            1,
        )

    @override_settings(DEBUG=False)
    def test_demo_seed_is_disabled_outside_debug(self):
        with self.assertRaisesMessage(CommandError, "działa wyłącznie"):
            call_command("seed_demo", verbosity=0)

    def test_demo_does_not_send_email(self):
        self.assertIsInstance(get_connection(backend=base.EMAIL_BACKEND), EmailBackend)


@override_settings(DEBUG=True)
class StaticPreviewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_static_export_rewrites_links_and_copies_public_assets(self):
        with TemporaryDirectory(dir=settings.BASE_DIR.parent) as output_dir:
            call_command(
                "export_static_preview",
                output_dir=output_dir,
                base_path="/orion-dev/site-preview/",
                verbosity=0,
            )

            preview = Path(output_dir)
            home_html = (preview / "index.html").read_text(encoding="utf-8")
            sport_html = (preview / "sport" / "index.html").read_text(
                encoding="utf-8"
            )
            volleyball_html = (
                preview / "sport" / "siatkowka" / "index.html"
            ).read_text(encoding="utf-8")

            self.assertIn(
                'href="/orion-dev/site-preview/#sekcje"',
                home_html,
            )
            self.assertIn(
                'href="/orion-dev/site-preview/static/css/orion_site.css?v=20261213.2"',
                home_html,
            )
            self.assertNotIn('href="/#sekcje"', home_html)
            self.assertIn("format-webp.webp", home_html)
            self.assertIn("noindex, nofollow", home_html)
            self.assertIn("Sport", sport_html)
            self.assertIn("Siatkówka", volleyball_html)
            self.assertTrue(
                (preview / "static" / "css" / "orion_site.css").is_file()
            )
            self.assertTrue(
                list((preview / "media" / "images").glob("*.webp"))
            )
