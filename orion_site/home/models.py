from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.http import Http404
from django.utils import timezone
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import FieldPanel, InlinePanel, MultiFieldPanel
from wagtail.fields import RichTextField
from wagtail.models import Orderable, Page


class HomePage(Page):
    hero_title = models.CharField(max_length=100, blank=True)
    intro = models.CharField(max_length=280, blank=True)
    eyebrow = models.CharField(max_length=100, blank=True)
    hero_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    hero_image_alt = models.CharField(max_length=180, blank=True)
    achievement_year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1900), MaxValueValidator(2100)],
    )
    achievement_title = models.CharField(max_length=160, blank=True)
    achievement_source = models.URLField(blank=True)

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("eyebrow"),
                FieldPanel("hero_title"),
                FieldPanel("intro"),
                FieldPanel("hero_image"),
                FieldPanel("hero_image_alt"),
            ],
            heading="Strona główna",
        ),
        MultiFieldPanel(
            [
                FieldPanel("achievement_year"),
                FieldPanel("achievement_title"),
                FieldPanel("achievement_source"),
            ],
            heading="Wyróżnione osiągnięcie",
        ),
    ]

    subpage_types = [
        "home.SportsIndexPage",
        "home.NewsIndexPage",
        "home.AchievementsIndexPage",
        "home.TournamentsIndexPage",
        "home.ScheduleIndexPage",
        "home.TeamsIndexPage",
        "home.PartnersIndexPage",
        "home.ContentIndexPage",
    ]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        sport_index = (
            self.get_children()
            .type(SportsIndexPage)
            .live()
            .specific()
            .first()
        )
        context["sports_index"] = sport_index
        context["sport_pages"] = (
            sport_index.get_children().live().specific() if sport_index else []
        )
        news_index = (
            self.get_children()
            .type(NewsIndexPage)
            .live()
            .specific()
            .first()
        )
        context["news_index"] = news_index
        context["latest_news"] = (
            NewsArticlePage.objects.child_of(news_index)
            .live()
            .order_by("-published_on")[:3]
            if news_index
            else NewsArticlePage.objects.none()
        )
        achievements_index = (
            self.get_children()
            .type(AchievementsIndexPage)
            .live()
            .specific()
            .first()
        )
        context["achievements_index"] = achievements_index
        context["featured_achievement"] = (
            AchievementPage.objects.child_of(achievements_index)
            .live()
            .order_by("-published_on")
            .first()
            if achievements_index
            else None
        )
        context["tournaments_index"] = (
            self.get_children()
            .type(TournamentsIndexPage)
            .live()
            .specific()
            .first()
        )
        context["schedule_index"] = (
            self.get_children()
            .type(ScheduleIndexPage)
            .live()
            .specific()
            .first()
        )
        return context


