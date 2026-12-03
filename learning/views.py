from datetime import timedelta
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from catalog.models import Course, Domain

from . import services
from .certificate import build_certificate_pdf, qr_svg
from .models import AttemptAnswer, Certification, Choice, CourseReading, Progress, Quiz, QuizAttempt


def _with_quiz_count(qs):
    return qs.annotate(n_quiz=Count("quizzes", filter=Q(quizzes__status=Quiz.Status.PUBLISHED), distinct=True))


@login_required
def dashboard(request):
    """Tableau de bord apprenant."""
    user = request.user
    if user.is_admin_role and request.GET.get("apercu") != "1":
        return redirect("backoffice:dashboard")
    overall, tried = services.overall_progress(user)
    validated = services.validated_course_ids(user)
    readings = CourseReading.objects.filter(user=user, course__status=Course.Status.PUBLISHED).select_related("course__subject")
    consulted_ids = set(readings.values_list("course_id", flat=True)) | set(
        Progress.objects.filter(user=user, attempts_count__gt=0).values_list("course_id", flat=True)
    )
    count, average = services.attempts_stats(services.submitted_attempts(user))
    certs = list(user.certifications.select_related("domain"))
    # Prochain petit pas : dernier cours lu non terminé, sinon dernier cours tenté.
    next_reading = readings.filter(completed_at__isnull=True).order_by("-updated_at").first()
    if next_reading is None:
        last = Progress.objects.filter(user=user, course__status=Course.Status.PUBLISHED).select_related("course__subject").order_by("-last_attempt_at").first()
        next_course = last.course if last else None
    else:
        next_course = next_reading.course
    # Recommandations : cours publiés non tentés, même matière ou même domaine que l'activité récente.
    recent_subjects = list(
        Course.objects.filter(id__in=consulted_ids).values_list("subject_id", "subject__domain_id")
    )
    subject_ids = {s for s, _d in recent_subjects}
    domain_ids = {d for _s, d in recent_subjects}
    pool = _with_quiz_count(
        Course.objects.filter(status=Course.Status.PUBLISHED).exclude(id__in=consulted_ids).select_related("subject__domain")
    )
    recos = list(pool.filter(subject_id__in=subject_ids).order_by("published_at")[:2])
    if len(recos) < 2:
        recos += list(pool.filter(subject__domain_id__in=domain_ids).exclude(id__in=[c.id for c in recos]).order_by("published_at")[: 2 - len(recos)])
    if len(recos) < 2:
        recos += list(pool.exclude(id__in=[c.id for c in recos]).order_by("-published_at")[: 2 - len(recos)])
    validated_by_subject = {}
    for c in Course.objects.filter(id__in=validated).select_related("subject"):
        validated_by_subject[c.subject.name] = validated_by_subject.get(c.subject.name, 0) + 1
    top_subject = max(validated_by_subject.items(), key=lambda kv: kv[1], default=None)
    return render(
        request,
        "learning/dashboard.html",
        {
            "nav": "dashboard",
            "overall": overall,
            "tried": tried,
            "consulted": len(consulted_ids),
            "validated_count": len(validated),
            "top_subject": top_subject,
            "attempts_count": count,
            "average": average,
            "certs": certs,
            "next_course": next_course,
            "next_reading": next_reading or (CourseReading.objects.filter(user=user, course=next_course).first() if next_course else None),
            "recos": recos,
        },
    )


@login_required
def my_courses(request):
    """Mes cours : en cours / terminés / tous (cours lus ou tentés)."""
    user = request.user
    tab = request.GET.get("filtre", "en-cours")
    readings = {r.course_id: r for r in CourseReading.objects.filter(user=user)}
    progress = {p.course_id: p for p in Progress.objects.filter(user=user, attempts_count__gt=0)}
    ids = set(readings) | set(progress)
    courses = list(
        _with_quiz_count(Course.objects.filter(id__in=ids, status=Course.Status.PUBLISHED).select_related("subject__domain"))
    )
    rows = []
    for c in courses:
        r, p = readings.get(c.id), progress.get(c.id)
        done = bool(r and r.is_completed)
        last = max([d for d in (r.updated_at if r else None, p.last_attempt_at if p else None) if d], default=None)
        rows.append({"course": c, "reading": r, "progress": p, "done": done, "last": last})
    rows.sort(key=lambda x: x["last"] or timezone.now() - timedelta(days=3650), reverse=True)
    counts = {"en-cours": sum(1 for x in rows if not x["done"]), "termines": sum(1 for x in rows if x["done"]), "tous": len(rows)}
    if tab == "termines":
        shown = [x for x in rows if x["done"]]
    elif tab == "tous":
        shown = rows
    else:
        tab, shown = "en-cours", [x for x in rows if not x["done"]]
    return render(request, "learning/my_courses.html", {"nav": "courses", "tab": tab, "rows": shown, "counts": counts})


