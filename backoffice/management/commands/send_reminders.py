"""Rappels de révision espacés : python manage.py send_reminders (à planifier une fois par jour)."""
from django.core.management.base import BaseCommand

from learning import services


class Command(BaseCommand):
    help = "Envoie les rappels de révision arrivés à échéance (cloche + e-mail selon les préférences)."

    def handle(self, *args, **options):
        sent = services.send_due_reminders()
        self.stdout.write(self.style.SUCCESS(f"{sent} rappel(s) envoyé(s)."))
