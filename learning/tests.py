import io
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from openpyxl import Workbook
from pypdf import PdfReader

from accounts.models import User
from backoffice import importer
from catalog.models import Branch, Course, Domain, Subject
from learning import services
from learning.models import Certification, Choice, Question, Quiz, QuizAttempt


def make_course(subject, title, admin, status="published"):
    c = Course(subject=subject, title=title, status=status, created_by=admin)
    c.course_pdf.save("c.pdf", SimpleUploadedFile("c.pdf", b"%PDF-1.4 test"), save=False)
    c.save()
    return c


def make_quiz(course, difficulty="easy", n=2):
    quiz = Quiz.objects.create(course=course, difficulty=difficulty, title="q")
    for i in range(n):
        q = Question.objects.create(quiz=quiz, statement=f"Q{i}", points=1)
        Choice.objects.create(question=q, label="ok", is_correct=True)
        Choice.objects.create(question=q, label="ko", is_correct=False)
    return quiz


def answer(client, attempt, picks):
    """picks : liste de 'ok'/'ko'/None par question."""
    url = reverse("learning:take", args=[attempt.pk])
    questions = list(attempt.quiz.questions.all())
    for i, (q, pick) in enumerate(zip(questions, picks), start=1):
        data = {"current": i, "goto": min(i + 1, len(questions))}
        if pick:
            data["choice"] = q.choices.get(label=pick).id
        client.post(url, data)
    return client.post(url, {"current": 1, "submit": 1})


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user("a@x.fr", "pass12345", first_name="A", last_name="Admin", role="admin")
        cls.learner = User.objects.create_user("l@x.fr", "pass12345", first_name="Lea", last_name="Apprenante")
        branch = Branch.objects.create(name="Info")
        cls.domain = Domain.objects.create(branch=branch, name="Données", certification_threshold=70)
        cls.subject = Subject.objects.create(domain=cls.domain, name="SQL")


class GradingTests(Base):
    def test_score_progress_and_certification(self):
        c1 = make_course(self.subject, "C1", self.admin)
        c2 = make_course(self.subject, "C2", self.admin)
        q1, q2 = make_quiz(c1), make_quiz(c2)
        self.client.force_login(self.learner)
        r = self.client.post(reverse("learning:start", args=[q1.pk]))
        attempt = QuizAttempt.objects.get()
        self.assertRedirects(r, reverse("learning:take", args=[attempt.pk]))
        answer(self.client, attempt, ["ok", None])  # 1 bonne, 1 sans réponse
        attempt.refresh_from_db()
        self.assertEqual(attempt.score, Decimal("1.00"))
        self.assertEqual(attempt.answers.count(), 2)
        p = self.learner.progress.get(course=c1)
        self.assertEqual((p.best_score, p.attempts_count), (Decimal("50.00"), 1))
        self.assertFalse(Certification.objects.exists())  # c2 pas encore tenté
        self.client.post(reverse("learning:start", args=[q1.pk]))
        a2 = QuizAttempt.objects.filter(submitted_at=None).get()
        answer(self.client, a2, ["ok", "ok"])
        self.assertEqual(self.learner.progress.get(course=c1).best_score, Decimal("100.00"))
        self.assertFalse(Certification.objects.exists())
        self.client.post(reverse("learning:start", args=[q2.pk]))
        a3 = QuizAttempt.objects.filter(submitted_at=None).get()
        resp = answer(self.client, a3, ["ok", "ok"])
        cert = Certification.objects.get()
        self.assertEqual(cert.average_score, Decimal("100.00"))
        self.assertRegex(cert.certificate_code, r"^SP-DON-\d{4}-\d{4}$")
        self.assertContains(self.client.get(resp.url), "Félicitations")
        page = self.client.get(reverse("learning:certifications"))
        self.assertContains(page, f'href="{reverse("learning:certificate", args=[cert.pk])}" download')
        pdf = self.client.get(reverse("learning:certificate", args=[cert.pk]))
        self.assertEqual(pdf["Content-Type"], "application/pdf")
        self.assertIn("attachment", pdf["Content-Disposition"])
        self.assertTrue(pdf["Content-Disposition"].endswith(".pdf\""))
        self.assertTrue(pdf.content.startswith(b"%PDF"))
        self.assertEqual(len(PdfReader(io.BytesIO(pdf.content)).pages), 1)
        self.assertContains(self.client.get(reverse("learning:verify", args=[cert.certificate_code])), "authentique")

    def test_below_threshold_no_certification(self):
        c1 = make_course(self.subject, "C1", self.admin)
        q1 = make_quiz(c1)
        self.client.force_login(self.learner)
        self.client.post(reverse("learning:start", args=[q1.pk]))
        answer(self.client, QuizAttempt.objects.get(), ["ok", "ko"])
        self.assertFalse(Certification.objects.exists())
        status = services.domain_status(self.learner, self.domain)
        self.assertEqual((status.average, status.remaining, status.eligible), (Decimal("50.00"), 0, False))

    def test_draft_course_hidden_for_learner(self):
        draft = make_course(self.subject, "D", self.admin, status="draft")
        self.client.force_login(self.learner)
        self.assertEqual(self.client.get(reverse("catalog:course", args=[draft.pk])).status_code, 404)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("catalog:course", args=[draft.pk])).status_code, 200)

    def test_pdf_download_only_when_published(self):
        pub = make_course(self.subject, "P", self.admin)
        self.client.force_login(self.learner)
        r = self.client.get(reverse("catalog:course_file", args=[pub.pk, "cours"]) + "?telecharger=1")
        self.assertEqual(r.status_code, 200)
        self.assertIn("attachment", r["Content-Disposition"])
        self.assertEqual(self.client.get(reverse("catalog:course_file", args=[pub.pk, "resume"])).status_code, 404)

    def test_other_user_cannot_open_attempt(self):
        c1 = make_course(self.subject, "C1", self.admin)
        quiz = make_quiz(c1)
        attempt = QuizAttempt.objects.create(user=self.learner, quiz=quiz)
        other = User.objects.create_user("o@x.fr", "pass12345", first_name="O", last_name="O")
        self.client.force_login(other)
        self.assertEqual(self.client.get(reverse("learning:take", args=[attempt.pk])).status_code, 404)


