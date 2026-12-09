"""Jeu de données réaliste : 4 branches, 20 cours (PDF + résumés), 700 questions (5 facile / 10 moyen / 20 difficile), 2 administrateurs, 20 apprenants.

    python manage.py seed_realistic                      # base vide (sinon, ajouter --reset)
    python manage.py seed_realistic --reset              # efface le contenu pédagogique et les comptes du jeu, puis recrée
    python manage.py seed_realistic --export donnees     # exporte aussi les fichiers (PDF, Excel, CSV, certificats)

Les quiz sont créés en passant par le véritable importeur Excel (mêmes règles que l'écran « Imports Excel »),
et les certifications sont délivrées par les règles de la plateforme (learning/services.py).
"""
import csv
import io
import json
import random
import shutil
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from accounts.models import User
from activity.models import ActivityLog, Notification
from assistant.models import Conversation, CourseChunk
from assistant.services import index_course
from backoffice import importer
from backoffice.realistic import people
from backoffice.realistic.content_gestion_langues import COURSES as COURSES_B
from backoffice.realistic.content_info_sciences import COURSES as COURSES_A
from backoffice.realistic.extra_questions_a import EXTRA as EXTRA_A
from backoffice.realistic.extra_questions_b import EXTRA as EXTRA_B
from backoffice.realistic.pdf import course_pdf, summary_pdf
from catalog.models import Branch, Course, Domain, Subject
from learning import services
from learning.certificate import build_certificate_pdf
from learning.models import (AttemptAnswer, Certification, CourseReading, CourseReview, Progress, QuestionImport, Quiz,
                             QuizAttempt)

_EXTRA = {**EXTRA_A, **EXTRA_B}
COURSES = [
    {**c, **{lvl: list(c[lvl]) + list(_EXTRA.get(c["title"], {}).get(lvl, [])) for lvl in ("easy", "medium", "hard")}}
    for c in (COURSES_A + COURSES_B)
]
LEVELS = [("easy", "facile"), ("medium", "moyen"), ("hard", "difficile")]
PENALTY = {"easy": 0.0, "medium": 0.12, "hard": 0.24}

BRANCH_DESCRIPTIONS = {
    "Informatique": "Programmation, développement web et données.",
    "Sciences": "Mathématiques et physique fondamentales.",
    "Gestion": "Comptabilité, marketing et gestion de projet.",
    "Langues et communication": "Anglais professionnel et compétences de communication.",
}
DOMAIN_DESCRIPTIONS = {
    "Développement web": "Créer des applications pour le web.",
    "Données": "Stocker, interroger et analyser des données.",
    "Mathématiques": "Algèbre et probabilités.",
    "Physique": "Mécanique et électricité.",
    "Comptabilité": "Comprendre et produire les documents comptables.",
    "Management": "Marketing et conduite de projets.",
    "Anglais": "Communiquer en anglais dans un contexte professionnel.",
    "Communication": "Écrire et parler efficacement.",
}
# Cours en brouillon (en cours de rédaction côté administration, sans quiz)
DRAFTS = [
    dict(branch="Informatique", domain="Développement web", subject="Python", title="Programmation orientée objet",
         author="sophie", published=None, description="Classes, objets, héritage et encapsulation.",
         sections=[("Classes et objets", "Une classe décrit un modèle ; un objet en est une instance.\n\nCe cours est en cours de rédaction.", "class Etudiant:\n    def __init__(self, nom):\n        self.nom = nom")],
         summary=["Brouillon : contenu à compléter."], easy=[], medium=[], hard=[]),
    dict(branch="Informatique", domain="Données", subject="Bases de données et SQL", title="Normalisation",
         author="mehdi", published=None, description="Les formes normales pour éviter les redondances.",
         sections=[("Pourquoi normaliser ?", "Une base mal conçue duplique les informations et crée des incohérences.\n\nCe cours est en cours de rédaction.", None)],
         summary=["Brouillon : contenu à compléter."], easy=[], medium=[], hard=[]),
]


