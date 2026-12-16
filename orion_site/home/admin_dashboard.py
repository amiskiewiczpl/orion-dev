from datetime import timedelta

from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from wagtail.admin.ui.components import Component
from wagtail.models import Page
from wagtail.permissions import page_permission_policy

from home.models import (
    AchievementPage,
    ContentPage,
    HomePage,
    NewsArticlePage,
    PartnerPage,
    ScheduleException,
    SportSectionPage,
    TeamPage,
    TournamentPage,
    WeeklySession,
)


class OrionDashboardPanel(Component):
    name = "orion_editorial_dashboard"
    template_name = "wagtailadmin/home/orion_dashboard_panel.html"
    order = 50

    def get_context_data(self, parent_context):
        context = super().get_context_data(parent_context)
        user = parent_context["request"].user
        page_ids = page_permission_policy.instances_user_has_any_permission_for(
            user,
            {"add", "change", "publish"},
        ).values("pk")
        allowed_pages = Page.objects.filter(pk__in=page_ids)
        home_page = HomePage.objects.filter(slug="home", depth=2).first()
        indices = {}
        if home_page:
            for key, slug in (
                ("news", "aktualnosci"),
                ("achievements", "sukcesy"),
                ("tournaments", "turnieje"),
                ("teams", "druzyny"),
                ("partners", "wspolpraca"),
                ("content", "dokumenty"),
            ):
                indices[key] = (
                    home_page.get_children()
                    .filter(slug=slug)
                    .first()
                )

        news_pages = NewsArticlePage.objects.filter(pk__in=allowed_pages)
        sport_pages = SportSectionPage.objects.filter(
            pk__in=allowed_pages,
            live=True,
        )
        team_pages = TeamPage.objects.filter(pk__in=allowed_pages, live=True)
        today = timezone.localdate()
        partner_pages = PartnerPage.objects.filter(
            pk__in=allowed_pages,
            live=True,
            is_active=True,
            is_approved=True,
        ).filter(Q(valid_from__isnull=True) | Q(valid_from__lte=today)).filter(
            Q(valid_until__isnull=True) | Q(valid_until__gte=today)
        )
        event_pages = TournamentPage.objects.filter(pk__in=allowed_pages)
        pending_content = (
            NewsArticlePage.objects.filter(pk__in=allowed_pages)
            .filter(Q(live=False) | Q(has_unpublished_changes=True))
            .count()
            + AchievementPage.objects.filter(pk__in=allowed_pages)
            .filter(Q(live=False) | Q(has_unpublished_changes=True))
            .count()
            + TournamentPage.objects.filter(pk__in=allowed_pages)
            .filter(Q(live=False) | Q(has_unpublished_changes=True))
            .count()
            + TeamPage.objects.filter(pk__in=allowed_pages)
            .filter(Q(live=False) | Q(has_unpublished_changes=True))
            .count()
            + PartnerPage.objects.filter(pk__in=allowed_pages)
            .filter(Q(live=False) | Q(has_unpublished_changes=True))
            .count()
            + ContentPage.objects.filter(pk__in=allowed_pages)
            .filter(Q(live=False) | Q(has_unpublished_changes=True))
            .count()
        )

        shortcuts = []
        if home_page:
            for key, label, model in (
                ("news", "Dodaj aktualność", NewsArticlePage),
                ("achievements", "Dodaj sukces", AchievementPage),
                ("teams", "Dodaj drużynę", TeamPage),
                ("partners", "Dodaj partnera", PartnerPage),
                ("content", "Dodaj stronę informacyjną", ContentPage),
            ):
                parent = indices.get(key)
                if parent and page_permission_policy.user_has_permission_for_instance(
                    user,
                    "add",
                    parent,
                ):
                    shortcuts.append(
                        {
                            "label": label,
                            "url": reverse(
                                "wagtailadmin_pages:add",
                                args=(model._meta.app_label, model._meta.model_name, parent.pk),
                            ),
                        }
                    )

            tournament_index = indices.get("tournaments")
            if (
                tournament_index
                and page_permission_policy.user_has_permission_for_instance(
                    user,
                    "add",
                    tournament_index,
                )
            ):
                shortcuts.append(
                    {
                        "label": "Utwórz szkic turnieju",
                        "url": reverse(
                            "wagtailadmin_pages:add",
                            args=(
                                TournamentPage._meta.app_label,
                                TournamentPage._meta.model_name,
                                tournament_index.pk,
                            ),
                        ),
                    }
                )

        schedule_links = [
            {
                "label": sport.title,
                "url": reverse("wagtailadmin_pages:edit", args=(sport.pk,)),
            }
            for sport in sport_pages.order_by("title")
            if page_permission_policy.user_has_permission_for_instance(
                user,
                "change",
                sport,
            )
        ]
        context.update(
            {
                "published_news_count": news_pages.filter(live=True).count(),
                "pending_content_count": pending_content,
                "active_sport_count": sport_pages.count(),
                "team_count": team_pages.count(),
                "partner_count": partner_pages.count(),
                "draft_event_count": event_pages.filter(
                    Q(live=False) | Q(has_unpublished_changes=True)
                ).count(),
                "upcoming_session_count": self._count_upcoming_sessions(
                    sport_pages
                ),
                "shortcuts": shortcuts,
                "schedule_links": schedule_links,
            }
        )
        return context

    @staticmethod
    def _count_upcoming_sessions(sport_pages):
        today = timezone.localdate()
        last_day = today + timedelta(days=6)
        sessions = list(
            WeeklySession.objects.filter(
                page__in=sport_pages,
                is_active=True,
                is_verified=True,
                weekday__isnull=False,
                starts_at__isnull=False,
            )
            .filter(Q(valid_from__isnull=True) | Q(valid_from__lte=last_day))
            .filter(Q(valid_until__isnull=True) | Q(valid_until__gte=today))
        )
        cancelled = set(
            ScheduleException.objects.filter(
                session__in=sessions,
                is_verified=True,
                status=ScheduleException.Status.CANCELLED,
                date__gte=today,
                date__lte=last_day,
            ).values_list("session_id", "date")
        )
        current_time = timezone.localtime().time().replace(
            second=0,
            microsecond=0,
        )
        count = 0
        for session in sessions:
            next_date = today + timedelta(
                days=(session.weekday - today.weekday()) % 7
            )
            if next_date == today and session.starts_at <= current_time:
                next_date += timedelta(days=7)
            if next_date > last_day:
                continue
            if session.valid_from and next_date < session.valid_from:
                continue
            if session.valid_until and next_date > session.valid_until:
                continue
            if (session.pk, next_date) not in cancelled:
                count += 1
        return count
