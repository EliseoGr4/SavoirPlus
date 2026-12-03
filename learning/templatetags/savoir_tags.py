from decimal import Decimal

from django import template
from django.conf import settings
from django.templatetags.static import static
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.html import format_html
from django.utils.translation import gettext as _
from django.utils.translation import ngettext

register = template.Library()


@register.filter
def level_label(value):
    labels = {"easy": _("Facile"), "medium": _("Moyen"), "hard": _("Difficile")}
    return labels.get(str(value), str(value))


@register.filter
def pct(value):
    """75.00 -> « 75 % », 66.67 -> « 66,7 % » (séparateur décimal selon la langue)."""
    if value is None or value == "":
        return "–"
    value = Decimal(value)
    sep = "," if (translation_lang() == "fr") else "."
    text = f"{int(value)}" if value == value.to_integral() else f"{value:.1f}".replace(".", sep)
    return f"{text} %"


@register.filter
def pct0(value):
    """Pourcentage arrondi à l'unité (« 67 % »)."""
    if value is None or value == "":
        return "–"
    return f"{Decimal(value):.0f} %"


@register.filter
def intval(value):
    try:
        return int(round(float(value)))
    except (TypeError, ValueError):
        return 0


@register.filter
def points(value):
    if value is None:
        return "0"
    value = Decimal(value)
    return f"{int(value)}" if value == value.to_integral() else f"{value.normalize():f}".replace(".", ",")


def translation_lang():
    from django.utils.translation import get_language

    return (get_language() or "fr")[:2]


@register.simple_tag
def icon(name, cls=""):
    return format_html('<svg class="icon {}" aria-hidden="true"><use href="#i-{}"></use></svg>', cls, name)


@register.simple_tag
def asset(path):
    """Chemin d'une image : adresse https:// telle quelle, sinon fichier de static/."""
    if not path:
        return ""
    return path if path.startswith(("http://", "https://", "/")) else static(path)


@register.simple_tag
def subject_image(subject):
    """Vignette d'une matière : fichier déposé, sinon adresse en ligne (si autorisée), sinon vide."""
    if subject is None:
        return ""
    if subject.image:
        return subject.image.url
    if subject.image_url and settings.USE_ONLINE_IMAGES:
        return subject.image_url
    return ""


@register.simple_tag
def avatar_url(user):
    if getattr(user, "avatar", None):
        return user.avatar.url
    return ""


@register.filter
def letter(index):
    return "ABCDEFGH"[int(index)]


@register.filter
def ago(value):
    """Temps relatif court : « Il y a 2 h », « Hier », « Il y a 3 j », puis la date."""
    if not value:
        return ""
    now = timezone.now()
    delta = now - value
    seconds = delta.total_seconds()
    if seconds < 60:
        return _("À l’instant")
    if seconds < 3600:
        n = int(seconds // 60)
        return _("Il y a %(n)s min") % {"n": n}
    local_now, local_value = timezone.localtime(now), timezone.localtime(value)
    days = (local_now.date() - local_value.date()).days
    if days == 0:
        n = int(seconds // 3600)
        return _("Il y a %(n)s h") % {"n": n}
    if days == 1:
        return _("Hier")
    if days < 7:
        return ngettext("Il y a %(n)s j", "Il y a %(n)s j", days) % {"n": days}
    return date_format(local_value, "j M")


@register.filter
def dayname(value):
    """« Aujourd’hui », « Hier » ou « 17 novembre »."""
    if not value:
        return ""
    local_now, local_value = timezone.localtime(timezone.now()).date(), timezone.localtime(value).date()
    days = (local_now - local_value).days
    if days == 0:
        return _("Aujourd’hui")
    if days == 1:
        return _("Hier")
    return date_format(local_value, "j F")


@register.filter
def stars(value):
    """Note sur 5 -> étoiles pleines/vides (HTML)."""
    try:
        n = int(round(float(value or 0)))
    except (TypeError, ValueError):
        n = 0
    return format_html('<span class="stars" aria-label="{}">{}<span class="off">{}</span></span>',
                       _("%(n)s sur 5") % {"n": n}, "★" * n, "★" * (5 - n))


@register.simple_tag(takes_context=True)
def qs(context, **kwargs):
    """Reconstruit la chaîne de requête courante en remplaçant certaines clés."""
    params = context["request"].GET.copy()
    for k, v in kwargs.items():
        if v in (None, ""):
            params.pop(k, None)
        else:
            params[k] = v
    return params.urlencode()


@register.filter
def get_item(mapping, key):
    try:
        return mapping.get(key)
    except AttributeError:
        return None
