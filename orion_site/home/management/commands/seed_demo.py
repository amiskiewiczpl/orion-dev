from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from wagtail.images import get_image_model
from wagtail.models import Page, Site

from home.models import HomePage, SportSectionPage, SportsIndexPage


def get_demo_image(title, filename):
    image_model = get_image_model()
    image = image_model.objects.filter(title=title).first()
    if image is not None:
        return image

    image_path = (
        settings.BASE_DIR
        / "home"
        / "static"
        / "home"
        / "images"
        / filename
    )
    if not image_path.is_file():
        raise CommandError(f"Brak pliku obrazu demo: {image_path}")

    image = image_model(title=title)
    with image_path.open("rb") as image_file:
        image.file.save(image_path.name, File(image_file), save=True)
    return image


class Command(BaseCommand):
    help = "Tworzy lub aktualizuje fikcyjną stronę startową demo."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError(
                "Polecenie seed_demo działa wyłącznie przy DJANGO_DEBUG=true."
            )

        home_image = get_demo_image(
            "Orion — siatkówka", "volleyball-team-960.webp"
        )
        badminton_image = get_demo_image(
            "Orion — badminton", "badminton-team-900.webp"
        )

        root_page = Page.get_first_root_node()
        homepage = HomePage.objects.filter(slug="home", depth=2).first()

        if homepage is None:
            homepage = HomePage(title="Orion Poznań", slug="home")
            root_page.add_child(instance=homepage)

        homepage.title = "Orion Poznań"
        homepage.hero_title = "Sport, który nas łączy."
        homepage.intro = (
            "Klub sportowy LGBT+ z Poznania, który buduje wspólnotę przez sport."
        )
        homepage.eyebrow = "Klub sportowy LGBT+ · Poznań"
        homepage.hero_image = home_image
        homepage.hero_image_alt = (
            "Zawodnik Oriona wyskakuje do ataku podczas gry w siatkówkę."
        )
        homepage.achievement_year = 2024
        homepage.achievement_title = "Dwa srebra na Dragon Balls Kraków Cup"
        homepage.achievement_source = (
            "https://orionpoznan.pl/orion-na-dragon-balls-krakow-cup/"
        )
        homepage.save_revision().publish()

        sports_index = (
            SportsIndexPage.objects.child_of(homepage)
            .filter(slug="sport")
            .first()
        )
        if sports_index is None:
            sports_index = SportsIndexPage(title="Sport", slug="sport")
            homepage.add_child(instance=sports_index)

        sports_index.title = "Sport"
        sports_index.intro = (
            "Znajdź swoją dyscyplinę, poznaj ludzi i dołącz do gry."
        )
        sports_index.teaser_title = "Badminton"
        sports_index.teaser_status = "Podstrona w przygotowaniu"
        sports_index.teaser_image = badminton_image
        sports_index.teaser_image_alt = (
            "Osoby grające w badmintona na korcie."
        )
        sports_index.save_revision().publish()

        volleyball = (
            SportSectionPage.objects.child_of(sports_index)
            .filter(slug="siatkowka")
            .first()
        )
        if volleyball is None:
            volleyball = SportSectionPage(
                title="Siatkówka",
                slug="siatkowka",
            )
            sports_index.add_child(instance=volleyball)

        volleyball.title = "Siatkówka"
        volleyball.intro = (
            "Wspólna gra, treningi i sportowa energia w drużynie."
        )
        volleyball.description = (
            "<p>Sekcja łączy wspólne granie z treningami prowadzonymi "
            "przez trenera. Gramy na różnych poziomach zaawansowania.</p>"
        )
        volleyball.photo = home_image
        volleyball.photo_alt = (
            "Zawodnik Oriona wyskakuje do ataku podczas gry w siatkówkę."
        )
        volleyball.level_note = "Grupy dla różnych poziomów zaawansowania"
        volleyball.schedule_note = (
            "Aktualne dni, godziny i miejsce treningów czekają "
            "na potwierdzenie przez klub."
        )
        volleyball.first_visit_note = (
            "Przed wizytą skontaktuj się z klubem, aby potwierdzić "
            "najbliższy termin i możliwości dołączenia."
        )
        volleyball.save_revision().publish()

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
