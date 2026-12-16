from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from wagtail.models import GroupPagePermission, Page

CONTENT_EDITOR_GROUP = "Orion — redaktor treści"
PUBLISHER_GROUP = "Orion — publikujący"
TOURNAMENT_EDITOR_GROUP = "Orion — szkice turniejów"
SPORT_COORDINATOR_GROUP_PREFIX = "Orion — koordynator "
SPORT_COORDINATOR_LABELS = {
    "siatkowka": "siatkówki",
    "squash": "squasha",
    "badminton": "badmintona",
    "tenis": "tenisa",
}


def _ensure_group(name):
    group, _ = Group.objects.get_or_create(name=name)
    admin_permission = Permission.objects.get(
        content_type__app_label="wagtailadmin",
        codename="access_admin",
    )
    group.permissions.add(admin_permission)
    return group


def _grant_page_permissions(group, page, *permission_types):
    page_content_type = ContentType.objects.get_for_model(Page)
    for permission_type in permission_types:
        permission = Permission.objects.get(
            content_type=page_content_type,
            codename=f"{permission_type}_page",
        )
        GroupPagePermission.objects.get_or_create(
            group=group,
            page=page,
            permission=permission,
        )


def ensure_demo_roles(homepage, indices, sport_pages):
    """Create scoped staff groups without creating users or credentials."""
    content_editor = _ensure_group(CONTENT_EDITOR_GROUP)
    for index_name in (
        "news",
        "achievements",
        "teams",
        "partners",
        "content",
    ):
        _grant_page_permissions(
            content_editor,
            indices[index_name],
            "add",
            "change",
        )

    tournament_editor = _ensure_group(TOURNAMENT_EDITOR_GROUP)
    _grant_page_permissions(
        tournament_editor,
        indices["tournaments"],
        "add",
        "change",
    )

    publisher = _ensure_group(PUBLISHER_GROUP)
    _grant_page_permissions(publisher, homepage, "add", "change", "publish")

    for slug, sport_page in sport_pages.items():
        coordinator = _ensure_group(
            f"{SPORT_COORDINATOR_GROUP_PREFIX}{SPORT_COORDINATOR_LABELS[slug]}"
        )
        _grant_page_permissions(coordinator, sport_page, "change", "publish")

    return {
        "content_editor": content_editor,
        "publisher": publisher,
        "tournament_editor": tournament_editor,
    }
