from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Notification(models.Model):
    """Notification affichée sous la cloche (et éventuellement envoyée par e-mail)."""

    class Kind(models.TextChoices):
        NEW_COURSE = "new_course", _("Nouveau cours")
        RESULT = "result", _("Résultat de quiz")
        CERTIFICATION = "certification", _("Certification")
        REMINDER = "reminder", _("Rappel de révision")
        ASSISTANT = "assistant", _("Assistant")
        INFO = "info", _("Information")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications", verbose_name="destinataire")
    kind = models.CharField("type", max_length=20, choices=Kind.choices, default=Kind.INFO)
    title = models.CharField("titre", max_length=200)
    body = models.TextField("message", blank=True)
    url = models.CharField("lien", max_length=300, blank=True)
    created_at = models.DateTimeField("créée le", auto_now_add=True)
    read_at = models.DateTimeField("lue le", null=True, blank=True)
    emailed = models.BooleanField("envoyée par e-mail", default=False)

    class Meta:
        db_table = "notification"
        verbose_name = "notification"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "read_at"], name="idx_notification_user_read")]

    def __str__(self):
        return self.title


class ActivityLog(models.Model):
    """Journal des activités de la plateforme (sert aussi de journal d'audit)."""

    class Kind(models.TextChoices):
        COURSE_PUBLISHED = "course_published", _("Cours publié")
        COURSE_DRAFT = "course_draft", _("Cours en brouillon")
        COURSE_ARCHIVED = "course_archived", _("Cours archivé")
        COURSE_DELETED = "course_deleted", _("Cours supprimé")
        IMPORT = "import", _("Import Excel")
        NEW_LEARNER = "new_learner", _("Nouvel apprenant")
        USER_UPDATED = "user_updated", _("Compte modifié")
        USER_INVITED = "user_invited", _("Invitation envoyée")
        QUIZ_UPDATED = "quiz_updated", _("Quiz modifié")
        CATALOG_UPDATED = "catalog_updated", _("Catalogue modifié")
        CERTIFICATION = "certification", _("Certification délivrée")
        LOGIN_ADMIN = "login_admin", _("Connexion administrateur")

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="activities", verbose_name="auteur"
    )
    kind = models.CharField("type", max_length=30, choices=Kind.choices)
    label = models.CharField("objet", max_length=255)
    detail = models.CharField("détail", max_length=255, blank=True)
    created_at = models.DateTimeField("date", auto_now_add=True)

    class Meta:
        db_table = "activity_log"
        verbose_name = "activité"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_kind_display()} : {self.label}"