def workbook(rows):
    wb = Workbook()
    ws = wb.active
    ws.append(["enonce", "choix_1", "choix_2", "choix_3", "choix_4", "bonne_reponse", "explication", "points"])
    for r in rows:
        ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    return SimpleUploadedFile("banque.xlsx", buf.getvalue())


class ImportTests(Base):
    def test_import_rules_and_history(self):
        course = make_course(self.subject, "C1", self.admin)
        rows = [["Ok ?", "a", "b", "c", "d", 2, "expl", 2]] + [[None] * 8 for _ in range(10)]
        rows[1] = ["Sans bonne", "a", "b", None, None, None, None, None]
        rows[2] = ["Un seul choix", "a", None, None, None, 1, None, None]
        rows[3] = [None, "a", "b", None, None, 1, None, None]
        rows[4] = ["Mauvais n°", "a", "b", None, None, 4, None, None]
        rows[5] = ["Ok ?", "a", "b", None, None, 1, None, None]  # doublon
        rows[6] = ["Points", "a", "b", None, None, 1, None, 0]
        rows[7] = ["Valide 2", "a", "b", None, None, 1.0, None, None]
        report = importer.run_import(workbook(rows[:8]), course, "medium", self.admin)
        self.assertEqual(report.imported, 2)
        self.assertEqual(dict(report.rejected), {
            3: "Aucune bonne réponse indiquée.", 4: "Moins de deux choix proposés.", 5: "Énoncé vide.",
            6: "La bonne réponse désigne un choix vide.", 7: "Question en double dans le fichier.", 8: "Valeur de points invalide."})
        quiz = Quiz.objects.get(course=course, difficulty="medium")
        self.assertEqual(quiz.questions.count(), 2)
        first = quiz.questions.first()
        self.assertEqual((first.points, first.choices.count(), first.choices.filter(is_correct=True).get().label), (2, 4, "b"))
        self.assertEqual(course.imports.get().rows_rejected, 6)
        again = importer.run_import(workbook(rows[:1]), course, "medium", self.admin)
        self.assertEqual(again.rejected, [(2, "Question déjà présente dans ce quiz.")])

    def test_missing_columns_and_bad_file(self):
        wb = Workbook(); wb.active.append(["foo"]); buf = io.BytesIO(); wb.save(buf)
        with self.assertRaises(importer.ImportFileError):
            importer.parse_workbook(SimpleUploadedFile("x.xlsx", buf.getvalue()))
        with self.assertRaises(importer.ImportFileError):
            importer.parse_workbook(SimpleUploadedFile("x.xlsx", b"pas un classeur"))

    def test_template_download_and_view(self):
        self.client.force_login(self.admin)
        r = self.client.get(reverse("backoffice:import_template"))
        self.assertEqual(r.status_code, 200)
        report = importer.parse_workbook(SimpleUploadedFile("m.xlsx", r.content))
        self.assertEqual(len(report.rows), 2)  # le modèle est lui-même importable
        course = make_course(self.subject, "C1", self.admin)
        r = self.client.post(reverse("backoffice:imports"), {"course": course.pk, "difficulty": "easy", "file": workbook([["Q", "a", "b", None, None, 1, None, None], [None, "a", "b", None, None, 1, None, None]])})
        self.assertContains(r, "1 ligne importée")
        record = course.imports.get()
        self.assertEqual(Quiz.objects.get(course=course).status, "draft")  # créé en brouillon
        csv_report = self.client.get(reverse("backoffice:import_report", args=[record.pk]))
        self.assertIn("Énoncé vide.", csv_report.content.decode("utf-8"))


