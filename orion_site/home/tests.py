from unittest.mock import patch

from django.core.mail import get_connection
from django.core.mail.backends.dummy import EmailBackend
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import DatabaseError
from django.test import TestCase, override_settings
from orion_site.settings import base

from .models import HomePage


@override_settings(DEBUG=True)
class DemoFoundationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_homepage_is_public(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h1>Orion Pozna\u0144</h1>", html=True)
        self.assertEqual(response["X-Robots-Tag"], "noindex, nofollow")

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
        self.assertEqual(pages.get().intro, "Sport, który nas łączy.")
        self.assertTrue(pages.get().live)

    @override_settings(DEBUG=False)
    def test_demo_seed_is_disabled_outside_debug(self):
        with self.assertRaisesMessage(CommandError, "działa wyłącznie"):
            call_command("seed_demo", verbosity=0)

    def test_demo_does_not_send_email(self):
        self.assertIsInstance(get_connection(backend=base.EMAIL_BACKEND), EmailBackend)
