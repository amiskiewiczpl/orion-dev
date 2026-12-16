from datetime import date, datetime, time, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.mail import get_connection
from django.core.mail.backends.dummy import EmailBackend
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import DatabaseError
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from orion_site.settings import base
from wagtail.images import get_image_model

from .admin_dashboard import OrionDashboardPanel
from .models import (
    AchievementPage,
    AchievementsIndexPage,
    HomePage,
    NewsArticlePage,
    PartnerPage,
    PartnersIndexPage,
    ScheduleException,
    SportSectionPage,
    SportsIndexPage,
    TeamPage,
    TeamsIndexPage,
    TournamentCategory,
    TournamentPage,
    TournamentsIndexPage,
)
from .permissions import CONTENT_EDITOR_GROUP, PUBLISHER_GROUP, TOURNAMENT_EDITOR_GROUP

EMPTY_RICH_TEXT_CONTENTSTATE = '{"blocks":[],"entityMap":{}}'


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
            "Zapisy nie są jeszcze prowadzone przez tę stronę.",
        )
        self.assertContains(
            response,
            '<nav class="primary-nav primary-nav--desktop" aria-label="Nawigacja główna">',
            html=False,
        )
        self.assertContains(response, "format-webp.webp")
        self.assertContains(response, "Dwa srebra na Dragon Balls Krak\u00f3w Cup")
        self.assertContains(response, "Trzy turnieje w pół roku! Tak działa Orion")
        self.assertContains(response, 'href="https://www.facebook.com/orionpoznanpl"')
        self.assertContains(response, 'href="https://www.instagram.com/orion.poznan"')
        self.assertEqual(response["X-Robots-Tag"], "noindex, nofollow")

    def test_volleyball_page_shows_club_schedule_and_first_visit_details(self):
        response = self.client.get("/sport/siatkowka/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h1>Siatkówka</h1>", html=True)
        self.assertContains(response, "format-webp.webp")
        self.assertContains(response, "czekają na potwierdzenie przez klub")
        self.assertNotContains(response, "os. Kopernika")
        self.assertContains(response, "można po dołączeniu")
        self.assertContains(response, "czyste obuwie halowe")

    def test_public_schedule_uses_only_verified_canonical_sessions(self):
        response = self.client.get("/grafik/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "czekają na potwierdzenie przez klub")
        self.assertNotContains(response, "Fabryka Formy")
        self.assertContains(response, "Badminton")

        section = SportSectionPage.objects.get(slug="squash", live=True)
        session = section.weekly_sessions.get()
        session.is_verified = True
        session.save()

        section_response = self.client.get("/sport/squash/")
        calendar_response = self.client.get("/grafik/")
        self.assertContains(section_response, "Wtorek")
        self.assertContains(section_response, "19:00")
        self.assertContains(section_response, "21:00")
        self.assertContains(calendar_response, "Korty Arena")

        exception = ScheduleException.objects.create(
            session=session,
            date=timezone.localdate() + timedelta(days=2),
            status=ScheduleException.Status.CANCELLED,
            note="Zajęcia odwołane w tym tygodniu.",
        )
        self.assertNotContains(
            self.client.get("/sport/squash/"),
            "Zajęcia odwołane w tym tygodniu.",
        )
        exception.is_verified = True
        exception.save()
        self.assertContains(
            self.client.get("/sport/squash/"),
            "Zajęcia odwołane w tym tygodniu.",
        )
        ScheduleException.objects.create(
            session=session,
            date=timezone.localdate() + timedelta(days=3),
            status=ScheduleException.Status.CHANGED,
            starts_at=time(18, 30),
            ends_at=time(20, 30),
            venue="Kort testowy",
            is_verified=True,
        )
        for path in ("/sport/squash/", "/grafik/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertContains(response, "Nowa godzina: 18:30")
                self.assertContains(response, "20:30")

    def test_all_four_sport_pages_hide_unconfirmed_schedule_details(self):
        for slug in ("squash", "siatkowka", "badminton", "tenis"):
            with self.subTest(sport=slug):
                response = self.client.get(f"/sport/{slug}/")
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "czekają na potwierdzenie przez klub")
                self.assertContains(response, "Co zabrać?")

    def test_seed_does_not_clear_legacy_schedule_note(self):
        section = SportSectionPage.objects.get(slug="siatkowka", live=True)
        section.schedule_note = "Notatka zachowana dla zgodności."
        section.save(update_fields=["schedule_note"])

        call_command("seed_demo", verbosity=0)

        section.refresh_from_db()
        self.assertEqual(section.schedule_note, "Notatka zachowana dla zgodności.")

    def test_editorial_indexes_are_public_without_unapproved_content(self):
        for path, empty_state in (
            ("/druzyny/", "po zatwierdzeniu przez klub"),
            ("/wspolpraca/", "po zatwierdzeniu przez klub"),
            ("/dokumenty/", "po zatwierdzeniu przez klub"),
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, empty_state)

    def test_unapproved_team_and_partner_pages_are_never_public_or_exported(self):
        indexes = (
            (TeamsIndexPage, TeamPage, "druzyny", "zespol-testowy"),
            (PartnersIndexPage, PartnerPage, "wspolpraca", "partner-testowy"),
        )
        pages = []
        for index_model, page_model, index_slug, page_slug in indexes:
            parent = index_model.objects.get(slug=index_slug, live=True)
            page = page_model(title=f"Test {page_slug}", slug=page_slug)
            parent.add_child(instance=page)
            page.save_revision().publish()
            route = f"{index_slug}/{page_slug}"
            pages.append((page, route))
            self.assertEqual(
                self.client.get(f"/{route}/").status_code,
                404,
            )

        with TemporaryDirectory(dir=settings.BASE_DIR.parent) as output_dir:
            call_command(
                "export_static_preview",
                output_dir=output_dir,
                base_path="/orion-dev/site-preview/",
                verbosity=0,
            )
            for _, route in pages:
                self.assertFalse((Path(output_dir) / route / "index.html").exists())

        for page, route in pages:
            page.is_approved = True
            page.save_revision().publish()
            self.assertEqual(
                self.client.get(f"/{route}/").status_code,
                200,
            )

    def test_unapproved_team_image_is_private_from_public_media_route(self):
        public_image = HomePage.objects.get(slug="home", depth=2).hero_image
        public_response = self.client.get(public_image.file.url)
        self.assertEqual(public_response.status_code, 200)
        public_response.close()
        rendition = public_image.get_rendition("fill-80x80")
        rendition_response = self.client.get(rendition.url)
        self.assertEqual(rendition_response.status_code, 200)
        rendition_response.close()

        with TemporaryDirectory(dir=settings.BASE_DIR) as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                relative_path = "draft-only/unapproved-team.webp"
                image_path = Path(media_root) / relative_path
                image_path.parent.mkdir()
                image_path.write_bytes(b"private draft image")
                image = get_image_model().objects.create(
                    title="Nieopublikowane zdjęcie drużyny",
                    file=relative_path,
                    width=public_image.width,
                    height=public_image.height,
                )
                parent = TeamsIndexPage.objects.get(slug="druzyny", live=True)
                draft = TeamPage(
                    title="Drużyna robocza",
                    slug="druzyna-robocza-media",
                    photo=image,
                )
                parent.add_child(instance=draft)
                draft.save_revision().publish()
                media_url = f"{settings.MEDIA_URL}{relative_path}"

                self.assertEqual(self.client.get(media_url).status_code, 404)
                editor = self._create_staff_user(
                    "orion-draft-media-editor",
                    CONTENT_EDITOR_GROUP,
                )
                self.client.force_login(editor)
                staff_response = self.client.get(media_url)
                self.assertEqual(staff_response.status_code, 200)
                staff_response.close()

    def test_demo_media_route_is_disabled_outside_debug_mode(self):
        image = HomePage.objects.get(slug="home", depth=2).hero_image
        with override_settings(DEBUG=False):
            self.assertEqual(self.client.get(image.file.url).status_code, 404)

    def test_news_achievements_and_tournament_pages_are_public(self):
        news = self.client.get("/aktualnosci/")
        archived_news = self.client.get("/aktualnosci/goat-cup-2026-zapowiedz/")
        achievements = self.client.get("/sukcesy/")
        achievement = self.client.get(
            "/sukcesy/dwa-srebra-dragon-balls-krakow-cup/"
        )
        tournaments = self.client.get("/turnieje/")

        self.assertEqual(news.status_code, 200)
        self.assertContains(news, "Trzy turnieje w pół roku! Tak działa Orion")
        self.assertEqual(archived_news.status_code, 200)
        self.assertContains(archived_news, "Nie prowadzimy zapisów do tej edycji")
        self.assertEqual(achievements.status_code, 200)
        self.assertContains(achievements, "Dwa srebra na Dragon Balls Kraków Cup")
        self.assertEqual(achievement.status_code, 200)
        self.assertContains(achievement, "House of Orion")
        self.assertEqual(tournaments.status_code, 200)
        self.assertContains(tournaments, "Ta wersja demo nie prowadzi zapisów")
        self.assertNotContains(tournaments, "<form")

    def test_admin_requires_authentication(self):
        response = self.client.get("/admin/")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response["Location"])
        self.assertEqual(self.client.get(response["Location"]).status_code, 200)

    def _create_staff_user(self, username, group_name):
        user = get_user_model().objects.create_user(
            username=username,
            email=f"{username}@example.invalid",
            is_staff=True,
        )
        user.groups.add(Group.objects.get(name=group_name))
        return user

    def _edit_form_data(self, response, page, title):
        form = response.context["form"]
        data = {
            name: "" if form[name].value() is None else form[name].value()
            for name in form.fields
        }
        revision = page.get_latest_revision()
        data.update(
            {
                "title": title,
                "body": EMPTY_RICH_TEXT_CONTENTSTATE,
                "revision_id": str(revision.pk),
                "revision_created_at": revision.created_at.isoformat(),
                "loaded_revision_id": str(revision.pk),
                "loaded_revision_created_at": revision.created_at.isoformat(),
                "action-publish": "Publish",
            }
        )
        return data

    def test_dashboard_counts_and_actions_are_scoped_to_staff_permissions(self):
        user = self._create_staff_user("orion-editor", CONTENT_EDITOR_GROUP)
        self.client.force_login(user)

        response = self.client.get("/admin/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Panel redakcyjny Oriona")
        self.assertContains(response, "Opublikowane aktualności")
        self.assertContains(response, "Dodaj aktualność")
        self.assertNotContains(response, "Utwórz szkic turnieju")
        request = RequestFactory().get("/admin/")
        request.user = user
        panel_data = OrionDashboardPanel().get_context_data({"request": request})
        self.assertEqual(panel_data["published_news_count"], 4)
        self.assertEqual(panel_data["active_sport_count"], 0)
        self.assertEqual(panel_data["upcoming_session_count"], 0)
        squash = SportSectionPage.objects.get(slug="squash", live=True)
        self.assertNotContains(
            response,
            reverse("wagtailadmin_pages:edit", args=(squash.pk,)),
        )

    def test_editor_can_save_news_but_cannot_publish_it(self):
        article = NewsArticlePage.objects.live().first()
        published_title = article.title
        user = self._create_staff_user("orion-editor-publish-test", CONTENT_EDITOR_GROUP)
        self.client.force_login(user)
        edit_url = reverse("wagtailadmin_pages:edit", args=(article.pk,))
        edit_response = self.client.get(edit_url)
        self.assertEqual(edit_response.status_code, 200)

        response = self.client.post(
            edit_url,
            self._edit_form_data(edit_response, article, "Szkic redaktora"),
        )

        self.assertEqual(response.status_code, 302)
        article.refresh_from_db()
        self.assertEqual(article.title, published_title)
        self.assertTrue(article.has_unpublished_changes)
        self.assertEqual(article.get_latest_revision().as_object().title, "Szkic redaktora")
        self.assertContains(self.client.get(article.url), published_title)
        self.assertNotContains(self.client.get(article.url), "Szkic redaktora")

    def test_editor_can_create_achievement_draft_for_publisher(self):
        editor = self._create_staff_user("orion-achievement-editor", CONTENT_EDITOR_GROUP)
        self.client.force_login(editor)
        parent = AchievementsIndexPage.objects.get(slug="sukcesy", live=True)
        add_url = reverse(
            "wagtailadmin_pages:add",
            args=("home", "achievementpage", parent.pk),
        )
        add_response = self.client.get(add_url)
        self.assertEqual(add_response.status_code, 200)
        form = add_response.context["form"]
        data = {
            name: "" if form[name].value() is None else form[name].value()
            for name in form.fields
        }
        data.update(
            {
                "title": "Nowy sukces demonstracyjny",
                "published_on": timezone.localdate().isoformat(),
                "intro": "Wpis przygotowany do sprawdzenia.",
                "slug": "nowy-sukces-demonstracyjny",
                "body": EMPTY_RICH_TEXT_CONTENTSTATE,
            }
        )

        response = self.client.post(add_url, data)

        self.assertEqual(response.status_code, 302)
        achievement = AchievementPage.objects.get(slug="nowy-sukces-demonstracyjny")
        self.assertFalse(achievement.live)
        self.assertEqual(
            self.client.get("/sukcesy/nowy-sukces-demonstracyjny/").status_code,
            404,
        )

        publisher = self._create_staff_user("orion-achievement-publisher", PUBLISHER_GROUP)
        self.client.force_login(publisher)
        edit_url = reverse("wagtailadmin_pages:edit", args=(achievement.pk,))
        edit_response = self.client.get(edit_url)
        publish_response = self.client.post(
            edit_url,
            self._edit_form_data(edit_response, achievement, "Sukces demonstracyjny"),
        )

        self.assertEqual(publish_response.status_code, 302)
        achievement.refresh_from_db()
        self.assertTrue(achievement.live)
        self.assertContains(
            self.client.get("/sukcesy/nowy-sukces-demonstracyjny/"),
            "Sukces demonstracyjny",
        )

    def test_publisher_can_publish_an_edited_article(self):
        article = NewsArticlePage.objects.live().first()
        user = self._create_staff_user("orion-publisher-test", PUBLISHER_GROUP)
        self.client.force_login(user)
        edit_url = reverse("wagtailadmin_pages:edit", args=(article.pk,))
        edit_response = self.client.get(edit_url)
        response = self.client.post(
            edit_url,
            self._edit_form_data(edit_response, article, "Opublikowany test redakcyjny"),
        )

        self.assertEqual(response.status_code, 302)
        article.refresh_from_db()
        self.assertEqual(article.title, "Opublikowany test redakcyjny")
        self.assertFalse(article.has_unpublished_changes)
        self.assertContains(
            self.client.get(article.url),
            "Opublikowany test redakcyjny",
        )

    def test_tournament_editor_can_configure_a_private_draft_only(self):
        user = self._create_staff_user("orion-tournament-editor", TOURNAMENT_EDITOR_GROUP)
        self.client.force_login(user)
        parent = TournamentsIndexPage.objects.get(slug="turnieje", live=True)
        add_url = reverse(
            "wagtailadmin_pages:add",
            args=("home", "tournamentpage", parent.pk),
        )
        add_response = self.client.get(add_url)
        self.assertEqual(add_response.status_code, 200)
        form = add_response.context["form"]
        self.assertIn("categories", form.formsets)
        self.assertContains(add_response, "Kategorie i limity")
        self.assertContains(add_response, "Informacja o opłacie")
        self.assertContains(add_response, "Grafika wydarzenia")
        data = {
            name: "" if form[name].value() is None else form[name].value()
            for name in form.fields
        }
        data.update(
            {
                "title": "Szkic prywatnego wydarzenia",
                "intro": "Treść robocza do zatwierdzenia przez klub.",
                "slug": "szkic-prywatnego-wydarzenia",
                "body": EMPTY_RICH_TEXT_CONTENTSTATE,
                "sport": "volleyball",
                "event_date": "2027-05-28",
                "event_end_date": "2027-05-29",
                "fee_mode": TournamentPage.FeeMode.EXTERNAL,
                "fee_details": (
                    "Opłata rozliczana poza stroną; szczegóły poda organizator."
                ),
            }
        )
        category_formset = form.formsets["categories"]
        category_prefix = category_formset.prefix
        data.update(
            {
                f"{category_prefix}-{name}": value
                for name, value in category_formset.management_form.initial.items()
            }
        )
        data.update(
            {
                f"{category_prefix}-TOTAL_FORMS": "1",
                f"{category_prefix}-INITIAL_FORMS": "0",
                f"{category_prefix}-MIN_NUM_FORMS": "0",
                f"{category_prefix}-MAX_NUM_FORMS": "1000",
                f"{category_prefix}-0-name": "Drużyny open",
                f"{category_prefix}-0-entry_mode": TournamentCategory.EntryMode.TEAM,
                f"{category_prefix}-0-level": "Open",
                f"{category_prefix}-0-capacity": "12",
                f"{category_prefix}-0-allow_free_agents": "",
                f"{category_prefix}-0-waitlist_enabled": "on",
                f"{category_prefix}-0-ORDER": "1",
            }
        )

        response = self.client.post(add_url, data)

        self.assertEqual(response.status_code, 302)
        draft = TournamentPage.objects.get(slug="szkic-prywatnego-wydarzenia")
        self.assertFalse(draft.live)
        self.assertEqual(draft.sport, TournamentPage.Sport.VOLLEYBALL)
        self.assertEqual(draft.event_date, date(2027, 5, 28))
        self.assertEqual(draft.event_end_date, date(2027, 5, 29))
        self.assertEqual(draft.fee_mode, TournamentPage.FeeMode.EXTERNAL)
        category = draft.categories.get()
        self.assertEqual(category.name, "Drużyny open")
        self.assertEqual(category.entry_mode, TournamentCategory.EntryMode.TEAM)
        self.assertEqual(category.capacity, 12)
        self.assertTrue(category.waitlist_enabled)
        self.assertEqual(
            self.client.get("/turnieje/szkic-prywatnego-wydarzenia/").status_code,
            404,
        )

    def test_tournament_configuration_rejects_inconsistent_dates_and_fees(self):
        page = TournamentPage(
            event_date=date(2027, 5, 29),
            event_end_date=date(2027, 5, 28),
            registration_opens_at=timezone.make_aware(
                datetime(2027, 5, 1, 18)
            ),
            registration_closes_at=timezone.make_aware(
                datetime(2027, 5, 1, 17)
            ),
        )
        with self.assertRaises(ValidationError) as date_errors:
            page.clean()
        self.assertIn("event_end_date", date_errors.exception.message_dict)
        self.assertIn(
            "registration_closes_at",
            date_errors.exception.message_dict,
        )

        page = TournamentPage(
            fee_mode=TournamentPage.FeeMode.EXTERNAL,
            fee_details=" ",
        )
        with self.assertRaises(ValidationError) as fee_errors:
            page.clean()
        self.assertIn("fee_details", fee_errors.exception.message_dict)

    def test_free_agents_cannot_be_enabled_for_individual_categories(self):
        category = TournamentCategory(
            entry_mode=TournamentCategory.EntryMode.INDIVIDUAL,
            allow_free_agents=True,
        )
        with self.assertRaises(ValidationError) as errors:
            category.clean()
        self.assertIn("allow_free_agents", errors.exception.message_dict)

    def test_published_tournament_configuration_does_not_enable_registrations(self):
        parent = TournamentsIndexPage.objects.get(slug="turnieje", live=True)
        page = TournamentPage(
            title="Demo konfiguracji turnieju",
            slug="demo-konfiguracji-turnieju",
            sport=TournamentPage.Sport.BADMINTON,
            event_date=date(2027, 6, 12),
            event_end_date=date(2027, 6, 13),
            location="Poznań",
            hero_image=HomePage.objects.get(slug="home", live=True).hero_image,
            hero_image_alt="Zdjęcie demonstracyjnej gry siatkarskiej.",
            fee_mode=TournamentPage.FeeMode.EXTERNAL,
            fee_details="Informacja rozliczana poza stroną.",
        )
        parent.add_child(instance=page)
        page.save_revision().publish()
        TournamentCategory.objects.create(
            page=page,
            name="Pary open",
            entry_mode=TournamentCategory.EntryMode.PAIR,
            level="Open",
            capacity=16,
        )

        response = self.client.get(page.url)
        listing = self.client.get("/turnieje/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Demo nie przyjmuje zgłoszeń")
        self.assertContains(response, "Badminton")
        self.assertContains(response, 'alt="Zdjęcie demonstracyjnej gry siatkarskiej."')
        self.assertContains(response, "12.06.2027")
        self.assertContains(response, "13.06.2027")
        self.assertContains(response, "Poznań")
        self.assertContains(response, "Opłata rozliczana poza stroną")
        self.assertContains(response, "Informacja rozliczana poza stroną.")
        self.assertContains(response, "Kategorie")
        self.assertContains(response, "Pary open")
        self.assertContains(response, "Para")
        self.assertContains(response, "Poziom: Open")
        self.assertContains(response, "Planowany limit: 16 zgłoszeń")
        self.assertNotContains(response, "<form", html=False)
        self.assertEqual(listing.status_code, 200)
        self.assertContains(listing, "Demo konfiguracji turnieju")
        self.assertContains(listing, "Badminton")
        self.assertContains(listing, "Poznań")
        self.assertContains(listing, 'class="tournament-card__visual"')

    def test_coordinator_cannot_read_or_post_to_another_sport_page(self):
        own_page = SportSectionPage.objects.get(slug="siatkowka", live=True)
        other_page = SportSectionPage.objects.get(slug="squash", live=True)
        original_title = other_page.title
        user = self._create_staff_user(
            "orion-volleyball-coordinator",
            "Orion — koordynator siatkówki",
        )
        self.client.force_login(user)

        own_edit_response = self.client.get(
            reverse("wagtailadmin_pages:edit", args=(own_page.pk,))
        )
        self.assertEqual(own_edit_response.status_code, 200)
        self.assertContains(own_edit_response, "Terminy tygodniowe")
        self.assertContains(own_edit_response, "Wyjątki i odwołania")
        request = RequestFactory().get("/admin/")
        request.user = user
        panel_data = OrionDashboardPanel().get_context_data({"request": request})
        self.assertEqual(panel_data["active_sport_count"], 1)
        self.assertEqual(panel_data["upcoming_session_count"], 0)
        other_edit_url = reverse("wagtailadmin_pages:edit", args=(other_page.pk,))
        denied_get = self.client.get(other_edit_url)
        self.assertIn(denied_get.status_code, {302, 403})
        self.assertNotIn(original_title, denied_get.content.decode())
        denied_post = self.client.post(
            other_edit_url,
            {"title": "Nieuprawniona zmiana", "action-publish": "Publish"},
        )
        self.assertIn(denied_post.status_code, {302, 403})
        other_page.refresh_from_db()
        self.assertEqual(other_page.title, original_title)

    def test_coordinator_can_publish_own_schedule_changes_from_wagtail(self):
        section = SportSectionPage.objects.get(slug="squash", live=True)
        session = section.weekly_sessions.get()
        user = self._create_staff_user(
            "orion-squash-schedule-coordinator",
            "Orion — koordynator squasha",
        )
        self.client.force_login(user)
        edit_url = reverse("wagtailadmin_pages:edit", args=(section.pk,))
        edit_response = self.client.get(edit_url)
        self.assertEqual(edit_response.status_code, 200)
        form = edit_response.context["form"]
        data = self._edit_form_data(edit_response, section, section.title)
        data["description"] = EMPTY_RICH_TEXT_CONTENTSTATE

        for prefix, formset in form.formsets.items():
            data.update(
                {
                    f"{prefix}-{name}": value
                    for name, value in formset.management_form.initial.items()
                }
            )
            for index, row in enumerate(formset.forms):
                for field_name in row.fields:
                    value = row[field_name].value()
                    if prefix == "weekly_sessions" and index == 0:
                        if field_name == "starts_at":
                            value = time(18, 30)
                        elif field_name == "is_verified":
                            value = True
                    data[f"{prefix}-{index}-{field_name}"] = (
                        "" if value is None else value
                    )
                for nested_prefix, nested_formset in getattr(
                    row,
                    "formsets",
                    {},
                ).items():
                    data.update(
                        {
                            f"{nested_formset.prefix}-{name}": value
                            for name, value in nested_formset.management_form.initial.items()
                        }
                    )

        response = self.client.post(edit_url, data)

        self.assertIn(response.status_code, {200, 302})
        if response.status_code == 200:
            self.assertFalse(response.context["form"].errors)
            self.assertFalse(
                any(
                    error
                    for formset in response.context["form"].formsets.values()
                    for error in formset.errors
                )
            )
        session.refresh_from_db()
        self.assertEqual(session.starts_at, time(18, 30))
        self.assertTrue(session.is_verified)
        self.assertContains(self.client.get(section.url), "18:30")

    def test_public_post_is_rejected(self):
        for path in ("/", "/turnieje/", "/zapisy/"):
            with self.subTest(path=path):
                response = self.client.post(path)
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
        self.assertEqual(SportSectionPage.objects.live().count(), 4)
        self.assertEqual(NewsArticlePage.objects.live().count(), 4)
        self.assertEqual(AchievementPage.objects.live().count(), 1)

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
            news_html = (preview / "aktualnosci" / "index.html").read_text(
                encoding="utf-8"
            )
            achievements_html = (preview / "sukcesy" / "index.html").read_text(
                encoding="utf-8"
            )
            tournaments_html = (preview / "turnieje" / "index.html").read_text(
                encoding="utf-8"
            )

            self.assertIn(
                'href="/orion-dev/site-preview/static/css/orion_site.css?v=20261213.9"',
                home_html,
            )
            self.assertIn('href="/orion-dev/site-preview/sport/"', home_html)
            self.assertIn(
                'href="/orion-dev/site-preview/aktualnosci/"',
                home_html,
            )
            self.assertIn("format-webp.webp", home_html)
            self.assertIn("noindex, nofollow", home_html)
            self.assertIn("Sport", sport_html)
            self.assertIn("Siatkówka", volleyball_html)
            self.assertIn("Trzy turnieje w pół roku", news_html)
            self.assertIn("Dwa srebra na Dragon Balls", achievements_html)
            self.assertIn("nie prowadzi zapisów", tournaments_html)
            self.assertTrue((preview / "grafik" / "index.html").is_file())
            self.assertTrue((preview / "druzyny" / "index.html").is_file())
            self.assertTrue((preview / "wspolpraca" / "index.html").is_file())
            self.assertTrue((preview / "dokumenty" / "index.html").is_file())
            schedule_html = (preview / "grafik" / "index.html").read_text(
                encoding="utf-8"
            )
            self.assertNotIn("Fabryka Formy", schedule_html)
            self.assertTrue(
                (preview / "static" / "css" / "orion_site.css").is_file()
            )
            self.assertTrue(
                list((preview / "media" / "images").glob("*.webp"))
            )