class WeeklySession(Orderable, ClusterableModel):
    class Weekday(models.IntegerChoices):
        MONDAY = 0, "Poniedziałek"
        TUESDAY = 1, "Wtorek"
        WEDNESDAY = 2, "Środa"
        THURSDAY = 3, "Czwartek"
        FRIDAY = 4, "Piątek"
        SATURDAY = 5, "Sobota"
        SUNDAY = 6, "Niedziela"

    page = ParentalKey(
        "home.SportSectionPage",
        on_delete=models.CASCADE,
        related_name="weekly_sessions",
    )
    weekday = models.PositiveSmallIntegerField(
        choices=Weekday.choices,
        null=True,
        blank=True,
    )
    starts_at = models.TimeField(null=True, blank=True)
    ends_at = models.TimeField(null=True, blank=True)
    venue = models.CharField(max_length=180, blank=True)
    address = models.CharField(max_length=180, blank=True)
    is_verified = models.BooleanField(
        default=False,
        verbose_name="Potwierdzone przez klub",
    )
    is_active = models.BooleanField(default=True, verbose_name="Aktywne")
    valid_from = models.DateField(null=True, blank=True, verbose_name="Obowiązuje od")
    valid_until = models.DateField(
        null=True,
        blank=True,
        verbose_name="Obowiązuje do",
    )

    panels = [
        FieldPanel("weekday"),
        FieldPanel("starts_at"),
        FieldPanel("ends_at"),
        FieldPanel("venue"),
        FieldPanel("address"),
        FieldPanel("is_verified"),
        FieldPanel("is_active"),
        FieldPanel("valid_from"),
        FieldPanel("valid_until"),
        InlinePanel("exceptions", label="Wyjątki i odwołania"),
    ]

    class Meta:
        ordering = ["weekday", "starts_at", "sort_order"]
        verbose_name = "termin tygodniowy"
        verbose_name_plural = "terminy tygodniowe"

    def clean(self):
        super().clean()
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            raise ValidationError(
                {"ends_at": "Godzina zakończenia musi być późniejsza niż start."}
            )
        if self.ends_at and not self.starts_at:
            raise ValidationError("Podaj godzinę startu przed godziną zakończenia.")
        if self.valid_from and self.valid_until and self.valid_until < self.valid_from:
            raise ValidationError(
                {"valid_until": "Data końcowa nie może poprzedzać początkowej."}
            )
        if self.is_verified and (self.weekday is None or self.starts_at is None):
            raise ValidationError(
                "Potwierdzony termin musi mieć dzień tygodnia i godzinę startu."
            )
        if self.is_verified and not self.venue:
            raise ValidationError("Potwierdzony termin musi mieć podane miejsce.")

    def __str__(self):
        values = [self.get_weekday_display()] if self.weekday is not None else []
        if self.starts_at:
            values.append(self.starts_at.strftime("%H:%M"))
        if self.ends_at and values:
            values[-1] = f"{values[-1]}–{self.ends_at:%H:%M}"
        return ", ".join(values) or "Termin do uzupełnienia"


class ScheduleException(Orderable):
    class Status(models.TextChoices):
        CANCELLED = "cancelled", "Odwołane"
        CHANGED = "changed", "Zmiana terminu lub miejsca"

    session = ParentalKey(
        "home.WeeklySession",
        on_delete=models.CASCADE,
        related_name="exceptions",
    )
    date = models.DateField(verbose_name="Data")
    status = models.CharField(max_length=12, choices=Status.choices)
    starts_at = models.TimeField(null=True, blank=True, verbose_name="Nowa godzina od")
    ends_at = models.TimeField(null=True, blank=True, verbose_name="Nowa godzina do")
    venue = models.CharField(max_length=180, blank=True, verbose_name="Nowe miejsce")
    note = models.CharField(max_length=240, blank=True, verbose_name="Informacja")
    is_verified = models.BooleanField(
        default=False,
        verbose_name="Potwierdzone przez klub",
    )

    panels = [
        FieldPanel("date"),
        FieldPanel("status"),
        FieldPanel("starts_at"),
        FieldPanel("ends_at"),
        FieldPanel("venue"),
        FieldPanel("note"),
        FieldPanel("is_verified"),
    ]

    class Meta:
        ordering = ["date", "sort_order"]
        verbose_name = "zmiana lub odwołanie"
        verbose_name_plural = "zmiany i odwołania"

    def clean(self):
        super().clean()
        if not self.session.is_verified:
            raise ValidationError(
                "Potwierdź termin tygodniowy przed dodaniem wyjątku publicznego."
            )
        if bool(self.starts_at) != bool(self.ends_at):
            raise ValidationError(
                "Podaj obie godziny zmienionego terminu albo żadnej."
            )
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            raise ValidationError(
                {"ends_at": "Godzina zakończenia musi być późniejsza niż start."}
            )
