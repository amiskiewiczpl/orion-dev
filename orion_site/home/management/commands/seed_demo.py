from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from wagtail.models import Page, Site

from home.models import HomePage


class Command(BaseCommand):
    help = "Tworzy lub aktualizuje fikcyjną stronę startową demo."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError(
                "Polecenie seed_demo działa wyłącznie przy DJANGO_DEBUG=true."
            )

        root_page = Page.get_first_root_node()
        homepage = HomePage.objects.filter(slug="home", depth=2).first()

        if homepage is None:
            homepage = HomePage(title="Orion Poznań", slug="home")
            root_page.add_child(instance=homepage)

        homepage.title = "Orion Poznań"
        homepage.intro = "Sport, który nas łączy."
        homepage.save_revision().publish()

        site = Site.objects.filter(is_default_site=True).first()
        if site is None:
            Site.objects.create(
                hostname="localhost",
                root_page=homepage,
                site_name="Orion Poznań",
                is_default_site=True,
            )
        else:
            site.root_page = homepage
            site.site_name = "Orion Poznań"
            site.save()

        self.stdout.write(self.style.SUCCESS("Strona startowa demo jest gotowa."))
