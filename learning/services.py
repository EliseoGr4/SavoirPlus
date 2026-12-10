"""Logique métier : correction, progression, certification.

Règles provisoires (le dossier de conception les laisse « à définir ») :
- score d'une tentative = somme des points des questions correctement répondues ;
- pourcentage = score / total des points du quiz ;
- un cours est « validé » si son meilleur pourcentage atteint le seuil de son domaine ;
- un domaine est certifié si la moyenne des meilleurs scores de ses cours atteint le seuil
  (et, si CERTIFICATION_REQUIRE_ALL_COURSES, que tous ses cours ayant un quiz ont été tentés).
"""
import random
import re
import secrets
import unicodedata
from dataclasses import dataclass, field
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from catalog.models import Course
from .models import AttemptAnswer, Certification, CourseReading, Progress, Question, Quiz, QuizAttempt

# Intervalles des rappels de révision espacés (en jours).
REVIEW_INTERVALS = [1, 3, 7, 14, 30]

LEVELS = [Quiz.Difficulty.EASY, Quiz.Difficulty.MEDIUM, Quiz.Difficulty.HARD]
DIFFICULTY_QUESTION_TARGETS = Quiz.DIFFICULTY_QUESTION_TARGETS
LEVEL_ORDER = {level.value: i for i, level in enumerate(LEVELS)}
ZERO = Decimal("0")
CENT = Decimal("0.01")


def q2(value):
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


# --- Scores -------------------------------------------------------------
def quiz_total_points(quiz_id):
    return Question.objects.filter(quiz_id=quiz_id).aggregate(t=Sum("points"))["t"] or ZERO


def percent(score, total):
    if not total:
        return ZERO
    return q2(Decimal(score or 0) * 100 / Decimal(total))


def attempt_percent(attempt, totals=None):
    if attempt.question_order:
        return percent(attempt.score, attempt_total_points(attempt))
    totals = totals if totals is not None else {}
    if attempt.quiz_id not in totals:
        totals[attempt.quiz_id] = quiz_total_points(attempt.quiz_id)
    return percent(attempt.score, totals[attempt.quiz_id])


def submitted_attempts(user, **filters):
    """Tentatives soumises et comptées (hors révisions des erreurs)."""
    return QuizAttempt.objects.filter(
        user=user, submitted_at__isnull=False, mode=QuizAttempt.Mode.FULL, **filters
    ).select_related("quiz")


def attempts_stats(attempts):
    """(nombre, score moyen en %) pour une liste de tentatives soumises."""
    totals, values = {}, []
    for attempt in attempts:
        values.append(attempt_percent(attempt, totals))
    if not values:
        return 0, None
    return len(values), q2(sum(values) / len(values))


# --- Correction -----------------------------------------------------------
def visible_quizzes(course, user=None):
    """Quiz jouables d'un cours : avec questions, et publiés (sauf pour un administrateur)."""
    qs = course.quizzes.annotate(n=Count("questions")).filter(n__gt=0)
    if user is None or not user.is_admin_role:
        qs = qs.filter(status=Quiz.Status.PUBLISHED)
    return qs


def attempt_questions(attempt):
    """Questions de la tentative, dans l'ordre présenté (sous-ensemble pour une révision des erreurs)."""
    questions = list(attempt.quiz.questions.prefetch_related("choices"))
    ids = attempt.question_ids()
    if ids:
        by_id = {q.id: q for q in questions}
        questions = [by_id[i] for i in ids if i in by_id]
    if attempt.shuffle_seed:
        rng = random.Random(attempt.shuffle_seed)
        for q in questions:
            choices = list(q.choices.all())
            rng.shuffle(choices)
            q.ordered_choices = choices
    else:
        for q in questions:
            q.ordered_choices = list(q.choices.all())
    return questions


def start_attempt(user, quiz, mode=QuizAttempt.Mode.FULL, source=None):
    """Crée une tentative (5/10/20 questions selon le niveau, ordre aléatoire et chronomètre selon le réglage)."""
    ids = list(quiz.questions.values_list("id", flat=True))
    total_bank = len(ids)
    if mode == QuizAttempt.Mode.MISTAKES and source is not None:
        wrong = set(
            source.answers.filter(Q(choice__isnull=True) | Q(choice__is_correct=False)).values_list("question_id", flat=True)
        )
        ids = [i for i in ids if i in wrong]
    seed = 0
    if quiz.shuffle:
        seed = secrets.randbelow(2**31 - 1) + 1
        random.Random(seed).shuffle(ids)
    if mode == QuizAttempt.Mode.FULL:
        ids = ids[: quiz.target_question_count]
    deadline = None
    if quiz.time_limit and mode == QuizAttempt.Mode.FULL:
        deadline = timezone.now() + timedelta(minutes=quiz.time_limit)
    return QuizAttempt.objects.create(
        user=user,
        quiz=quiz,
        mode=mode,
        source_attempt=source,
        question_order=",".join(str(i) for i in ids) if (quiz.shuffle or mode == QuizAttempt.Mode.MISTAKES or len(ids) < total_bank) else "",
        shuffle_seed=seed,
        deadline=deadline,
    )