class SportsIndexPage(Page):
    intro = models.CharField(max_length=280, blank=True)
    teaser_title = models.CharField(max_length=100, blank=True)
    teaser_status = models.CharField(max_length=100, blank=True)
    teaser_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    teaser_image_alt = models.CharField(max_length=180, blank=True)

    parent_page_types = ["home.HomePage"]
    subpage_types = ["home.SportSectionPage"]
    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        MultiFieldPanel(
            [
                FieldPanel("teaser_title"),
                FieldPanel("teaser_status"),
                FieldPanel("teaser_image"),
                FieldPanel("teaser_image_alt"),
            ],
            heading="Zapowiedź kolejnej sekcji",
        ),
    ]


class SportSectionPage(Page):
    intro = models.CharField(max_length=280, blank=True)
    description = RichTextField(blank=True, features=["bold", "italic", "ul", "ol"])
    photo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    photo_alt = models.CharField(max_length=180, blank=True)
    schedule_note = models.CharField(max_length=280, blank=True)
    level_note = models.CharField(max_length=160, blank=True)
    first_visit_note = models.CharField(max_length=280, blank=True)
    equipment_note = models.CharField(max_length=280, blank=True)

    parent_page_types = ["home.SportsIndexPage"]
    subpage_types = []
    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("intro"),
                FieldPanel("description"),
                FieldPanel("level_note"),
                FieldPanel("photo"),
                FieldPanel("photo_alt"),
            ],
            heading="Opis sekcji",
        ),
        MultiFieldPanel(
            [
                InlinePanel("weekly_sessions", label="Terminy tygodniowe"),
                FieldPanel("first_visit_note"),
                FieldPanel("equipment_note"),
            ],
            heading="Informacje dla nowych osób",
        ),
    ]

    def get_public_sessions(self, on_date=None):
        on_date = on_date or timezone.localdate()
        return (
            self.weekly_sessions.filter(is_active=True, is_verified=True)
            .filter(Q(valid_from__isnull=True) | Q(valid_from__lte=on_date))
            .filter(Q(valid_until__isnull=True) | Q(valid_until__gte=on_date))
            .order_by("weekday", "starts_at")
        )

    def get_public_exceptions(self, on_date=None):
        on_date = on_date or timezone.localdate()
        return ScheduleException.objects.filter(
            session__page=self,
            is_verified=True,
            date__gte=on_date,
        ).order_by("date", "sort_order")

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["sessions"] = self.get_public_sessions()
        context["schedule_exceptions"] = self.get_public_exceptions()
        return context


class NewsIndexPage(Page):
    intro = models.CharField(max_length=280, blank=True)

    parent_page_types = ["home.HomePage"]
    subpage_types = ["home.NewsArticlePage"]
    content_panels = Page.content_panels + [FieldPanel("intro")]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["articles"] = (
            NewsArticlePage.objects.child_of(self)
            .live()
            .order_by("-published_on")
        )
        return context


class NewsArticlePage(Page):
    published_on = models.DateField()
    intro = models.CharField(max_length=300)
    body = RichTextField(
        blank=True,
        features=["h2", "h3", "bold", "italic", "ul", "ol"],
    )
    source_url = models.URLField(blank=True)

    parent_page_types = ["home.NewsIndexPage"]
    subpage_types = []
    content_panels = Page.content_panels + [
        FieldPanel("published_on"),
        FieldPanel("intro"),
        FieldPanel("body"),
        FieldPanel("source_url"),
    ]


class AchievementsIndexPage(Page):
    intro = models.CharField(max_length=280, blank=True)

    parent_page_types = ["home.HomePage"]
    subpage_types = ["home.AchievementPage"]
    content_panels = Page.content_panels + [FieldPanel("intro")]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["achievements"] = (
            AchievementPage.objects.child_of(self)
            .live()
            .order_by("-published_on")
        )
        return context


class AchievementPage(Page):
    published_on = models.DateField()
    intro = models.CharField(max_length=300)
    body = RichTextField(
        blank=True,
        features=["h2", "h3", "bold", "italic", "ul", "ol"],
    )
    source_url = models.URLField(blank=True)

    parent_page_types = ["home.AchievementsIndexPage"]
    subpage_types = []
    content_panels = Page.content_panels + [
        FieldPanel("published_on"),
        FieldPanel("intro"),
        FieldPanel("body"),
        FieldPanel("source_url"),
    ]


