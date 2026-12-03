"""Notifications (cloche + e-mail selon les préférences) et journal d'activités."""
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.utils import translation

from .models import ActivityLog, Notification

logger = logging.getLogger("savoirplus")

# type de notification -> préférence de l'utilisateur qui l'autorise
PREFERENCE = {
    Notification.Kind.NEW_COURSE: "notify_new_courses",
    Notification.Kind.RESULT: "notify_results",
    Notification.Kind.CERTIFICATION: "notify_results",
    Notification.Kind.REMINDER: "notify_reminders",
    Notification.Kind.ASSISTANT: "notify_assistant",
}
# types également envoyés par e-mail (si la préférence est active)
EMAILED = {Notification.Kind.NEW_COURSE, Notification.Kind.CERTIFICATION, Notification.Kind.REMINDER}


def wants(user, kind):
    pref = PREFERENCE.get(kind)
    return True if pref is None else bool(getattr(user, pref, True))


def send_email(to, subject, body):
    """Envoie un e-mail texte ; ne bloque jamais l'application en cas d'échec SMTP."""
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [to], fail_silently=False)
        return True
    except Exception:  # serveur SMTP absent ou refus
        logger.exception("Échec d'envoi d'e-mail à %s", to)
        return False


def notify(user, kind, title, body="", url="", email=None):
    """Crée une notification si l'utilisateur l'accepte ; l'envoie par e-mail pour les types concernés."""
    if not user.is_active or not wants(user, kind):
        return None
    notif = Notification.objects.create(user=user, kind=kind, title=title[:200], body=body, url=url[:300])
    if email is None:
        email = kind in EMAILED
    if email and user.email:
        link = f"\n\n{settings.SITE_URL}{url}" if url else ""
        with translation.override(user.language or settings.LANGUAGE_CODE):
            ok = send_email(user.email, f"{settings.SITE_NAME} · {title}", f"{body}{link}")
        if ok:
            Notification.objects.filter(pk=notif.pk).update(emailed=True)
    return notif


def notify_many(users, kind, title, body="", url=""):
    return [n for n in (notify(u, kind, title, body, url) for u in users) if n]


def log(actor, kind, label, detail=""):
    return ActivityLog.objects.create(actor=actor, kind=kind, label=str(label)[:255], detail=str(detail)[:255])
