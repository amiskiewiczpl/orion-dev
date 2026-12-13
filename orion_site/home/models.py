from django.db import models
from wagtail.admin.panels import FieldPanel
from wagtail.models import Page


class HomePage(Page):
    intro = models.CharField(max_length=280, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
    ]