class TournamentsIndexPage(Page):
    intro = models.CharField(max_length=280, blank=True)

    parent_page_types = ["home.HomePage"]
    subpage_types = ["home.TournamentPage"]
    content_panels = Page.content_panels + [FieldPanel("intro")]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["tournaments"] = (
            TournamentPage.objects.child_of(self)
            .live()
            .select_related("hero_image")
            .prefetch_related("categories")
            .order_by("event_date")
        )
        return context


class TournamentPage(Page):
    class Sport(models.TextChoices):
        VOLLEYBALL = "volleyball", "Siatkówka"
        SQUASH = "squash", "Squash"
        BADMINTON = "badminton", "Badminton"
        TENNIS = "tennis", "Tenis"
        OTHER = "other", "Inna dyscyplina"

    class FeeMode(models.TextChoices):
        UNDECIDED = "undecided", "Do ustalenia"
        FREE = "free", "Udział bezpłatny"
        EXTERNAL = "external", "Opłata rozliczana poza stroną"

    sport = models.CharField(
        max_length=20,
        choices=Sport.choices,
        blank=True,
        verbose_name="Dyscyplina",
    )
    event_date = models.DateField(null=True, blank=True)
    event_end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Data zakończenia",
    )
    location = models.CharField(max_length=180, blank=True)
    intro = models.CharField(max_length=300, blank=True)
    hero_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Grafika wydarzenia",
    )
    hero_image_alt = models.CharField(
        max_length=180,
        blank=True,
        verbose_name="Opis grafiki",
        help_text="Pozostaw pusty, jeśli grafika jest wyłącznie dekoracyjna.",
    )
    body = RichTextField(
        blank=True,
        features=["h2", "h3", "bold", "italic", "ul", "ol"],
    )
    source_url = models.URLField(blank=True)
    registration_opens_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Planowane otwarcie zapisów",
    )
    registration_closes_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Planowane zamknięcie zapisów",
    )
    fee_mode = models.CharField(
        max_length=12,
        choices=FeeMode.choices,
        default=FeeMode.UNDECIDED,
        verbose_name="Informacja o opłacie",
    )
    fee_details = models.TextField(
        blank=True,
        verbose_name="Szczegóły opłaty poza stroną",
        help_text="Wyłącznie opis; aplikacja nie obsługuje wpłat.",
    )

    parent_page_types = ["home.TournamentsIndexPage"]
    subpage_types = []
    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("sport"),
                FieldPanel("event_date"),
                FieldPanel("event_end_date"),
                FieldPanel("location"),
            ],
            heading="Dyscyplina, termin i miejsce",
        ),
        FieldPanel("intro"),
        MultiFieldPanel(
            [
                FieldPanel("hero_image"),
                FieldPanel("hero_image_alt"),
            ],
            heading="Grafika wydarzenia",
        ),
        FieldPanel("body"),
        FieldPanel("source_url"),
        MultiFieldPanel(
            [
                InlinePanel("categories", label="Kategorie i limity"),
                FieldPanel("registration_opens_at"),
                FieldPanel("registration_closes_at"),
            ],
            heading="Konfiguracja wydarzenia",
        ),
        MultiFieldPanel(
            [
                FieldPanel("fee_mode"),
                FieldPanel("fee_details"),
            ],
            heading="Informacja o opłacie",
        ),
    ]

    def clean(self):
        super().clean()
        errors = {}
        if (
            self.event_date
            and self.event_end_date
            and self.event_end_date < self.event_date
        ):
            errors["event_end_date"] = (
                "Data zakończenia nie może poprzedzać daty wydarzenia."
            )
        if bool(self.registration_opens_at) != bool(self.registration_closes_at):
            errors["registration_closes_at"] = (
                "Uzupełnij obie daty planowanego okna zapisów albo pozostaw je puste."
            )
        elif (
            self.registration_opens_at
            and self.registration_closes_at
            and self.registration_closes_at <= self.registration_opens_at
        ):
            errors["registration_closes_at"] = (
                "Zamknięcie zapisów musi nastąpić po ich otwarciu."
            )
        if (
            self.fee_mode == self.FeeMode.EXTERNAL
            and not self.fee_details.strip()
        ):
            errors["fee_details"] = (
                "Opisz sposób rozliczenia poza stroną albo wybierz inną opcję."
            )
        if errors:
            raise ValidationError(errors)