# --- Quiz ---------------------------------------------------------------------------
@login_required
@require_POST
def start_quiz(request, pk):
    quiz = get_object_or_404(Quiz.objects.select_related("course"), pk=pk)
    if not request.user.is_admin_role and (not quiz.course.is_published or not quiz.is_published):
        raise Http404
    if not quiz.questions.exists():
        messages.error(request, _("Ce quiz ne contient pas encore de questions."))
        return redirect("catalog:course", pk=quiz.course_id)
    attempt = (
        QuizAttempt.objects.filter(user=request.user, quiz=quiz, submitted_at__isnull=True, mode=QuizAttempt.Mode.FULL)
        .order_by("-started_at").first()
    ) or services.start_attempt(request.user, quiz)
    return redirect("learning:take", pk=attempt.pk)


@login_required
@require_POST
def retry_mistakes(request, pk):
    """« Refaire uniquement mes erreurs » : nouvelle tentative d'entraînement sur les questions manquées."""
    source = get_object_or_404(QuizAttempt.objects.select_related("quiz"), pk=pk, user=request.user, submitted_at__isnull=False)
    attempt = services.start_attempt(request.user, source.quiz, mode=QuizAttempt.Mode.MISTAKES, source=source)
    if not attempt.question_ids():
        attempt.delete()
        messages.info(request, _("Aucune erreur à revoir : toutes vos réponses étaient justes !"))
        return redirect("learning:result", pk=source.pk)
    return redirect("learning:take", pk=attempt.pk)


def _expired(attempt):
    return attempt.deadline is not None and timezone.now() > attempt.deadline + timedelta(seconds=5)


@login_required
def take(request, pk):
    """Passage d'un quiz : une question par page, réponse enregistrée dès le clic."""
    attempt = get_object_or_404(
        QuizAttempt.objects.select_related("quiz__course__subject__domain__branch"), pk=pk, user=request.user
    )
    if attempt.is_submitted:
        return redirect("learning:result", pk=pk)
    questions = services.attempt_questions(attempt)
    total = len(questions)
    if total == 0:
        attempt.delete()
        return redirect("catalog:course", pk=attempt.quiz.course_id)

    def clamp(raw, default=1):
        try:
            return max(1, min(total, int(raw)))
        except (TypeError, ValueError):
            return default

    if request.method == "POST":
        index = clamp(request.POST.get("current"))
        question = questions[index - 1]
        expired = _expired(attempt)
        if not expired:
            if "clear" in request.POST:
                AttemptAnswer.objects.filter(attempt=attempt, question=question).delete()
            else:
                raw = request.POST.get("choice", "")
                if raw.isdigit():
                    choice = Choice.objects.filter(pk=int(raw), question=question).first()
                    if choice:
                        AttemptAnswer.objects.update_or_create(attempt=attempt, question=question, defaults={"choice": choice})
        if request.POST.get("autosave"):
            answered = attempt.answers.filter(choice__isnull=False).count()
            return JsonResponse({
                "ok": not expired, "answered": answered, "remaining": total - answered,
                "percent": round(answered * 100 / total),
            })
        if "submit" in request.POST or expired:
            services.grade_attempt(attempt)
            if expired or request.POST.get("timeout"):
                messages.info(request, _("Temps écoulé : vos réponses ont été soumises automatiquement."))
            return redirect("learning:result", pk=pk)
        target = clamp(request.POST.get("goto"), default=index)
        return redirect(f"{reverse('learning:take', args=[pk])}?q={target}")

    if _expired(attempt):
        services.grade_attempt(attempt)
        messages.info(request, _("Temps écoulé : vos réponses ont été soumises automatiquement."))
        return redirect("learning:result", pk=pk)
    index = clamp(request.GET.get("q"))
    question = questions[index - 1]
    answers = {a.question_id: a.choice_id for a in attempt.answers.all() if a.choice_id}
    navigation = [
        {"n": i, "state": "current" if i == index else ("answered" if q.id in answers else "blank")}
        for i, q in enumerate(questions, start=1)
    ]
    return render(
        request,
        "learning/quiz.html",
        {
            "nav": "courses",
            "attempt": attempt,
            "course": attempt.quiz.course,
            "quiz": attempt.quiz,
            "question": question,
            "index": index,
            "total": total,
            "selected": answers.get(question.id),
            "answered_count": len(answers),
            "answered_percent": round(len(answers) * 100 / total),
            "navigation": navigation,
            "unanswered_count": total - len(answers),
        },
    )


