from django.conf import settings


def site(request):
    ctx = {
        "SITE_NAME": settings.SITE_NAME,
        "SITE_TAGLINE": settings.SITE_TAGLINE,
        "SITE_IMAGES": settings.SITE_IMAGES,
        "USE_ONLINE_IMAGES": settings.USE_ONLINE_IMAGES,
        "AI_PROVIDER": settings.AI_PROVIDER,
    }
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated:
        from activity.models import Notification

        recent = list(Notification.objects.filter(user=user)[:6])
        ctx["notif_recent"] = recent
        ctx["notif_unread"] = Notification.objects.filter(user=user, read_at__isnull=True).count()
    return ctx