class TournamentCategory(Orderable):
    class EntryMode(models.TextChoices):
        INDIVIDUAL = "individual", "Indywidualnie (singiel)"
        PAIR = "pair", "Para"
        TEAM = "team", "Drużyna"

    page = ParentalKey(
        "home.TournamentPage",
        on_delete=models.CASCADE,
        related_name="categories",
    )
    name = models.CharField(max_length=100, verbose_name="Nazwa kategorii")
    entry_mode = models.CharField(
        max_length=12,
        choices=EntryMode.choices,
        default=EntryMode.INDIVIDUAL,
        verbose_name="Format zgłoszenia",
    )
    level = models.CharField(
        max_length=80,
        blank=True,
        verbose_name="Poziom",
    )
    capacity = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        verbose_name="Limit zgłoszeń",
        help_text="Limit osób, par albo drużyn; nie aktywuje zapisów.",
    )
    allow_free_agents = models.BooleanField(
        default=False,
        verbose_name="Dopuszczaj zgłoszenia bez drużyny/pary",
        help_text="Włącz po zatwierdzeniu zasad; demo nie przyjmuje zgłoszeń.",
    )
    waitlist_enabled = models.BooleanField(
        default=False,
        verbose_name="Planuj listę oczekujących",
        help_text="Konfiguracja informacyjna; demo nie przyjmuje zgłoszeń.",
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("entry_mode"),
        FieldPanel("level"),
        FieldPanel("capacity"),
        FieldPanel("allow_free_agents"),
        FieldPanel("waitlist_enabled"),
    ]

    class Meta:
        ordering = ["sort_order"]
        verbose_name = "kategoria turniejowa"
        verbose_name_plural = "kategorie turniejowe"

    def clean(self):
        super().clean()
        if (
            self.allow_free_agents
            and self.entry_mode == self.EntryMode.INDIVIDUAL
        ):
            raise ValidationError(
                {
                    "allow_free_agents": (
                        "Zgłoszenia bez drużyny/pary mają zastosowanie tylko "
                        "do formatu drużynowego albo par."
                    )
                }
            )


class ScheduleIndexPage(Page):
    intro = models.CharField(max_length=280, blank=True)

    parent_page_types = ["home.HomePage"]
    subpage_types = []
    content_panels = Page.content_panels + [FieldPanel("intro")]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        sport_index = (
            self.get_parent()
            .get_children()
            .type(SportsIndexPage)
            .live()
            .specific()
            .first()
        )
        sports = (
            SportSectionPage.objects.child_of(sport_index).live()
            if sport_index
            else SportSectionPage.objects.none()
        )
        context["sport_schedules"] = [
            {
                "sport": sport,
                "sessions": sport.get_public_sessions(),
                "exceptions": sport.get_public_exceptions(),
            }
            for sport in sports
        ]
        return context


class TeamsIndexPage(Page):
    intro = models.CharField(max_length=280, blank=True)

    parent_page_types = ["home.HomePage"]
    subpage_types = ["home.TeamPage"]
    content_panels = Page.content_panels + [FieldPanel("intro")]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["teams"] = TeamPage.objects.child_of(self).live().filter(
            is_approved=True
        )
        return context


