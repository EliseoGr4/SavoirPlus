"""Pages publiques : accueil, pages légales, aide, PWA (manifeste et service worker)."""
import json

from django.conf import settings
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.urls import path, reverse
from django.views.decorators.cache import cache_control

from catalog.models import Course, Subject


def home(request):
    if request.user.is_authenticated:
        from accounts.views import home_url_for

        return redirect(home_url_for(request.user))
    published = Course.objects.filter(status=Course.Status.PUBLISHED)
    featured = list(
        published.select_related("subject__domain").annotate(n_quiz=Count("quizzes", filter=Q(quizzes__status="published"), distinct=True))
        .order_by("-published_at")
    )
    # Les cours dont la matière a une vignette d'abord (vitrine plus parlante).
    featured = sorted(featured, key=lambda c: not (c.subject.image or c.subject.image_url))[:3]
    return render(
        request,
        "pages/home.html",
        {
            "count_courses": published.count(),
            "count_subjects": Subject.objects.filter(courses__status=Course.Status.PUBLISHED).distinct().count(),
            "featured": featured,
        },
    )


def privacy(request):
    return render(request, "pages/privacy.html")


def terms(request):
    return render(request, "pages/terms.html")


def help_page(request):
    return render(request, "pages/help.html")


def offline(request):
    return render(request, "pages/offline.html")


@cache_control(max_age=3600)
def manifest(request):
    data = {
        "name": settings.SITE_NAME,
        "short_name": settings.SITE_NAME,
        "description": "Cours, quiz et assistant pédagogique.",
        "start_url": reverse("home"),
        "scope": "/",
        "display": "standalone",
        "background_color": "#F4F7F5",
        "theme_color": "#153D3A",
        "lang": "fr",
        "icons": [
            {"src": static("img/icon-192.png"), "sizes": "192x192", "type": "image/png"},
            {"src": static("img/icon-512.png"), "sizes": "512x512", "type": "image/png"},
            {"src": static("img/icon-512.png"), "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    return HttpResponse(json.dumps(data), content_type="application/manifest+json")


@cache_control(no_cache=True)
def service_worker(request):
    """Service worker servi à la racine (portée « / ») : met en cache l'interface et les PDF enregistrés."""
    precache = [
        static("css/savoirplus.css"),
        static("js/app.js"),
        static("fonts/inter-latin-400-normal.woff2"),
        static("fonts/inter-latin-600-normal.woff2"),
        static("fonts/lora-latin-400-normal.woff2"),
        static("img/icon.svg"),
        static("vendor/pdfjs/pdf.min.mjs"),
        static("vendor/pdfjs/pdf.worker.min.mjs"),
        reverse("offline"),
    ]
    content = render(request, "pages/sw.js", {"precache": json.dumps(precache), "offline_url": reverse("offline")}).content
    response = HttpResponse(content, content_type="application/javascript")
    response["Service-Worker-Allowed"] = "/"
    return response


app_name = "pages"
urlpatterns = [
    path("confidentialite/", privacy, name="privacy"),
    path("conditions-utilisation/", terms, name="terms"),
    path("aide/", help_page, name="help"),
]
