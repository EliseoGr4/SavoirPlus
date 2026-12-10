from django.conf import settings
from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from catalog.models import Course, Domain


class Quiz(models.Model):
    class Difficulty(models.TextChoices):
        EASY = "easy", _("Facile")
        MEDIUM = "medium", _("Moyen")
        HARD = "hard", _("Difficile")

    DIFFICULTY_QUESTION_TARGETS = {
        Difficulty.EASY: 5,
        Difficulty.MEDIUM: 10,
        Difficulty.HARD: 20,
    }

    class Status(models.TextChoices):
        DRAFT = "draft", _("Brouillon")
        PUBLISHED = "published", _("Publié")

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="quizzes", verbose_name="cours")
    difficulty = models.CharField("niveau", max_length=10, choices=Difficulty.choices)
    title = models.CharField("titre", max_length=200)
    # Un quiz brouillon est invisible pour les apprenants.
    status = models.CharField("statut", max_length=20, choices=Status.choices, default=Status.PUBLISHED)
    shuffle = models.BooleanField("ordre aléatoire des questions et des choix", default=False)
    time_limit = models.PositiveIntegerField(
        "durée limite (minutes)", null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(600)]
    )
    created_at = models.DateTimeField("créé le", auto_now_add=True)

    class Meta:
        db_table = "quiz"
        verbose_name = "quiz"
        verbose_name_plural = "quiz"
        constraints = [models.UniqueConstraint(fields=["course", "difficulty"], name="uq_quiz_course_difficulty")]

    def __str__(self):
        return self.title

    @property
    def is_published(self):
        return self.status == self.Status.PUBLISHED

    @property
    def target_question_count(self):
        return self.DIFFICULTY_QUESTION_TARGETS.get(self.difficulty, 5)


class QuestionImport(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="imports", verbose_name="cours")
    imported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="question_imports",
        db_column="imported_by",
        verbose_name="importé par",
    )
    file_name = models.CharField("fichier", max_length=255)
    imported_at = models.DateTimeField("importé le", auto_now_add=True)
    rows_imported = models.PositiveIntegerField("lignes importées", default=0)
    rows_rejected = models.PositiveIntegerField("lignes rejetées", default=0)
    difficulty = models.CharField("niveau", max_length=10, choices=Quiz.Difficulty.choices, blank=True)
    # Lignes rejetées (JSON : [[ligne, motif], ...]) pour le rapport téléchargeable.
    report = models.TextField("rapport des rejets", blank=True)

    class Meta:
        db_table = "question_import"
        verbose_name = "import de questions"
        ordering = ["-imported_at"]

    def __str__(self):
        return self.file_name


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions", verbose_name="quiz")
    statement = models.TextField("énoncé")
    explanation = models.TextField("explication", blank=True)
    points = models.DecimalField("points", max_digits=5, decimal_places=2, default=1)
    question_import = models.ForeignKey(
        QuestionImport,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="questions",
        db_column="import_id",
        verbose_name="import d'origine",
    )

    class Meta:
        db_table = "question"
        verbose_name = "question"
        ordering = ["id"]

    def __str__(self):
        return self.statement[:80]


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices", verbose_name="question")
    label = models.CharField("libellé", max_length=500)
    is_correct = models.BooleanField("bonne réponse", default=False)

    class Meta:
        db_table = "choice"
        verbose_name = "choix"
        ordering = ["id"]

    def __str__(self):
        return self.label


