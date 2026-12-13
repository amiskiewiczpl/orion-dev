from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.fields import RichTextField
from wagtail.models import Page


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
        sport_pages = (
            sport_index.get_children().live().specific() if sport_index else []
        )
        context["sport_pages"] = sport_pages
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
        return context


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
                FieldPanel("schedule_note"),
                FieldPanel("first_visit_note"),
                FieldPanel("equipment_note"),
            ],
            heading="Informacje dla nowych osób",
        ),
    ]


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
            .order_by("event_date")
        )
        return context


class TournamentPage(Page):
    event_date = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=180, blank=True)
    intro = models.CharField(max_length=300, blank=True)
    body = RichTextField(
        blank=True,
        features=["h2", "h3", "bold", "italic", "ul", "ol"],
    )
    source_url = models.URLField(blank=True)

    parent_page_types = ["home.TournamentsIndexPage"]
    subpage_types = []
    content_panels = Page.content_panels + [
        FieldPanel("event_date"),
        FieldPanel("location"),
        FieldPanel("intro"),
        FieldPanel("body"),
        FieldPanel("source_url"),
    ]
