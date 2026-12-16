from datetime import date, time

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from wagtail.images import get_image_model
from wagtail.models import Page, Site

from home.models import (
    AchievementPage,
    AchievementsIndexPage,
    ContentIndexPage,
    HomePage,
    NewsArticlePage,
    NewsIndexPage,
    PartnersIndexPage,
    ScheduleIndexPage,
    SportSectionPage,
    SportsIndexPage,
    TeamsIndexPage,
    TournamentsIndexPage,
    WeeklySession,
)
from home.permissions import ensure_demo_roles


def get_or_create_child(model, parent, title, slug, **defaults):
    page = model.objects.child_of(parent).filter(slug=slug).first()
    if page is None:
        page = model(title=title, slug=slug, **defaults)
        parent.add_child(instance=page)
    page.title = title
    return page


def publish(page):
    page.save_revision().publish()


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
        squash_image = get_demo_image(
            "Orion — squash", "squash-team-900.webp"
        )
        badminton_image = get_demo_image(
            "Orion — badminton", "badminton-team-900.webp"
        )
        tennis_image = get_demo_image(
            "Orion — tenis", "tennis-team-900.webp"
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
        sports_index.teaser_title = ""
        sports_index.teaser_status = ""
        sports_index.teaser_image = None
        sports_index.teaser_image_alt = ""
        publish(sports_index)

        sports = [
            {
                "slug": "siatkowka",
                "title": "Siatkówka",
                "intro": "Wspólna gra, treningi i sportowa energia w drużynie.",
                "description": (
                    "<p>Gramy w kółku, bez przypisanych pozycji i "
                    "przejść między ustawieniami. Na bardziej "
                    "zaawansowanym poziomie możliwa jest gra z pozycjami.</p>"
                    "<p>W podstawowej grze zespół ma do trzech odbić, "
                    "żeby przebić piłkę nad siatką. Zajęcia łączą naukę "
                    "i wspólną grę.</p>"
                ),
                "photo": home_image,
                "photo_alt": (
                    "Zawodnik Oriona wyskakuje do ataku podczas gry "
                    "w siatkówkę."
                ),
                "level_note": (
                    "Różne poziomy zaawansowania; od gry w kółku "
                    "po zaawansowane ustawienia."
                ),
                "first_visit_note": (
                    "Najpierw dołącz do klubu; zapisać się na zajęcia "
                    "można po dołączeniu. Przed treningiem warto poznać "
                    "podstawowe zasady gry."
                ),
                "equipment_note": (
                    "Wygodny strój sportowy, czyste obuwie halowe "
                    "i woda. Ochraniacze na kolana są opcjonalne."
                ),
            },
            {
                "slug": "squash",
                "title": "Squash",
                "intro": "Otwarta gra i treningi na każdym poziomie.",
                "description": (
                    "<p>W sekcji spotykają się osoby początkujące "
                    "i zaawansowane. Możesz poznawać grę stopniowo "
                    "i rozwijać swoje umiejętności w swoim tempie.</p>"
                    "<p>W squasha odbija się piłkę o przednią ścianę; "
                    "po odbiciu od podłogi można zagrać ją raz. "
                    "Bezpieczeństwo i przestrzeń dla drugiej osoby "
                    "są ważną częścią gry.</p>"
                ),
                "photo": squash_image,
                "photo_alt": (
                    "Trzech zawodników z rakietami na korcie do squasha."
                ),
                "level_note": "Dla wszystkich poziomów zaawansowania.",
                "first_visit_note": (
                    "Najpierw dołącz do klubu; zapisać się na zajęcia "
                    "można po dołączeniu. Przed treningiem warto poznać "
                    "podstawowe zasady gry."
                ),
                "equipment_note": (
                    "Rakieta do squasha, piłka, wygodny strój sportowy, "
                    "buty halowe i woda. O możliwość wypożyczenia sprzętu "
                    "zapytaj przed pierwszym treningiem."
                ),
            },
            {
                "slug": "badminton",
                "title": "Badminton",
                "intro": "Wspólne granie i trening dla osób o różnym doświadczeniu.",
                "description": (
                    "<p>Sekcja jest otwarta zarówno dla osób, które już "
                    "grają, jak i tych, które chcą zacząć. Spotykamy się "
                    "na treningach i wspólnej grze.</p>"
                    "<p>Można grać w singla lub debla. Wymiana kończy się, "
                    "gdy lotka spadnie na kort, wyleci poza pole albo "
                    "nie przejdzie nad siatką.</p>"
                ),
                "photo": badminton_image,
                "photo_alt": "Osoby grające w badmintona na korcie.",
                "level_note": (
                    "Dla osób grających i rozpoczynających przygodę "
                    "z badmintonem."
                ),
                "first_visit_note": (
                    "Najpierw dołącz do klubu; zapisać się na zajęcia "
                    "można po dołączeniu. Przed treningiem warto poznać "
                    "podstawowe zasady gry."
                ),
                "equipment_note": (
                    "Rakieta, buty halowe o niebrudzącej podeszwie, "
                    "wygodny strój sportowy i woda. O lotki zapytaj "
                    "przed pierwszym treningiem."
                ),
            },
            {
                "slug": "tenis",
                "title": "Tenis",
                "intro": "Gra i treningi w przyjaznej, sportowej atmosferze.",
                "description": (
                    "<p>Spotykamy się na wspólnej grze i treningach. "
                    "Zajęcia są przeznaczone dla grup średniozaawansowanych "
                    "i zaawansowanych.</p>"
                    "<p>Wymiana toczy się przez siatkę; po stronie kortu "
                    "piłka może odbić się od podłoża najwyżej raz. "
                    "Przed grą warto przypomnieć sobie zasady serwisu "
                    "i punktacji.</p>"
                ),
                "photo": tennis_image,
                "photo_alt": (
                    "Zawodnik Oriona grający w tenisa na korcie."
                ),
                "level_note": (
                    "Grupy średniozaawansowane i zaawansowane."
                ),
                "first_visit_note": (
                    "Najpierw dołącz do klubu; zapisać się na zajęcia "
                    "można po dołączeniu. Przed treningiem warto poznać "
                    "podstawowe zasady gry."
                ),
                "equipment_note": (
                    "Rakieta, wygodny strój, buty odpowiednie do kortu "
                    "i woda. Korty mają nawierzchnię typu hard; obuwie "
                    "powinno być czyste i niebrudzące."
                ),
            },
        ]

        weekly_sessions_by_slug = {
            "siatkowka": [
                {
                    "weekday": WeeklySession.Weekday.MONDAY,
                    "starts_at": time(20, 45),
                    "ends_at": None,
                    "venue": "Sala na os. Kopernika",
                },
                {
                    "weekday": WeeklySession.Weekday.WEDNESDAY,
                    "starts_at": time(20, 45),
                    "ends_at": None,
                    "venue": "Sala na os. Kopernika",
                },
            ],
            "squash": [
                {
                    "weekday": WeeklySession.Weekday.TUESDAY,
                    "starts_at": time(19, 0),
                    "ends_at": time(21, 0),
                    "venue": "Fabryka Formy, Korty Arena",
                    "address": "ul. Reymonta 35, Poznań",
                },
            ],
            "badminton": [
                {
                    "weekday": WeeklySession.Weekday.THURSDAY,
                    "starts_at": time(20, 0),
                    "ends_at": time(22, 0),
                    "venue": "Fabryka Formy, Korty Arena",
                    "address": "ul. Reymonta 35, Poznań",
                },
            ],
            "tenis": [
                {
                    "weekday": WeeklySession.Weekday.FRIDAY,
                    "starts_at": time(19, 30),
                    "ends_at": time(21, 30),
                    "venue": "Park Tenisowy Olimpia",
                    "address": "ul. Warmińska 1, Poznań",
                },
            ],
        }
        sport_pages = {}
        for sport_data in sports:
            sport_page = get_or_create_child(
                SportSectionPage,
                sports_index,
                sport_data["title"],
                sport_data["slug"],
            )
            for field, value in sport_data.items():
                if field != "slug":
                    setattr(sport_page, field, value)
            publish(sport_page)
            sport_pages[sport_data["slug"]] = sport_page
            sessions = weekly_sessions_by_slug[sport_data["slug"]]
            for position, session_data in enumerate(sessions):
                WeeklySession.objects.update_or_create(
                    page=sport_page,
                    sort_order=position,
                    defaults={
                        **session_data,
                        "address": session_data.get("address", ""),
                        "is_verified": False,
                        "is_active": True,
                        "valid_from": None,
                        "valid_until": None,
                    },
                )
            WeeklySession.objects.filter(page=sport_page).exclude(
                sort_order__in=range(len(sessions))
            ).delete()

        news_index = get_or_create_child(
            NewsIndexPage,
            homepage,
            "Aktualności",
            "aktualnosci",
        )
        news_index.intro = (
            "Historie, osiągnięcia i wydarzenia, które tworzą życie Oriona."
        )
        publish(news_index)

        news_items = [
            {
                "slug": "trzy-turnieje-w-pol-roku",
                "title": "Trzy turnieje w pół roku! Tak działa Orion",
                "published_on": "2026-06-30",
                "intro": (
                    "W pierwszej połowie 2026 roku Orion zorganizował "
                    "turnieje w squashu, badmintonie i siatkówce."
                ),
                "body": (
                    "<p>W pierwszej połowie 2026 roku w Poznaniu odbyły "
                    "się trzy turnieje organizowane przez Orion: squashowy "
                    "G.O.A.T. Cup, badmintonowy PaletCup i Tęczowy Puchar "
                    "Polski w siatkówce. Według relacji klubu wydarzenia "
                    "zgromadziły łącznie ponad 300 osób.</p>"
                    "<p>To archiwalna relacja z wydarzeń, które już się "
                    "odbyły. Informacje o kolejnych turniejach będą "
                    "publikowane po potwierdzeniu terminów.</p>"
                ),
                "source_url": (
                    "https://orionpoznan.pl/trzy-turnieje-w-pol-roku-tak-dziala-orion/"
                ),
            },
            {
                "slug": "goat-cup-2026-zapowiedz",
                "title": "Wystartowała rejestracja na squashowy turniej G.O.A.T. CUP",
                "published_on": "2026-01-30",
                "intro": (
                    "Archiwalna zapowiedź turnieju G.O.A.T. Cup 2026 "
                    "w squashu."
                ),
                "body": (
                    "<p>W styczniu 2026 roku klub zapowiedział turniej "
                    "G.O.A.T. Cup, którego mecze planowano na 21 marca "
                    "2026 roku w Stacji Podolany. To historyczny wpis "
                    "dotyczący zakończonego terminu.</p>"
                    "<p>Nie prowadzimy zapisów do tej edycji. Aktualne "
                    "informacje o nowych turniejach pojawią się tutaj "
                    "po ich ogłoszeniu.</p>"
                ),
                "source_url": (
                    "https://orionpoznan.pl/wystartowala-rejestracja-na-squashowy-turniej-g-o-a-t-cup/"
                ),
            },
            {
                "slug": "orion-dolacza-do-eglsf",
                "title": "Orion Poznań dołącza do EGLSF!",
                "published_on": "2025-08-30",
                "intro": (
                    "Klub poinformował o dołączeniu do EGLSF, europejskiej "
                    "federacji skupiającej organizacje sportowe LGBT+."
                ),
                "body": (
                    "<p>W sierpniu 2025 roku Orion Poznań ogłosił "
                    "dołączenie do EGLSF, europejskiej federacji "
                    "skupiającej organizacje sportowe LGBT+.</p>"
                    "<p>Wpis opisuje klubową wiadomość i jej znaczenie "
                    "dla międzynarodowej współpracy sportowej.</p>"
                ),
                "source_url": (
                    "https://orionpoznan.pl/orion-poznan-dolacza-do-eglsf/"
                ),
            },
            {
                "slug": "teczowy-puchar-polski-2025",
                "title": "Największy w Polsce turniej tęczowej siatkówki w Poznaniu",
                "published_on": "2025-06-17",
                "intro": (
                    "Archiwalna zapowiedź trzeciego Tęczowego Pucharu "
                    "Polski w siatkówce."
                ),
                "body": (
                    "<p>W czerwcu 2025 roku Poznań gościł trzecią edycję "
                    "Tęczowego Pucharu Polski. Wydarzenie łączyło "
                    "rywalizację amatorskich drużyn siatkarskich "
                    "z otwartą i integracyjną atmosferą.</p>"
                    "<p>To archiwalna zapowiedź wydarzenia z 2025 roku. "
                    "Nie zawiera aktualnych informacji o zapisach.</p>"
                ),
                "source_url": (
                    "https://orionpoznan.pl/najwiekszy-w-polsce-turniej-teczowej-siatkowki-odbywa-sie-w-poznaniu/"
                ),
            },
        ]

        for item in news_items:
            article = get_or_create_child(
                NewsArticlePage,
                news_index,
                item["title"],
                item["slug"],
                published_on=date.fromisoformat(item["published_on"]),
                intro=item["intro"],
            )
            for field, value in item.items():
                if field not in {"slug", "title"}:
                    if field == "published_on":
                        value = date.fromisoformat(value)
                    setattr(article, field, value)
            publish(article)

        achievements_index = get_or_create_child(
            AchievementsIndexPage,
            homepage,
            "Sukcesy",
            "sukcesy",
        )
        achievements_index.intro = (
            "Wyniki, które są efektem wspólnej pracy i zaangażowania."
        )
        publish(achievements_index)

        dragon_balls = get_or_create_child(
            AchievementPage,
            achievements_index,
            "Dwa srebra na Dragon Balls Kraków Cup",
            "dwa-srebra-dragon-balls-krakow-cup",
            published_on=date(2024, 7, 13),
            intro="Drużyny Oriona wróciły z Krakowa z dwoma srebrnymi medalami.",
        )
        dragon_balls.published_on = date(2024, 7, 13)
        dragon_balls.intro = (
            "Drużyny Oriona wróciły z Krakowa z dwoma srebrnymi medalami."
        )
        dragon_balls.body = (
            "<p>Podczas turnieju Dragon Balls w Krakowie Orion "
            "reprezentowały cztery drużyny. Srebrne medale zdobyły "
            "House of Orion oraz Drapieżne Kicie.</p>"
            "<p>W wydarzeniu uczestniczyły drużyny z Polski i innych "
            "krajów europejskich.</p>"
        )
        dragon_balls.source_url = (
            "https://orionpoznan.pl/orion-na-dragon-balls-krakow-cup/"
        )
        publish(dragon_balls)

        tournaments_index = get_or_create_child(
            TournamentsIndexPage,
            homepage,
            "Turnieje",
            "turnieje",
        )
        tournaments_index.intro = (
            "Ogłoszenia o kolejnych wydarzeniach pojawią się po "
            "potwierdzeniu przez klub."
        )
        publish(tournaments_index)

        schedule_index = get_or_create_child(
            ScheduleIndexPage,
            homepage,
            "Grafik treningów",
            "grafik",
        )
        schedule_index.intro = (
            "Publicznie pokazujemy wyłącznie terminy potwierdzone przez klub."
        )
        publish(schedule_index)

        teams_index = get_or_create_child(
            TeamsIndexPage,
            homepage,
            "Drużyny",
            "druzyny",
        )
        teams_index.intro = ""
        publish(teams_index)

        partners_index = get_or_create_child(
            PartnersIndexPage,
            homepage,
            "Współpraca",
            "wspolpraca",
        )
        partners_index.intro = ""
        publish(partners_index)

        content_index = get_or_create_child(
            ContentIndexPage,
            homepage,
            "Dokumenty i informacje",
            "dokumenty",
        )
        content_index.intro = ""
        publish(content_index)

        ensure_demo_roles(
            homepage,
            {
                "news": news_index,
                "achievements": achievements_index,
                "tournaments": tournaments_index,
                "teams": teams_index,
                "partners": partners_index,
                "content": content_index,
            },
            sport_pages,
        )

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