@login_required
def result(request, pk):
    """Résultat et correction."""
    qs = QuizAttempt.objects.select_related("quiz__course__subject__domain", "user")
    attempt = get_object_or_404(qs, pk=pk) if request.user.is_admin_role else get_object_or_404(qs, pk=pk, user=request.user)
    if not attempt.is_submitted:
        return redirect("learning:take", pk=pk)
    quiz = attempt.quiz
    answers = {a.question_id: a for a in attempt.answers.select_related("choice")}
    details, correct, wrong, blank = [], 0, 0, 0
    for n, question in enumerate(services.attempt_questions(attempt), start=1):
        if question.id not in answers:
            continue  # question ajoutée après la tentative
        answer = answers.get(question.id)
        given = answer.choice if answer and answer.choice_id else None
        right = next((c for c in question.choices.all() if c.is_correct), None)
        if given is None:
            status, blank = "blank", blank + 1
        elif given.is_correct:
            status, correct = "correct", correct + 1
        else:
            status, wrong = "wrong", wrong + 1
        details.append({"n": n, "question": question, "given": given, "right": right, "status": status})
    # Les erreurs d'abord, puis les bonnes réponses (masquées au-delà des 4 premiers éléments).
    details.sort(key=lambda d: (d["status"] == "correct", d["n"]))
    total_points = services.attempt_total_points(attempt)
    pct_value = services.percent(attempt.score, total_points)
    threshold = quiz.course.subject.domain.certification_threshold
    name = attempt.user.first_name
    if pct_value >= threshold:
        headline, message = _("Bravo, %(name)s.") % {"name": name}, _("Ce niveau est maîtrisé. Prêt pour le suivant ?")
    elif pct_value >= 50:
        headline, message = _("Bon travail, %(name)s.") % {"name": name}, _("Chaque erreur vous rapproche de la compréhension.")
    else:
        headline, message = _("Continuez vos efforts, %(name)s.") % {"name": name}, _("Relisez le cours puis retentez : c’est ainsi qu’on progresse.")
    next_level = None
    for candidate in services.visible_quizzes(quiz.course, request.user):
        if services.LEVEL_ORDER[candidate.difficulty] > services.LEVEL_ORDER[quiz.difficulty]:
            if next_level is None or services.LEVEL_ORDER[candidate.difficulty] < services.LEVEL_ORDER[next_level.difficulty]:
                next_level = candidate
    new_cert = None
    if not attempt.is_practice:
        new_cert = Certification.objects.filter(
            user=attempt.user, domain=quiz.course.subject.domain,
            issued_at__gte=attempt.submitted_at - timedelta(seconds=2),
            issued_at__lte=attempt.submitted_at + timedelta(seconds=30),
        ).first()
    return render(
        request,
        "learning/result.html",
        {
            "nav": "courses",
            "attempt": attempt,
            "quiz": quiz,
            "course": quiz.course,
            "details": details,
            "correct": correct,
            "wrong": wrong,
            "blank": blank,
            "total_points": total_points,
            "percent": pct_value,
            "headline": headline,
            "message": message,
            "next_level": next_level,
            "new_certification": new_cert,
            "visible_count": 4,
        },
    )


# --- Progression et certifications ------------------------------------------------------
def _f(v):
    """Nombre pour attribut SVG (point décimal, quelle que soit la langue)."""
    return f"{v:.1f}"


