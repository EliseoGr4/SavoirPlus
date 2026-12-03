"""Recalcule la progression et les certifications : python manage.py recompute_progress"""
from django.core.management.base import BaseCommand

from accounts.models import User
from learning import services
from learning.models import QuizAttempt


class Command(BaseCommand):
    help = "Recalcule la table progress à partir des tentatives et délivre les certifications manquantes."

    def handle(self, *args, **options):
        pairs = set(
            QuizAttempt.objects.filter(submitted_at__isnull=False).values_list("user_id", "quiz__course_id")
        )
        from catalog.models import Course

        users = {u.id: u for u in User.objects.all()}
        courses = {c.id: c for c in Course.objects.select_related("subject__domain")}
        for user_id, course_id in pairs:
            services.update_progress(users[user_id], courses[course_id])
        issued = 0
        for user_id, course_id in pairs:
            if services.evaluate_certification(users[user_id], courses[course_id].subject.domain) is not None:
                issued += 0  # (comptage non nécessaire : la délivrance est idempotente)
        self.stdout.write(self.style.SUCCESS(f"{len(pairs)} progression(s) recalculée(s)."))