def attempt_total_points(attempt):
    ids = attempt.question_ids()
    if ids:
        return Question.objects.filter(id__in=ids).aggregate(t=Sum("points"))["t"] or ZERO
    return quiz_total_points(attempt.quiz_id)


@transaction.atomic
def grade_attempt(attempt):
    """Corrige une tentative : score, progression, certification, notifications."""
    attempt = QuizAttempt.objects.select_related("quiz__course__subject__domain", "user").get(pk=attempt.pk)
    if attempt.submitted_at:
        return attempt
    answers = {a.question_id: a for a in attempt.answers.select_related("choice")}
    score = ZERO
    for question in attempt_questions(attempt):
        answer = answers.get(question.id)
        if answer is None:
            AttemptAnswer.objects.create(attempt=attempt, question=question, choice=None)
        elif answer.choice_id and answer.choice.is_correct:
            score += question.points
    attempt.score = q2(score)
    attempt.submitted_at = timezone.now()
    attempt.save(update_fields=["score", "submitted_at"])
    if attempt.is_practice:
        return attempt  # entraînement : ni progression ni certification
    course = attempt.quiz.course
    progress = update_progress(attempt.user, course)
    schedule_review(progress)
    had_cert = Certification.objects.filter(user=attempt.user, domain=course.subject.domain).exists()
    cert = evaluate_certification(attempt.user, course.subject.domain)
    from activity import services as activity
    from activity.models import ActivityLog, Notification

    pct_value = percent(attempt.score, attempt_total_points(attempt))
    activity.notify(
        attempt.user,
        Notification.Kind.RESULT,
        _("Résultat : %(course)s") % {"course": course.title},
        _("Vous avez obtenu %(pct)s %% au quiz %(level)s.") % {"pct": f"{pct_value:.0f}", "level": attempt.quiz.get_difficulty_display().lower()},
        reverse("learning:result", args=[attempt.pk]),
    )
    if cert is not None and not had_cert:
        activity.notify(
            attempt.user,
            Notification.Kind.CERTIFICATION,
            _("Certification obtenue : %(domain)s") % {"domain": course.subject.domain.name},
            _("Félicitations ! Votre certificat est disponible."),
            reverse("learning:certifications"),
        )
        activity.log(attempt.user, ActivityLog.Kind.CERTIFICATION, course.subject.domain.name, attempt.user.full_name)
    return attempt


def schedule_review(progress):
    """Planifie le premier rappel de révision après une tentative (si le cours n'est pas maîtrisé)."""
    if progress is None:
        return
    if progress.best_score >= 100:
        progress.next_review_at, progress.review_step = None, 0
    else:
        progress.review_step = 0
        progress.next_review_at = timezone.now() + timedelta(days=REVIEW_INTERVALS[0])
    progress.save(update_fields=["review_step", "next_review_at"])


def send_due_reminders(now=None):
    """Envoie les rappels de révision arrivés à échéance (commande send_reminders, à lancer chaque jour)."""
    from activity import services as activity
    from activity.models import Notification

    now = now or timezone.now()
    sent = 0
    due = Progress.objects.filter(next_review_at__lte=now).select_related("user", "course")
    for p in due:
        if p.user.is_active and p.user.role == "learner":
            if activity.notify(
                p.user,
                Notification.Kind.REMINDER,
                _("Petit rappel : %(course)s") % {"course": p.course.title},
                _("Votre meilleur score est de %(pct)s %%. Une révision rapide ancre vos acquis.") % {"pct": f"{p.best_score:.0f}"},
                reverse("catalog:course", args=[p.course_id]),
            ):
                sent += 1
        step = p.review_step + 1
        p.review_step = step
        p.next_review_at = now + timedelta(days=REVIEW_INTERVALS[step]) if step < len(REVIEW_INTERVALS) else None
        p.save(update_fields=["review_step", "next_review_at"])
    return sent


def update_progress(user, course):
    attempts = list(submitted_attempts(user, quiz__course=course))
    if not attempts:
        Progress.objects.filter(user=user, course=course).delete()
        return None
    totals = {}
    best = max(attempt_percent(a, totals) for a in attempts)
    obj, _created = Progress.objects.update_or_create(
        user=user,
        course=course,
        defaults={
            "best_score": best,
            "attempts_count": len(attempts),
            "last_attempt_at": max(a.submitted_at for a in attempts),
        },
    )
    return obj