def _chart_points(values, width=560, height=200, pad_x=36, pad_y=18):
    """Coordonnées SVG d'une courbe de pourcentages (None = semaine sans tentative)."""
    n = len(values)
    step = (width - pad_x - 12) / max(1, n - 1)
    pts, drawn = [], []
    for i, v in enumerate(values):
        x = pad_x + i * step
        p = {"x": _f(x), "y": None, "label": _("S%(n)s") % {"n": i + 1}}
        if v is not None:
            y = pad_y + (height - 2 * pad_y) * (1 - float(v) / 100)
            p.update(y=_f(y), v=v)
            drawn.append((x, y))
        pts.append(p)
    path = " ".join(("M" if i == 0 else "L") + f"{_f(x)},{_f(y)}" for i, (x, y) in enumerate(drawn))
    area = (path + f" L{_f(drawn[-1][0])},{_f(height - pad_y)} L{_f(drawn[0][0])},{_f(height - pad_y)} Z") if len(drawn) > 1 else ""
    grid = []
    for g in (100, 75, 50, 25):
        y = pad_y + (height - 2 * pad_y) * (1 - g / 100)
        grid.append({"y": _f(y), "ty": _f(y + 4), "label": f"{g} %"})
    return {"points": pts, "path": path, "area": area, "grid": grid, "width": width, "height": height,
            "vb": f"0 0 {width} {height + 10}", "x0": pad_x, "base": _f(height - pad_y + 14)}


@login_required
def progress(request):
    """Ma progression : indicateurs, courbe hebdomadaire, domaines, historique par cours."""
    user = request.user
    progress_rows = list(
        user.progress.filter(attempts_count__gt=0).select_related("course__subject__domain").order_by("-last_attempt_at")
    )
    attempts = list(services.submitted_attempts(user))
    count, average = services.attempts_stats(attempts)
    weekly = services.weekly_scores(attempts)
    drawn = [v for v in weekly if v is not None]
    delta = (drawn[-1] - drawn[0]) if len(drawn) > 1 else None
    domain_ids = {p.course.subject.domain_id for p in progress_rows}
    statuses = [services.domain_status(user, d) for d in Domain.objects.filter(id__in=domain_ids).order_by("name")]
    return render(
        request,
        "learning/progress.html",
        {
            "nav": "progress",
            "rows": progress_rows,
            "courses_tried": len(progress_rows),
            "attempts_count": count,
            "average": average,
            "certifications_count": user.certifications.count(),
            "statuses": statuses,
            "chart": _chart_points(weekly),
            "delta": delta,
            "threshold": settings.DEFAULT_CERTIFICATION_THRESHOLD,
        },
    )


def _linkedin_url(request, cert):
    issued = timezone.localtime(cert.issued_at)
    params = {
        "startTask": "CERTIFICATION_NAME",
        "name": f"{settings.SITE_NAME} – {cert.domain.name}",
        "organizationName": settings.SITE_NAME,
        "issueYear": issued.year,
        "issueMonth": issued.month,
        "certUrl": f"{settings.SITE_URL}{reverse('learning:verify', args=[cert.certificate_code])}",
        "certId": cert.certificate_code,
    }
    return "https://www.linkedin.com/profile/add?" + urlencode(params)


@login_required
def certifications(request):
    user = request.user
    obtained = list(user.certifications.select_related("domain__branch"))
    for cert in obtained:
        cert.linkedin = _linkedin_url(request, cert)
        cert.verify_url = f"{settings.SITE_URL}{reverse('learning:verify', args=[cert.certificate_code])}"
        cert.qr = qr_svg(cert.verify_url)
    obtained_ids = {c.domain_id for c in obtained}
    others = []
    for domain in Domain.objects.select_related("branch").order_by("branch__name", "name"):
        if domain.id in obtained_ids:
            continue
        status = services.domain_status(user, domain)
        if status.courses_total:
            others.append(status)
    others.sort(key=lambda s: (not s.started, s.domain.name))
    return render(request, "learning/certifications.html", {"nav": "certifications", "obtained": obtained, "others": others})


@login_required
def certificate_download(request, pk):
    qs = Certification.objects.select_related("user", "domain")
    cert = get_object_or_404(qs, pk=pk) if request.user.is_admin_role else get_object_or_404(qs, pk=pk, user=request.user)
    response = HttpResponse(build_certificate_pdf(cert), content_type="application/pdf")
    disposition = "inline" if request.GET.get("voir") == "1" else "attachment"
    response["Content-Disposition"] = f'{disposition}; filename="certificat-{slugify(cert.domain.name)}.pdf"'
    return response


def verify(request, code):
    """Vérification publique d'un certificat à partir de son code (cible du QR code)."""
    cert = Certification.objects.select_related("user", "domain").filter(certificate_code=code.upper()).first()
    return render(request, "learning/verify.html", {"cert": cert, "code": code})
