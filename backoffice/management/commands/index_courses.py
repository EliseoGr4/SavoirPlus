"""(Ré)indexe le texte des PDF pour l'assistant et calcule le nombre de pages : python manage.py index_courses"""
from django.core.management.base import BaseCommand

from assistant.services import index_course
from catalog.models import Course


class Command(BaseCommand):
    help = "Extrait le texte des PDF de cours (assistant pédagogique) et met à jour leur nombre de pages."

    def add_arguments(self, parser):
        parser.add_argument("--cours", type=int, help="Identifiant d'un seul cours.")

    def handle(self, *args, **options):
        qs = Course.objects.all()
        if options.get("cours"):
            qs = qs.filter(pk=options["cours"])
        total = 0
        for course in qs:
            n = index_course(course)
            total += n
            self.stdout.write(f"  {course.title} : {course.page_count} page(s), {n} extrait(s)")
        self.stdout.write(self.style.SUCCESS(f"{qs.count()} cours indexé(s), {total} extrait(s)."))