# --- Progression / validation --------------------------------------------
def validated_course_ids(user):
    result = set()
    for p in Progress.objects.filter(user=user, attempts_count__gt=0).select_related("course__subject__domain"):
        if p.best_score >= p.course.subject.domain.certification_threshold:
            result.add(p.course_id)
    return result


def published_courses_with_quiz(**filters):
    return (
        Course.objects.filter(
            status=Course.Status.PUBLISHED,
            quizzes__questions__isnull=False,
            quizzes__status=Quiz.Status.PUBLISHED,
            **filters,
        )
        .distinct()
        .select_related("subject__domain__branch")
    )


# --- Certification --------------------------------------------------------
@dataclass
class DomainStatus:
    domain: object
    courses_total: int = 0
    courses_attempted: int = 0
    average: Decimal = ZERO
    threshold: Decimal = ZERO
    eligible: bool = False
    certification: object = None
    courses: list = field(default_factory=list)

    @property
    def remaining(self):
        return self.courses_total - self.courses_attempted

    @property
    def started(self):
        return self.courses_attempted > 0

    @property
    def certified(self):
        return self.certification is not None


def domain_status(user, domain):
    courses = list(published_courses_with_quiz(subject__domain=domain))
    progress = {
        p.course_id: p
        for p in Progress.objects.filter(user=user, course__in=courses, attempts_count__gt=0)
    }
    attempted = [c for c in courses if c.id in progress]
    average = q2(sum(progress[c.id].best_score for c in attempted) / len(attempted)) if attempted else ZERO
    complete = (len(attempted) == len(courses)) if settings.CERTIFICATION_REQUIRE_ALL_COURSES else bool(attempted)
    threshold = Decimal(domain.certification_threshold)
    return DomainStatus(
        domain=domain,
        courses_total=len(courses),
        courses_attempted=len(attempted),
        average=average,
        threshold=threshold,
        eligible=bool(courses) and complete and average >= threshold,
        certification=Certification.objects.filter(user=user, domain=domain).first(),
        courses=courses,
    )


def generate_certificate_code(domain):
    letters = unicodedata.normalize("NFKD", domain.name).encode("ascii", "ignore").decode().upper()
    prefix = (re.sub(r"[^A-Z]", "", letters) + "XXX")[:3]
    year = timezone.now().year
    while True:
        code = f"SP-{prefix}-{year}-{secrets.randbelow(10000):04d}"
        if not Certification.objects.filter(certificate_code=code).exists():
            return code


def evaluate_certification(user, domain):
    """Délivre la certification du domaine si les conditions sont réunies (jamais retirée ensuite)."""
    status = domain_status(user, domain)
    if status.certified or not status.eligible:
        return status.certification
    cert = Certification.objects.create(
        user=user,
        domain=domain,
        average_score=status.average,
        certificate_code=generate_certificate_code(domain),
    )
    return cert


# --- Lecture des cours (« % lu ») -------------------------------------------
def record_reading(user, course, pages, last_page=None, page_count=None):
    """Enregistre les pages vues d'un PDF. Retourne l'objet CourseReading."""
    reading, _created = CourseReading.objects.get_or_create(user=user, course=course)
    total = page_count or course.page_count or reading.page_count
    if page_count and course.page_count != page_count:
        Course.objects.filter(pk=course.pk).update(page_count=page_count)
    seen = reading.pages()
    for p in pages:
        try:
            p = int(p)
        except (TypeError, ValueError):
            continue
        if 1 <= p <= (total or 10_000):
            seen.add(p)
    reading.pages_seen = ",".join(str(p) for p in sorted(seen))
    reading.page_count = total or 0
    if last_page:
        try:
            reading.last_page = max(1, int(last_page))
        except (TypeError, ValueError):
            pass
    if reading.page_count and len(seen) >= reading.page_count and reading.completed_at is None:
        reading.completed_at = timezone.now()
    reading.save()
    return reading


# --- Indicateurs apprenant (D1) ----------------------------------------------
def overall_progress(user):
    """Progression globale = moyenne des meilleurs scores des cours tentés."""
    values = list(Progress.objects.filter(user=user, attempts_count__gt=0).values_list("best_score", flat=True))
    return (q2(sum(values) / len(values)) if values else ZERO), len(values)


def weekly_scores(attempts, weeks=7, now=None):
    """Score moyen (%) par semaine glissante sur les N dernières semaines (None si aucune tentative)."""
    now = now or timezone.now()
    buckets = [[] for _ in range(weeks)]
    totals = {}
    for a in attempts:
        age = (now - a.submitted_at).days // 7
        if 0 <= age < weeks:
            buckets[weeks - 1 - age].append(attempt_percent(a, totals))
    return [q2(sum(b) / len(b)) if b else None for b in buckets]
