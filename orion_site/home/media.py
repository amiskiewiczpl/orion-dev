from django.conf import settings
from django.http import Http404
from django.views.static import serve
from wagtail.images import get_image_model
from wagtail.images.models import Rendition

from home.models import (
    HomePage,
    PartnerPage,
    SportSectionPage,
    SportsIndexPage,
    TeamPage,
)


def _is_public_image(image_id):
    return (
        HomePage.objects.live().filter(hero_image_id=image_id).exists()
        or SportsIndexPage.objects.live().filter(teaser_image_id=image_id).exists()
        or SportSectionPage.objects.live().filter(photo_id=image_id).exists()
        or TeamPage.objects.live()
        .filter(photo_id=image_id, is_approved=True)
        .exists()
        or any(
            partner.is_publicly_visible()
            for partner in PartnerPage.objects.live().filter(logo_id=image_id)
        )
    )


def serve_demo_media(request, path):
    if not settings.DEBUG:
        raise Http404

    if request.user.is_authenticated and request.user.is_staff:
        return serve(request, path, document_root=settings.MEDIA_ROOT)

    image = get_image_model().objects.filter(file=path).first()
    if image is None:
        rendition = (
            Rendition.objects.filter(file=path).select_related("image").first()
        )
        image = rendition.image if rendition else None

    if image is None or not _is_public_image(image.pk):
        raise Http404

    return serve(request, path, document_root=settings.MEDIA_ROOT)
