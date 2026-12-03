from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import Course


@receiver(post_delete, sender=Course)
def delete_course_files(sender, instance, **kwargs):
    """Supprime les PDF du disque quand un cours est supprimé."""
    for field in (instance.course_pdf, instance.summary_pdf):
        if field and field.name:
            field.storage.delete(field.name)