class TeamPage(Page):
    season = models.CharField(max_length=80, blank=True)
    section = models.ForeignKey(
        "home.SportSectionPage",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="teams",
        verbose_name="Sekcja",
    )
    intro = models.CharField(max_length=300, blank=True)
    body = RichTextField(
        blank=True,
        features=["h2", "h3", "bold", "italic", "ul", "ol"],
    )
    photo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Zatwierdzone zdjęcie drużyny",
    )
    photo_alt = models.CharField(max_length=180, blank=True)
    is_approved = models.BooleanField(
        default=False,
        verbose_name="Zatwierdzone do publikacji",
    )

    parent_page_types = ["home.TeamsIndexPage"]
    subpage_types = []
    content_panels = Page.content_panels + [
        FieldPanel("season"),
        FieldPanel("section"),
        FieldPanel("intro"),
        FieldPanel("body"),
        FieldPanel("photo"),
        FieldPanel("photo_alt"),
        FieldPanel("is_approved"),
    ]

    def is_publicly_visible(self):
        return self.is_approved

    def serve(self, request, *args, **kwargs):
        if not self.is_publicly_visible():
            raise Http404
        return super().serve(request, *args, **kwargs)


class PartnersIndexPage(Page):
    intro = models.CharField(max_length=280, blank=True)

    parent_page_types = ["home.HomePage"]
    subpage_types = ["home.PartnerPage"]
    content_panels = Page.content_panels + [FieldPanel("intro")]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        today = timezone.localdate()
        context["partners"] = [
            partner
            for partner in PartnerPage.objects.child_of(self).live()
            if partner.is_publicly_visible(today)
        ]
        return context


class PartnerPage(Page):
    class PartnerType(models.TextChoices):
        PARTNER = "partner", "Partner"
        SPONSOR = "sponsor", "Sponsor"

    partner_type = models.CharField(
        max_length=12,
        choices=PartnerType.choices,
        default=PartnerType.PARTNER,
        verbose_name="Rodzaj współpracy",
    )
    website = models.URLField(blank=True, verbose_name="Strona internetowa")
    logo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Zatwierdzone logo",
    )
    logo_alt = models.CharField(max_length=180, blank=True)
    is_approved = models.BooleanField(
        default=False,
        verbose_name="Zatwierdzone do publikacji",
    )
    is_active = models.BooleanField(default=True, verbose_name="Aktywne")
    valid_from = models.DateField(null=True, blank=True, verbose_name="Obowiązuje od")
    valid_until = models.DateField(
        null=True,
        blank=True,
        verbose_name="Obowiązuje do",
    )

    parent_page_types = ["home.PartnersIndexPage"]
    subpage_types = []
    content_panels = Page.content_panels + [
        FieldPanel("partner_type"),
        FieldPanel("website"),
        FieldPanel("logo"),
        FieldPanel("logo_alt"),
        FieldPanel("is_approved"),
        FieldPanel("is_active"),
        FieldPanel("valid_from"),
        FieldPanel("valid_until"),
    ]

    def is_publicly_visible(self, on_date=None):
        on_date = on_date or timezone.localdate()
        return (
            self.is_approved
            and self.is_active
            and (self.valid_from is None or self.valid_from <= on_date)
            and (self.valid_until is None or self.valid_until >= on_date)
        )

    def serve(self, request, *args, **kwargs):
        if not self.is_publicly_visible():
            raise Http404
        return super().serve(request, *args, **kwargs)


class ContentIndexPage(Page):
    intro = models.CharField(max_length=280, blank=True)

    parent_page_types = ["home.HomePage"]
    subpage_types = ["home.ContentPage"]
    content_panels = Page.content_panels + [FieldPanel("intro")]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["content_pages"] = ContentPage.objects.child_of(self).live()
        return context


class ContentPage(Page):
    intro = models.CharField(max_length=300, blank=True)
    body = RichTextField(
        blank=True,
        features=["h2", "h3", "bold", "italic", "ul", "ol"],
    )

    parent_page_types = ["home.ContentIndexPage"]
    subpage_types = []
    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("body"),
    ]
