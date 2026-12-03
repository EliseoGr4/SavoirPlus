from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.static import serve

from accounts.views import set_language
from . import pages

urlpatterns = [
    path("", pages.home, name="home"),
    path("manifest.webmanifest", pages.manifest, name="manifest"),
    path("sw.js", pages.service_worker, name="service_worker"),
    path("hors-ligne/", pages.offline, name="offline"),
    path("langue/", set_language, name="set_language"),
    path("admin/", admin.site.urls),
    path("", include((pages.urlpatterns, "pages"))),
    path("", include("accounts.urls")),
    path("", include("catalog.urls")),
    path("", include("learning.urls")),
    path("assistant/", include("assistant.urls")),
    path("notifications/", include("activity.urls")),
    path("gestion/", include("backoffice.urls")),
    # Images publiques déposées (vignettes de matières, photos de profil). Les PDF ne sont jamais servis ici.
    path("media/subjects/<path:path>", serve, {"document_root": settings.MEDIA_ROOT / "subjects"}),
    path("media/avatars/<path:path>", serve, {"document_root": settings.MEDIA_ROOT / "avatars"}),
]


admin.site.site_header = "Savoir+ – administration technique"
admin.site.site_title = "Savoir+"
