"""Indexation automatique des PDF d'un cours pour l'assistant (et calcul du nombre de pages)."""
import logging

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from catalog.models import Course

logger = logging.getLogger("savoirplus.assistant")


@receiver(post_save, sender=Course)
def index_course_pdf(sender, instance, created, update_fields=None, **kwargs):
    if update_fields and not {"course_pdf", "summary_pdf"} & set(update_fields):
        return
    if kwargs.get("raw"):
        return
    files = (instance.course_pdf.name, instance.summary_pdf.name)
    if getattr(instance, "_indexed_files", None) == files:
        return  # fichiers inchangés depuis la dernière indexation

    def run():
        from .services import index_course

        try:
            index_course(instance)
            instance._indexed_files = files
        except Exception:  # l'indexation ne doit jamais empêcher l'enregistrement d'un cours
            logger.exception("Indexation impossible pour le cours %s", instance.pk)

    transaction.on_commit(run)
