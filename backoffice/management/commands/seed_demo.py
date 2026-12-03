"""Remplit la base avec des contenus d'exemple alignés sur la maquette v2 : python manage.py seed_demo"""
import io
import json
import os
from datetime import datetime, timedelta
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfgen import canvas

from accounts.models import User
from activity.models import ActivityLog, Notification
from assistant.models import Conversation, Message
from assistant.services import index_course
from backoffice import demo_data as demo
from catalog.models import Branch, Course, Domain, Subject
from learning import services
from learning.models import (AttemptAnswer, Certification, Choice, CourseReading, CourseReview, Progress, Question,
                             QuestionImport, Quiz, QuizAttempt)

INK, TEAL, GREY = HexColor("#153D3A"), HexColor("#087F72"), HexColor("#5D726D")


def make_pdf(title, subtitle, pages):
    """PDF d'exemple : une page par notion [(titre, [paragraphes])]."""
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setTitle(title)
    width, height = A4
    body = ParagraphStyle("body", fontName="Helvetica", fontSize=12, leading=18, textColor=INK)
    total = len(pages)
    for number, (heading, paragraphs) in enumerate(pages, start=1):
        pdf.setFillColor(TEAL)
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(60, height - 60, f"{subtitle.upper()}")
        pdf.setFillColor(INK)
        pdf.setFont("Times-Bold", 22)
        pdf.drawString(60, height - 92, title if number == 1 else title[:60])
        pdf.setFont("Helvetica-Bold", 15)
        pdf.setFillColor(TEAL)
        pdf.drawString(60, height - 130, heading)
        y = height - 160
        for text in paragraphs:
            para = Paragraph(text, body)
            _w, h = para.wrap(width - 120, y)
            para.drawOn(pdf, 60, y - h)
            y -= h + 12
        pdf.setFont("Helvetica-Oblique", 9)
        pdf.setFillColor(GREY)
        pdf.drawString(60, 40, f"Savoir+ · contenu d’exemple fictif · page {number}/{total}")
        pdf.showPage()
    pdf.save()
    return buffer.getvalue()


def generic_pages(title, description, questions):
    pages = [("Introduction", [description, "Ce cours présente les notions essentielles, illustrées d’exemples, puis propose des exercices."])]
    for level in questions.values():
        for statement, choices, right, explanation in level:
            pages.append((statement[:70], [f"Réponse : {choices[right]}.", explanation]))
            if len(pages) >= 4:
                return pages
    while len(pages) < 3:
        pages.append(("Exemples commentés", ["Reprenez les notions du cours sur un exemple concret, puis vérifiez vos acquis avec le quiz."]))
    return pages