class QuizAttempt(models.Model):
    class Mode(models.TextChoices):
        FULL = "full", _("Quiz complet")
        MISTAKES = "mistakes", _("Révision des erreurs")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attempts", verbose_name="apprenant")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts", verbose_name="quiz")
    started_at = models.DateTimeField("commencé le", default=timezone.now)
    submitted_at = models.DateTimeField("soumis le", null=True, blank=True)
    score = models.DecimalField("score (points)", max_digits=6, decimal_places=2, null=True, blank=True)
    # « mistakes » : entraînement sur les erreurs d'une tentative précédente (non compté dans la progression).
    mode = models.CharField("mode", max_length=10, choices=Mode.choices, default=Mode.FULL)
    source_attempt = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="retries", verbose_name="tentative d'origine"
    )
    # Ordre des questions présentées (identifiants séparés par des virgules) ; vide = ordre du quiz.
    question_order = models.TextField("ordre des questions", blank=True)
    # Graine de mélange des choix (ordre aléatoire stable pendant la tentative).
    shuffle_seed = models.PositiveIntegerField("graine de mélange", default=0)
    deadline = models.DateTimeField("heure limite", null=True, blank=True)

    class Meta:
        db_table = "quiz_attempt"
        verbose_name = "tentative"
        ordering = ["-started_at"]

    @property
    def is_submitted(self):
        return self.submitted_at is not None

    @property
    def is_practice(self):
        return self.mode == self.Mode.MISTAKES

    def question_ids(self):
        return [int(x) for x in self.question_order.split(",") if x.strip().isdigit()]


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name="answers", verbose_name="tentative")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="given_answers", verbose_name="question")
    choice = models.ForeignKey(
        Choice, on_delete=models.SET_NULL, null=True, blank=True, related_name="selections", verbose_name="choix"
    )

    class Meta:
        db_table = "attempt_answer"
        verbose_name = "réponse donnée"
        constraints = [models.UniqueConstraint(fields=["attempt", "question"], name="uq_answer_attempt_question")]


class Progress(models.Model):
    """Suivi d'un apprenant sur un cours (meilleur score en %, nombre de tentatives)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="progress", verbose_name="apprenant")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="progress", verbose_name="cours")
    best_score = models.DecimalField("meilleur score (%)", max_digits=5, decimal_places=2, default=0)
    attempts_count = models.PositiveIntegerField("tentatives", default=0)
    last_attempt_at = models.DateTimeField("dernière tentative", null=True, blank=True)
    # Rappels de révision espacés (1, 3, 7, 14, 30 jours).
    review_step = models.PositiveSmallIntegerField("étape de révision", default=0)
    next_review_at = models.DateTimeField("prochaine révision", null=True, blank=True)

    class Meta:
        db_table = "progress"
        verbose_name = "progression"
        verbose_name_plural = "progressions"
        constraints = [models.UniqueConstraint(fields=["user", "course"], name="uq_progress_user_course")]


class Certification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="certifications", verbose_name="apprenant")
    domain = models.ForeignKey(Domain, on_delete=models.PROTECT, related_name="certifications", verbose_name="domaine")
    average_score = models.DecimalField("moyenne obtenue (%)", max_digits=5, decimal_places=2)
    issued_at = models.DateTimeField("délivrée le", default=timezone.now)
    certificate_code = models.CharField("code de vérification", max_length=30, unique=True)

    class Meta:
        db_table = "certification"
        verbose_name = "certification"
        ordering = ["-issued_at"]
        constraints = [models.UniqueConstraint(fields=["user", "domain"], name="uq_certification_user_domain")]


class CourseReading(models.Model):
    """Suivi de lecture du PDF d'un cours (pages vues) : sert au « % lu »."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="readings", verbose_name="apprenant")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="readings", verbose_name="cours")
    pages_seen = models.TextField("pages vues", blank=True)  # « 1,2,3 »
    page_count = models.PositiveIntegerField("nombre de pages", default=0)
    last_page = models.PositiveIntegerField("dernière page", default=1)
    started_at = models.DateTimeField("commencé le", auto_now_add=True)
    updated_at = models.DateTimeField("mis à jour le", auto_now=True)
    completed_at = models.DateTimeField("terminé le", null=True, blank=True)

    class Meta:
        db_table = "course_reading"
        verbose_name = "lecture"
        constraints = [models.UniqueConstraint(fields=["user", "course"], name="uq_reading_user_course")]

    def pages(self):
        return {int(x) for x in self.pages_seen.split(",") if x.strip().isdigit()}

    @property
    def percent(self):
        if not self.page_count:
            return 0
        return min(100, round(len(self.pages()) * 100 / self.page_count))

    @property
    def is_completed(self):
        return self.completed_at is not None


class CourseReview(models.Model):
    """Note (1 à 5) et avis d'un apprenant sur un cours."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews", verbose_name="apprenant")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="reviews", verbose_name="cours")
    rating = models.PositiveSmallIntegerField("note", validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField("avis", blank=True, max_length=1500)
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    updated_at = models.DateTimeField("mis à jour le", auto_now=True)

    class Meta:
        db_table = "course_review"
        verbose_name = "avis"
        verbose_name_plural = "avis"
        ordering = ["-updated_at"]
        constraints = [models.UniqueConstraint(fields=["user", "course"], name="uq_review_user_course")]
