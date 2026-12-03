from django.conf import settings
from django.db import models

from catalog.models import Course


class Conversation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversations", verbose_name="apprenant")
    course = models.ForeignKey(
        Course, on_delete=models.SET_NULL, null=True, blank=True, related_name="conversations", verbose_name="cours de contexte"
    )
    title = models.CharField("titre", max_length=200)
    created_at = models.DateTimeField("créée le", auto_now_add=True)
    updated_at = models.DateTimeField("mise à jour le", auto_now=True)

    class Meta:
        db_table = "conversation"
        verbose_name = "conversation"
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title


class Message(models.Model):
    class Role(models.TextChoices):
        USER = "user", "Apprenant"
        ASSISTANT = "assistant", "Assistant"

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages", verbose_name="conversation")
    role = models.CharField("rôle", max_length=10, choices=Role.choices)
    content = models.TextField("contenu")
    # Sources citées (JSON : [{"course": id, "title": "...", "page": n}]).
    sources = models.TextField("sources", blank=True)
    provider = models.CharField("moteur", max_length=30, blank=True)
    tokens_in = models.PositiveIntegerField("jetons envoyés", default=0)
    tokens_out = models.PositiveIntegerField("jetons reçus", default=0)
    flagged = models.BooleanField("bloqué par les filtres", default=False)
    created_at = models.DateTimeField("date", auto_now_add=True)

    class Meta:
        db_table = "message"
        verbose_name = "message"
        ordering = ["created_at", "id"]


class CourseChunk(models.Model):
    """Extrait de texte d'un PDF de cours (index de recherche de l'assistant)."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="chunks", verbose_name="cours")
    source = models.CharField("document", max_length=10, default="cours")  # cours | resume
    page = models.PositiveIntegerField("page")
    text = models.TextField("texte")

    class Meta:
        db_table = "course_chunk"
        verbose_name = "extrait de cours"
        ordering = ["course", "source", "page", "id"]