class BackofficeTests(Base):
    def test_permissions(self):
        for name in ["dashboard", "catalog", "courses", "quizzes", "imports", "users", "stats", "activity"]:
            url = reverse(f"backoffice:{name}")
            self.client.force_login(self.learner)
            self.assertEqual(self.client.get(url).status_code, 403, name)
            self.client.force_login(self.admin)
            self.assertEqual(self.client.get(url).status_code, 200, name)
        self.client.logout()
        r = self.client.get(reverse("backoffice:dashboard"))
        self.assertRedirects(r, reverse("accounts:admin_login") + "?next=/gestion/", fetch_redirect_response=False)

    def test_course_form_errors_then_success(self):
        self.client.force_login(self.admin)
        r = self.client.post(reverse("backoffice:course_add"), {"title": "", "domain": self.domain.pk, "subject": self.subject.pk,
                                                                 "status": "draft", "summary_pdf": SimpleUploadedFile("r.pdf", b"%PDF-1.4 r")})
        self.assertContains(r, "2 champs à corriger")
        self.assertContains(r, "Ce champ est obligatoire.")
        self.assertContains(r, "Ajoutez le PDF du cours.")
        bad = SimpleUploadedFile("c.pdf", b"not a pdf")
        r = self.client.post(reverse("backoffice:course_add"), {"title": "T", "domain": self.domain.pk, "subject": self.subject.pk, "status": "draft", "course_pdf": bad})
        self.assertContains(r, "PDF valide")
        good = SimpleUploadedFile("c.pdf", b"%PDF-1.4 ok")
        r = self.client.post(reverse("backoffice:course_add"), {"title": "T", "domain": self.domain.pk, "subject": self.subject.pk, "status": "published", "course_pdf": good})
        c = Course.objects.get(title="T")
        self.assertRedirects(r, f"{reverse('backoffice:catalog')}?branche={self.domain.branch_id}&domaine={self.domain.pk}&matiere={self.subject.pk}")
        self.assertEqual(c.created_by, self.admin)
        self.assertIsNotNone(c.published_at)

    def test_question_form_roundtrip(self):
        c = make_course(self.subject, "C", self.admin)
        quiz = make_quiz(c, n=0)
        self.client.force_login(self.admin)
        self.client.post(reverse("backoffice:question_add", args=[quiz.pk]), {
            "statement": "S", "choice_1": "a", "choice_2": "b", "choice_3": "c", "correct": "3", "points": "1.5"})
        q = quiz.questions.get()
        self.assertEqual(q.choices.filter(is_correct=True).get().label, "c")
        self.client.post(reverse("backoffice:question_edit", args=[q.pk]), {
            "statement": "S2", "choice_1": "a", "choice_2": "b", "correct": "1", "points": "2"})
        q.refresh_from_db()
        self.assertEqual((q.statement, q.choices.count(), q.choices.get(is_correct=True).label), ("S2", 2, "a"))

    def test_user_management_guards(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("backoffice:user_toggle", args=[self.admin.pk]))
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)
        self.client.post(reverse("backoffice:user_toggle", args=[self.learner.pk]))
        self.learner.refresh_from_db()
        self.assertFalse(self.learner.is_active)
        self.assertIsNotNone(self.learner.deactivated_at)

    def test_taxonomy_protected_delete(self):
        self.client.force_login(self.admin)
        r = self.client.post(reverse("backoffice:taxonomy_delete", args=["domaine", self.domain.pk]), follow=True)
        self.assertContains(r, "Suppression impossible")
        self.assertTrue(Domain.objects.filter(pk=self.domain.pk).exists())


class AuthTests(Base):
    def test_register_login_redirects(self):
        data = {"last_name": "N", "first_name": "P", "email": "New@X.fr", "password1": "Motdepasse!42", "password2": "Motdepasse!42"}
        r = self.client.post(reverse("accounts:register"), data)
        self.assertContains(r, "accepter les conditions")  # case obligatoire
        r = self.client.post(reverse("accounts:register"), {**data, "accept_terms": "on"})
        self.assertRedirects(r, reverse("learning:dashboard"))
        new = User.objects.get(email="new@x.fr")
        self.assertEqual(new.role, "learner")
        self.assertIsNotNone(new.terms_accepted_at)
        self.client.logout()
        r = self.client.post(reverse("accounts:login"), {"username": "A@X.fr", "password": "pass12345"})
        self.assertRedirects(r, reverse("backoffice:dashboard"))
        self.client.logout()
        r = self.client.post(reverse("accounts:login"), {"username": "l@x.fr", "password": "faux"})
        self.assertContains(r, "incorrect")

    def test_register_validation(self):
        r = self.client.post(reverse("accounts:register"), {"last_name": "", "first_name": "P", "email": "l@x.fr", "password1": "a", "password2": "b"})
        self.assertContains(r, "Ce champ est obligatoire.")
        self.assertContains(r, "existe déjà")
        self.assertContains(r, "ne correspondent pas")
        r = self.client.post(reverse("accounts:register"), {"last_name": "N", "first_name": "P", "email": "z@x.fr", "password1": "Zq7!x", "password2": "Zq7!x", "accept_terms": "on"})
        self.assertContains(r, "6 caractères")  # 6 caractères minimum
        r = self.client.post(reverse("accounts:register"), {"last_name": "N", "first_name": "P", "email": "z@x.fr", "password1": "Zq7!xw", "password2": "Zq7!xw", "accept_terms": "on"})
        self.assertEqual(r.status_code, 302)