def bank_xlsx(questions):
    """Banque de questions au format d'import (feuille « questions »)."""
    wb = Workbook()
    ws = wb.active
    ws.title = "questions"
    ws.append(importer.ALL_COLUMNS)
    for statement, choices, right, explanation in questions:
        padded = (list(choices) + [None] * 4)[:4]
        ws.append([statement, *padded, right + 1, explanation, 1])
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            if isinstance(cell.value, str) and cell.value.startswith("="):
                cell.data_type = "s"  # sinon Excel lirait une formule
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="153D3A")
    for col, width in zip("ABCDEFGH", [52, 22, 22, 22, 22, 14, 52, 8]):
        ws.column_dimensions[col].width = width
    ws.freeze_panes = "A2"
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


class NamedBytes(io.BytesIO):
    def __init__(self, data, name):
        super().__init__(data)
        self.name = name


class Command(BaseCommand):
    help = "Crée un jeu de données réaliste (4 branches, 20 cours, 700 questions, 22 comptes, activité et certifications)."

    def add_arguments(self, parser):
        parser.add_argument("--password", default="Savoir2026!", help="Mot de passe de tous les comptes créés.")
        parser.add_argument("--reset", action="store_true", help="Efface d'abord tout le contenu pédagogique et les comptes du jeu.")
        parser.add_argument("--yes", action="store_true", help="Ne pas demander de confirmation avec --reset.")
        parser.add_argument("--export", metavar="DOSSIER", help="Exporte les fichiers (PDF, Excel, CSV, certificats) dans ce dossier.")
        parser.add_argument("--seed", type=int, default=2026, help="Graine du hasard (même graine = mêmes données).")

    def handle(self, *args, **opts):
        if Course.objects.exists() or Branch.objects.exists():
            if not opts["reset"]:
                raise CommandError("La base contient déjà un catalogue. Relancez avec --reset pour le remplacer (action irréversible).")
            if not opts["yes"]:
                answer = input("Effacer tout le catalogue, les quiz, les résultats et les comptes du jeu ? Tapez « oui » : ")
                if answer.strip().lower() != "oui":
                    raise CommandError("Annulé.")
        self.rng = random.Random(opts["seed"])
        self.now = timezone.now()
        with transaction.atomic():  # tout ou rien : en cas d'erreur, la base reste inchangée
            if opts["reset"]:
                self.reset()
            self.create_people(opts["password"])
            self.create_catalog()
            self.simulate()
            self.extras()
        self.report(opts["password"])
        if opts.get("export"):
            self.export(Path(opts["export"]), opts["password"])

    # ------------------------------------------------------------------ remise à zéro
    def reset(self):
        old_files = [(f.storage, f.name) for c in Course.objects.all() for f in (c.course_pdf, c.summary_pdf) if f.name]
        old_files += [(s.image.storage, s.image.name) for s in Subject.objects.exclude(image="")]
        transaction.on_commit(lambda: [storage.delete(name) for storage, name in old_files])
        for model in (CourseChunk, Conversation, Notification, ActivityLog, Certification, Progress, QuizAttempt,
                      CourseReview, CourseReading, QuestionImport, Quiz, Course, Subject, Domain, Branch):
            model.objects.all().delete()
        emails = [a[3] for a in people.ADMINS] + [l[2] for l in people.LEARNERS] + [
            "sarah.roux@exemple.fr", "nadine.tchoumi@exemple.fr"]
        User.objects.filter(email__in=emails).delete()  # seuls les comptes du jeu sont supprimés
        self.stdout.write("Contenu précédent effacé.")

    # ------------------------------------------------------------------ comptes
    def create_people(self, password):
        self.admins, self.learners = {}, []
        for key, first, last, email, days in people.ADMINS:
            user, created = User.objects.get_or_create(email=email, defaults={"first_name": first, "last_name": last})
            user.first_name, user.last_name, user.role, user.is_active = first, last, User.Role.ADMIN, True
            user.terms_accepted_at = self.now - timedelta(days=days)
            user.set_password(password)
            user.save()
            User.objects.filter(pk=user.pk).update(created_at=self.now - timedelta(days=days), last_login=self.now - timedelta(hours=self.rng.randint(1, 30)))
            self.admins[key] = user
        for (first, last, email, level, field, domains, skill, diligence, joined, last_login, status) in people.LEARNERS:
            user, _created = User.objects.get_or_create(email=email, defaults={"first_name": first, "last_name": last})
            user.first_name, user.last_name, user.role = first, last, User.Role.LEARNER
            user.study_level, user.field_of_study = level, field
            if status == "invited":
                user.set_unusable_password()
                user.is_active, user.invited_at, user.terms_accepted_at = False, self.now - timedelta(days=joined), None
            else:
                user.set_password(password)
                user.terms_accepted_at = self.now - timedelta(days=joined)
                user.set_active(status == "active")
                if status == "inactive":
                    user.deactivated_at = self.now - timedelta(days=last_login - 5)
            user.save()
            updates = {"created_at": self.now - timedelta(days=joined)}
            if last_login is not None:
                updates["last_login"] = self.now - timedelta(days=last_login, hours=self.rng.randint(1, 9))
            User.objects.filter(pk=user.pk).update(**updates)
            user.created_at = updates["created_at"]
            if status != "invited":
                self.learners.append(dict(user=user, domains=domains, skill=skill, diligence=diligence, joined=joined,
                                          last_login=last_login))

    # ------------------------------------------------------------------ catalogue, PDF, quiz
    def create_catalog(self):
        self.courses = []  # (données, objet Course)
        images = Path(settings.BASE_DIR) / "static" / "img"
        covers = {"Python": "cover-python.jpg", "Bases de données et SQL": "cover-sql.jpg", "Analyse de données": "cover-sql.jpg"}
        for data in COURSES + DRAFTS:
            branch, _c = Branch.objects.get_or_create(name=data["branch"], defaults={"description": BRANCH_DESCRIPTIONS[data["branch"]]})
            domain, _c = Domain.objects.get_or_create(
                branch=branch, name=data["domain"],
                defaults={"description": DOMAIN_DESCRIPTIONS[data["domain"]], "certification_threshold": settings.DEFAULT_CERTIFICATION_THRESHOLD},
            )
            subject, created = Subject.objects.get_or_create(domain=domain, name=data["subject"])
            if created and data["subject"] in covers and (images / covers[data["subject"]]).exists():
                subject.image.save(covers[data["subject"]], ContentFile((images / covers[data["subject"]]).read_bytes()), save=True)
            author = self.admins[data["author"]]
            is_draft = data["published"] is None
            course = Course(subject=subject, title=data["title"], description=data["description"], created_by=author,
                            status=Course.Status.DRAFT if is_draft else Course.Status.PUBLISHED)
            if not is_draft:
                course.published_at = self.now - timedelta(days=data["published"], hours=self.rng.randint(1, 8))
            course.course_pdf.save("cours.pdf", ContentFile(course_pdf(data, author.full_name)), save=False)
            if not is_draft:
                course.summary_pdf.save("resume.pdf", ContentFile(summary_pdf(data, author.full_name)), save=False)
            course._indexed_files = (course.course_pdf.name, course.summary_pdf.name)  # indexé juste après
            course.save()
            index_course(course)
            stamp = course.published_at or (self.now - timedelta(days=self.rng.randint(2, 6)))
            Course.objects.filter(pk=course.pk).update(created_at=stamp - timedelta(days=4), updated_at=stamp)
            # Quiz : import des banques Excel par le véritable importeur, puis publication.
            for level, label in LEVELS:
                if not data[level]:
                    continue
                name = f"banque_{slugify(data['title'])[:40]}_{label}.xlsx"
                report = importer.run_import(NamedBytes(bank_xlsx(data[level]), name), course, level, author)
                if report.rejected:
                    raise CommandError(f"{name} : lignes rejetées {report.rejected}")
                Quiz.objects.filter(course=course, difficulty=level).update(status=Quiz.Status.PUBLISHED)
                QuestionImport.objects.filter(pk=report.record.pk).update(imported_at=stamp - timedelta(days=1, hours=level != "easy"))
            log = ActivityLog.objects.create(
                actor=author, kind=ActivityLog.Kind.COURSE_DRAFT if is_draft else ActivityLog.Kind.COURSE_PUBLISHED,
                label=course.title, detail=f"{author.first_name[0]}. {author.last_name}")
            ActivityLog.objects.filter(pk=log.pk).update(created_at=stamp)
            self.courses.append((data, course))
        Quiz.objects.filter(course__title="Variables, types et opérateurs", difficulty="hard").update(time_limit=10, shuffle=True)
        Quiz.objects.filter(course__title="Introduction aux probabilités", difficulty="hard").update(shuffle=True)

    # ------------------------------------------------------------------ activité simulée
    def simulate(self):
        rng = self.rng
        published = [(d, c) for d, c in self.courses if d["published"] is not None]
        for profile in self.learners:
            user = profile["user"]
            start = max(profile["joined"] - 1, 1)
            end = profile["last_login"] if profile["last_login"] is not None else 0
            plan = []
            for i, domain in enumerate(profile["domains"]):
                courses = [(d, c) for d, c in published if d["domain"] == domain]
                courses.sort(key=lambda dc: -dc[0]["published"])
                share = profile["diligence"] if i == 0 else profile["diligence"] * 0.6
                keep = max(1, round(len(courses) * min(1.0, share + 0.05)))
                plan += courses[:keep]
            plan = [(d, c) for d, c in plan if d["published"] > end + 1]  # cours en ligne pendant sa période d'activité
            if not plan:
                continue
            # dates : réparties entre l'inscription et la dernière connexion, après la publication du cours
            slots = sorted(rng.uniform(end + 0.2, start) for _ in plan)[::-1]
            for (data, course), days_ago in zip(plan, slots):
                days_ago = min(days_ago, data["published"] - 0.5)
                when = max(self.now - timedelta(days=max(days_ago, end + 0.1)), course.published_at + timedelta(hours=1))
                self.read(user, course, profile, when)
                skill = profile["skill"]
                for level, _label in LEVELS:
                    if level != "easy" and rng.random() > profile["diligence"] * (0.95 if level == "medium" else 0.75):
                        break
                    quiz = Quiz.objects.get(course=course, difficulty=level)
                    when += timedelta(hours=rng.uniform(0.3, 30))
                    when = max(min(when, self.now - timedelta(days=end, minutes=30)), course.published_at + timedelta(hours=2))
                    pct = self.attempt(user, quiz, skill - PENALTY[level] - 0.08, when)
                    tries = 1
                    while pct < 0.6 and tries < 3 and rng.random() < profile["diligence"]:
                        when += timedelta(hours=rng.uniform(4, 60))
                        when = max(min(when, self.now - timedelta(days=end, minutes=10)), course.published_at + timedelta(hours=3))
                        pct = self.attempt(user, quiz, skill - PENALTY[level] + 0.06 * tries, when)
                        tries += 1
                    if pct < 0.5:
                        break
                if rng.random() < 0.35 and profile["diligence"] > 0.5:
                    self.review(user, course, profile, when)
            # progression, rappels et certifications calculés par les règles de la plateforme
            touched = Course.objects.filter(quizzes__attempts__user=user).select_related("subject__domain").distinct()
            for course in touched:
                progress = services.update_progress(user, course)
                if progress and progress.best_score < 100 and rng.random() < 0.5:
                    Progress.objects.filter(pk=progress.pk).update(review_step=rng.randint(0, 2),
                                                                   next_review_at=self.now + timedelta(days=rng.randint(1, 6)))
            for domain in Domain.objects.filter(subjects__courses__in=touched).distinct():
                cert = services.evaluate_certification(user, domain)
                if cert and cert.issued_at > self.now - timedelta(minutes=5):
                    last = QuizAttempt.objects.filter(user=user, quiz__course__subject__domain=domain).order_by("-submitted_at").first()
                    Certification.objects.filter(pk=cert.pk).update(issued_at=last.submitted_at + timedelta(minutes=1))
                    n = Notification.objects.create(user=user, kind=Notification.Kind.CERTIFICATION,
                                                    title=f"Certification obtenue : {domain.name}",
                                                    body="Félicitations ! Votre certificat est disponible.", url="/certifications/",
                                                    read_at=self.now)
                    Notification.objects.filter(pk=n.pk).update(created_at=last.submitted_at)
                    log = ActivityLog.objects.create(actor=user, kind=ActivityLog.Kind.CERTIFICATION, label=domain.name, detail=user.full_name)
                    ActivityLog.objects.filter(pk=log.pk).update(created_at=last.submitted_at)
        amina = Certification.objects.filter(user__email="amina.benali@exemple.fr", domain__name="Données").first()
        if amina:
            Certification.objects.filter(pk=amina.pk).update(certificate_code=f"SP-DON-{self.now.year}-0417")

    def attempt(self, user, quiz, p, when):
        """Tentative simulée : chaque question est juste avec la probabilité p (quelques réponses laissées vides)."""
        rng = self.rng
        p = max(0.08, min(0.97, p))
        attempt = QuizAttempt.objects.create(user=user, quiz=quiz)
        score = 0
        questions = list(quiz.questions.prefetch_related("choices"))
        batch = []
        for question in questions:
            choices = list(question.choices.all())
            right = next(c for c in choices if c.is_correct)
            roll = rng.random()
            if roll < 0.03:
                choice = None
            elif roll < 0.03 + p:
                choice, score = right, score + question.points
            else:
                choice = rng.choice([c for c in choices if not c.is_correct])
            batch.append(AttemptAnswer(attempt=attempt, question=question, choice=choice))
        AttemptAnswer.objects.bulk_create(batch)
        started = when - timedelta(minutes=rng.randint(4, 14))
        QuizAttempt.objects.filter(pk=attempt.pk).update(started_at=started, submitted_at=when, score=score)
        total = sum(q.points for q in questions)
        return float(score / total) if total else 0.0

    def read(self, user, course, profile, when):
        pages = course.page_count or 1
        share = min(1.0, max(0.15, self.rng.gauss(profile["diligence"], 0.2)))
        seen = list(range(1, max(1, round(pages * share)) + 1))
        reading = services.record_reading(user, course, seen, last_page=seen[-1], page_count=pages)
        CourseReading.objects.filter(pk=reading.pk).update(updated_at=when, started_at=when - timedelta(days=1))
        if reading.completed_at:
            CourseReading.objects.filter(pk=reading.pk).update(completed_at=when)

    def review(self, user, course, profile, when):
        rating = max(2, min(5, round(self.rng.gauss(3.6 + profile["skill"], 0.7))))
        comment = self.rng.choice(people.REVIEW_COMMENTS[rating])
        review = CourseReview.objects.create(user=user, course=course, rating=rating, comment=comment)
        CourseReview.objects.filter(pk=review.pk).update(created_at=when, updated_at=when)

    def extras(self):
        for profile in self.learners:
            user = profile["user"]
            log = ActivityLog.objects.create(actor=user, kind=ActivityLog.Kind.NEW_LEARNER, label=user.full_name, detail=user.email)
            ActivityLog.objects.filter(pk=log.pk).update(created_at=user.created_at)
        invited = User.objects.filter(invited_at__isnull=False, email__in=[l[2] for l in people.LEARNERS])
        for user in invited:
            log = ActivityLog.objects.create(actor=self.admins["mehdi"], kind=ActivityLog.Kind.USER_INVITED, label=user.full_name, detail=user.email)
            ActivityLog.objects.filter(pk=log.pk).update(created_at=user.created_at)
        for imp in QuestionImport.objects.select_related("imported_by", "course"):
            log = ActivityLog.objects.create(actor=imp.imported_by, kind=ActivityLog.Kind.IMPORT, label=imp.file_name,
                                             detail=f"{imp.rows_imported} lignes importées")
            ActivityLog.objects.filter(pk=log.pk).update(created_at=imp.imported_at)

    # ------------------------------------------------------------------ bilan et export
    def report(self, password):
        self.stdout.write(self.style.SUCCESS("Jeu de données réaliste créé."))
        self.stdout.write(f"  {Branch.objects.count()} branches, {Domain.objects.count()} domaines, {Subject.objects.count()} matières, "
                          f"{Course.objects.filter(status='published').count()} cours publiés + {Course.objects.filter(status='draft').count()} brouillons")
        self.stdout.write(f"  {Quiz.objects.count()} quiz, {sum(q.questions.count() for q in Quiz.objects.all())} questions")
        self.stdout.write(f"  {User.objects.filter(role='admin', email__in=[a[3] for a in people.ADMINS]).count()} administrateurs, "
                          f"{len(people.LEARNERS)} apprenants ({len(self.learners)} avec un compte actif ou désactivé)")
        self.stdout.write(f"  {QuizAttempt.objects.count()} tentatives, {Certification.objects.count()} certifications délivrées")
        self.stdout.write(f"  Mot de passe de tous les comptes : {password}")

    def export(self, folder, password):
        if folder.exists():
            shutil.rmtree(folder)
        for sub in ("cours", "resumes", "quiz", "certificats"):
            (folder / sub).mkdir(parents=True, exist_ok=True)
        catalog_rows = []
        for n, (data, course) in enumerate(self.courses, start=1):
            base = f"{n:02d}_{slugify(data['title'])[:50]}"
            author = self.admins[data["author"]].full_name
            (folder / "cours" / f"{base}.pdf").write_bytes(course_pdf(data, author))
            if data["published"] is not None:
                (folder / "resumes" / f"{base}_resume.pdf").write_bytes(summary_pdf(data, author))
            for level, label in LEVELS:
                if data[level]:
                    (folder / "quiz" / f"{base}_{label}.xlsx").write_bytes(bank_xlsx(data[level]))
            catalog_rows.append([n, data["branch"], data["domain"], data["subject"], data["title"],
                                 "brouillon" if data["published"] is None else "publié", course.page_count, author,
                                 len(data["easy"]), len(data["medium"]), len(data["hard"]), base])
        with open(folder / "catalogue.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["n", "branche", "domaine", "matiere", "cours", "statut", "pages", "auteur", "questions_facile",
                        "questions_moyen", "questions_difficile", "fichiers"])
            w.writerows(catalog_rows)
        with open(folder / "comptes.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["prenom", "nom", "email", "role", "mot_de_passe", "statut", "niveau_etudes", "filiere", "domaines_suivis"])
            for _k, first, last, email, _d in people.ADMINS:
                w.writerow([first, last, email, "admin", password, "actif", "", "", ""])
            for (first, last, email, level, field, domains, _s, _d, _j, _l, status) in people.LEARNERS:
                label = {"active": "actif", "inactive": "désactivé", "invited": "invitation en attente"}[status]
                w.writerow([first, last, email, "apprenant", password if status != "invited" else "", label, level, field, ", ".join(domains)])
        with open(folder / "certifications.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["code", "apprenant", "email", "domaine", "moyenne", "delivree_le", "fichier"])
            for cert in Certification.objects.select_related("user", "domain").order_by("issued_at"):
                name = f"{cert.certificate_code}_{slugify(cert.user.full_name)}.pdf"
                (folder / "certificats" / name).write_bytes(build_certificate_pdf(cert))
                w.writerow([cert.certificate_code, cert.user.full_name, cert.user.email, cert.domain.name,
                            f"{cert.average_score:.1f}".replace(".", ","), timezone.localtime(cert.issued_at).strftime("%d/%m/%Y"), name])
        guide = Path(__file__).resolve().parents[2] / "realistic" / "LISEZMOI.md"
        if guide.exists():
            shutil.copy(guide, folder / "LISEZMOI.md")
        self.stdout.write(self.style.SUCCESS(f"Fichiers exportés dans {folder}"))
