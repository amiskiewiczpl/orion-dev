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

    subpage_types = ["home.SportsIndexPage"]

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
        context["featured_sport"] = sport_pages.first() if sport_index else None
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
            ],
            heading="Informacje dla nowych osób",
        ),
    ]
