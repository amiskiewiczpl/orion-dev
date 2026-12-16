from django.conf import settings
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import include, path
from home.media import serve_demo_media
from home.views import healthz
from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("admin/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    path("healthz/", healthz, name="healthz"),
]

media_route = settings.MEDIA_URL.lstrip("/")
if not media_route.endswith("/"):
    media_route += "/"
urlpatterns += [
    path(f"{media_route}<path:path>", serve_demo_media),
]

if settings.DEBUG:
    urlpatterns += staticfiles_urlpatterns()

urlpatterns.append(path("", include(wagtail_urls)))