class Command(BaseCommand):
    help = "Crée des comptes, un catalogue, des cours (PDF générés), des quiz et une activité d'exemple."

    def add_arguments(self, parser):
        parser.add_argument("--password", default=os.environ.get("DEMO_PASSWORD", "Savoir2026!"),
                            help="Mot de passe des comptes de démonstration.")

    @transaction.atomic
    def handle(self, *args, **options):
        password = options["password"]
        now = timezone.now()
        people = {}
        for key, email, first, last, role, level, field, days in [
            ("mehdi", "mehdi.kaci@exemple.fr", "Mehdi", "Kaci", User.Role.ADMIN, "", "", 90),
            ("sophie", "s.roux@exemple.fr", "Sophie", "Roux", User.Role.ADMIN, "", "", 85),
            ("amina", "amina.benali@exemple.fr", "Amina", "Benali", User.Role.LEARNER, "Master 1", "Data", 89),
            ("brice", "brice.mballa@exemple.fr", "Brice", "Mballa", User.Role.LEARNER, "Licence 3", "Informatique", 1),
            ("nadine", "nadine.t@exemple.fr", "Nadine", "Tchoumi", User.Role.LEARNER, "Licence 2", "Gestion", 30),
            ("paul", "p.ndzana@exemple.fr", "Paul", "Ndzana", User.Role.LEARNER, "", "", 120),
        ]:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"first_name": first, "last_name": last, "role": role, "study_level": level,
                          "field_of_study": field, "terms_accepted_at": now - timedelta(days=days)},
            )
            if created:
                user.set_password(password)
                user.save()
                User.objects.filter(pk=user.pk).update(created_at=now - timedelta(days=days))
            people[key] = user
        paul = people["paul"]
        if paul.is_active:
            paul.is_active = False
            paul.deactivated_at = timezone.make_aware(datetime(now.year, 10, 12, 10, 0))
            paul.save(update_fields=["is_active", "deactivated_at"])
        User.objects.filter(pk=people["amina"].pk).update(last_login=now - timedelta(hours=1))
        User.objects.filter(pk=people["brice"].pk).update(last_login=now - timedelta(days=1))
        User.objects.filter(pk=people["nadine"].pk).update(last_login=now - timedelta(days=1))
        User.objects.filter(pk=people["sophie"].pk).update(last_login=now - timedelta(days=2))

        # --- Catalogue ---
        images = Path(settings.BASE_DIR) / "static" / "img"
        covers = {"Python": "cover-python.jpg", "Bases de données et SQL": "cover-sql.jpg"}
        courses = {}
        new_courses = []
        for branch_name, domain_name, domain_desc, subjects in demo.CATALOG:
            branch, _c = Branch.objects.get_or_create(name=branch_name)
            domain, _c = Domain.objects.get_or_create(
                branch=branch, name=domain_name,
                defaults={"description": domain_desc, "certification_threshold": settings.DEFAULT_CERTIFICATION_THRESHOLD},
            )
            for subject_name, subject_desc, course_list in subjects:
                subject, _c = Subject.objects.get_or_create(domain=domain, name=subject_name, defaults={"description": subject_desc})
                if subject_name in covers and not subject.image and (images / covers[subject_name]).exists():
                    with open(images / covers[subject_name], "rb") as handle:
                        subject.image.save(covers[subject_name], File(handle), save=True)
                for title, desc, status, published, author in course_list:
                    course = Course.objects.filter(subject=subject, title=title).first()
                    if course is None:
                        course = Course(subject=subject, title=title, description=desc, status=status, created_by=people[author])
                        if status == "published":
                            course.published_at = timezone.make_aware(datetime.fromisoformat(published + "T09:00:00"))
                        pages = demo.PAGES.get(title) or generic_pages(title, desc, demo.QUESTIONS.get(title, {}))
                        course.course_pdf.save("cours.pdf", ContentFile(make_pdf(title, f"{subject_name} · {domain_name}", pages)), save=False)
                        summary = [(f"Résumé – {title}", [desc] + [f"• {heading}" for heading, _p in pages])]
                        course.summary_pdf.save("resume.pdf", ContentFile(make_pdf(title, f"Résumé · {subject_name}", summary)), save=False)
                        course.save()
                        new_courses.append(course)
                    courses[title] = course
        for course in new_courses:
            index_course(course)
        Course.objects.filter(title="Programmation orientée objet").update(status=Course.Status.DRAFT)

        # --- Quiz ---
        quizzes = {}
        for title, levels in demo.QUESTIONS.items():
            for difficulty, items in levels.items():
                quiz, created = Quiz.objects.get_or_create(
                    course=courses[title], difficulty=difficulty,
                    defaults={"title": f"{title} – {Quiz.Difficulty(difficulty).label}", "status": Quiz.Status.PUBLISHED},
                )
                quizzes[(title, difficulty)] = quiz
                if created:
                    for statement, choices, right, explanation in items:
                        question = Question.objects.create(quiz=quiz, statement=statement, explanation=explanation, points=1)
                        Choice.objects.bulk_create(
                            [Choice(question=question, label=label, is_correct=(i == right)) for i, label in enumerate(choices)]
                        )
        Quiz.objects.filter(course__title="Programmation orientée objet").update(status=Quiz.Status.DRAFT)
        Quiz.objects.filter(course__title="Variables, types et opérateurs", difficulty="hard").update(time_limit=10, shuffle=True)

        # --- Activité simulée ---
        if not QuizAttempt.objects.filter(user=people["amina"]).exists():
            for who, title, difficulty, n_correct, n_blank, days in demo.ACTIVITY:
                self._simulate(people[who], quizzes[(title, difficulty)], n_correct, n_blank, now - timedelta(days=days, hours=2))
            for who in ("amina", "brice", "nadine", "paul"):
                for course in Course.objects.filter(quizzes__attempts__user=people[who]).select_related("subject__domain").distinct():
                    services.update_progress(people[who], course)
                    services.evaluate_certification(people[who], course.subject.domain)
            Progress.objects.filter(user=people["amina"]).update(next_review_at=now + timedelta(days=1))
            cert = Certification.objects.filter(user=people["amina"], domain__name="Données").first()
            if cert:
                cert.certificate_code = f"SP-DON-{now.year}-0417"
                cert.issued_at = now - timedelta(days=14)
                cert.save(update_fields=["certificate_code", "issued_at"])
            # Pages lues
            for who, title, share, days in demo.READINGS:
                course = courses[title]
                count = course.page_count or 4
                seen = list(range(1, max(1, round(count * share)) + 1))
                reading = services.record_reading(people[who], course, seen, last_page=seen[-1], page_count=count)
                CourseReading.objects.filter(pk=reading.pk).update(updated_at=now - timedelta(days=days))
            self._demo_extras(people, courses, now)

        self.stdout.write(self.style.SUCCESS("Données de démonstration prêtes."))
        self.stdout.write(f"  Administrateur : mehdi.kaci@exemple.fr / {password}")
        self.stdout.write(f"  Administrateur : s.roux@exemple.fr / {password}")
        self.stdout.write(f"  Apprenante     : amina.benali@exemple.fr / {password}")
        self.stdout.write(f"  Apprenants     : brice.mballa@exemple.fr, nadine.t@exemple.fr / {password}")
        self.stdout.write("  Pensez à changer ces mots de passe (ou à supprimer ces comptes) avant toute mise en production.")

    def _simulate(self, user, quiz, n_correct, n_blank, when):
        attempt = QuizAttempt.objects.create(user=user, quiz=quiz, started_at=when)
        questions = list(quiz.questions.prefetch_related("choices"))
        for i, question in enumerate(questions):
            right = next(c for c in question.choices.all() if c.is_correct)
            wrong = next(c for c in question.choices.all() if not c.is_correct)
            if i < n_correct:
                choice = right
            elif i >= len(questions) - n_blank:
                continue  # laissée sans réponse
            else:
                choice = wrong
            AttemptAnswer.objects.create(attempt=attempt, question=question, choice=choice)
        score = sum(q.points for i, q in enumerate(questions) if i < n_correct)
        QuizAttempt.objects.filter(pk=attempt.pk).update(submitted_at=when + timedelta(minutes=7), score=score)
        for question in questions[len(questions) - n_blank:] if n_blank else []:
            AttemptAnswer.objects.get_or_create(attempt=attempt, question=question, defaults={"choice": None})

    def _demo_extras(self, people, courses, now):
        amina, mehdi, sophie = people["amina"], people["mehdi"], people["sophie"]
        # Journal d'activités
        for kind, label, detail, actor, delta in [
            (ActivityLog.Kind.COURSE_DRAFT, "Normalisation", "M. Kaci", mehdi, timedelta(days=3)),
            (ActivityLog.Kind.NEW_LEARNER, "Brice Mballa", "brice.mballa@exemple.fr", people["brice"], timedelta(days=1, hours=2)),
            (ActivityLog.Kind.IMPORT, "banque_structures_moyen.xlsx", "45 lignes importées", mehdi, timedelta(days=1)),
            (ActivityLog.Kind.COURSE_PUBLISHED, "Jointures", "S. Roux", sophie, timedelta(hours=2)),
        ]:
            log = ActivityLog.objects.create(kind=kind, label=label, detail=detail, actor=actor)
            ActivityLog.objects.filter(pk=log.pk).update(created_at=now - delta)
        # Historique d'imports (avec rapport des lignes rejetées)
        imp = QuestionImport.objects.create(
            course=courses["Structures de contrôle"], imported_by=mehdi, file_name="banque_structures_moyen.xlsx",
            rows_imported=45, rows_rejected=3, difficulty="medium",
            report=json.dumps([[12, "Aucune bonne réponse indiquée."], [27, "Moins de deux choix proposés."], [41, "Énoncé vide."]], ensure_ascii=False),
        )
        QuestionImport.objects.filter(pk=imp.pk).update(imported_at=now - timedelta(days=1))
        # Conversations simulées avec l'assistant
        convs = [
            ("Les variables Python", "Variables, types et opérateurs", timedelta(hours=1), "Explique-moi les variables, s’il te plaît.",
             "**Une variable, c’est une information à laquelle on donne un nom.**\n\nElle conserve une valeur pour la réutiliser dans votre programme. "
             "Imaginez une boîte étiquetée « age » qui contient le nombre 20 [1].\n\n```\nage = 20\nprenom = \"Nadine\"\nprint(prenom, age)\n```\n\n"
             "#### À retenir\nLe nom est à gauche du signe =. La valeur peut changer au fil du programme [1].", 1),
            ("Boucles for et while", "Structures de contrôle", timedelta(days=1), "Quelle différence entre for et while ?",
             "`for` parcourt une séquence connue à l’avance, par exemple `for i in range(3)` [1]. "
             "`while` répète tant qu’une condition reste vraie [2].", 2),
            ("Erreur quiz : type(\"12\")", "Variables, types et opérateurs", timedelta(days=14), "Pourquoi type(\"12\") renvoie str ?",
             "Les guillemets créent toujours une **chaîne de caractères**, même si son contenu ressemble à un nombre [1]. "
             "Pour obtenir un entier, convertissez : `int(\"12\")`.", 2),
            ("Révision : jointures SQL", "Jointures", timedelta(days=16), "Rappelle-moi la différence entre INNER et LEFT JOIN.",
             "- **INNER JOIN** ne garde que les lignes qui ont une correspondance dans les deux tables [1].\n"
             "- **LEFT JOIN** conserve toutes les lignes de la table de gauche [2].", 2),
        ]
        for title, course_title, delta, question, answer, page in convs:
            course = courses[course_title]
            conv = Conversation.objects.create(user=amina, course=course, title=title)
            Message.objects.create(conversation=conv, role=Message.Role.USER, content=question)
            sources = [{"n": 1, "course": course.pk, "title": course.title, "page": page, "source": "cours", "label": f"p. {page}"},
                       {"n": 2, "course": course.pk, "title": course.title, "page": page + 1, "source": "cours", "label": f"p. {page + 1}"}]
            Message.objects.create(conversation=conv, role=Message.Role.ASSISTANT, content=answer, provider="démo",
                                   sources=json.dumps(sources, ensure_ascii=False))
            Conversation.objects.filter(pk=conv.pk).update(updated_at=now - delta)
            Message.objects.filter(conversation=conv).update(created_at=now - delta)
        # Notifications
        for kind, title, body, url, delta, read in [
            (Notification.Kind.NEW_COURSE, "Nouveau cours : Jointures", "Un nouveau cours est disponible en Bases de données et SQL.",
             f"/cours/{courses['Jointures'].pk}/", timedelta(hours=2), False),
            (Notification.Kind.REMINDER, "Petit rappel : Structures de contrôle", "Une révision rapide ancre vos acquis.",
             f"/cours/{courses['Structures de contrôle'].pk}/", timedelta(days=1), False),
            (Notification.Kind.CERTIFICATION, "Certification obtenue : Données", "Félicitations ! Votre certificat est disponible.",
             "/certifications/", timedelta(days=14), True),
        ]:
            n = Notification.objects.create(user=amina, kind=kind, title=title, body=body, url=url, read_at=(now if read else None))
            Notification.objects.filter(pk=n.pk).update(created_at=now - delta)
        # Avis
        for who, title, rating, comment in [
            ("amina", "Variables, types et opérateurs", 5, "Très clair, les exemples aident vraiment."),
            ("brice", "Variables, types et opérateurs", 4, "Bonne introduction, j’aurais aimé plus d’exercices."),
            ("amina", "Jointures", 4, ""),
            ("nadine", "Requêtes SELECT", 5, "Le résumé PDF est parfait pour réviser."),
        ]:
            CourseReview.objects.get_or_create(user=people[who], course=courses[title], defaults={"rating": rating, "comment": comment})
