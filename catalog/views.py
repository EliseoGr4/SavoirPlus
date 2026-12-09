from collections import defaultdict

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from assistant import services as assistant_services
from assistant.views import EXAMPLES
from learning import services
from learning.models import CourseReading, CourseReview, Progress, QuizAttempt

from .models import Branch, Course, Subject


def _visible_courses(user):
    qs = Course.objects.select_related("subject__domain__branch", "created_by")
    if user.is_authenticated and user.is_admin_role:
        return qs
    return qs.filter(status=Course.Status.PUBLISHED)


def _catalog_context(request, user=None):
    """Données communes à l'Explorer (apprenant) et au catalogue public."""
    branches = list(
        Branch.objects.filter(domains__subjects__isnull=False)
        .annotate(n=Count("domains__subjects__courses", filter=Q(domains__subjects__courses__status=Course.Status.PUBLISHED), distinct=True))
        .order_by("-n", "name")
    )
    try:
        branch_id = int(request.GET.get("branche", ""))
    except ValueError:
        branch_id = None
    if branch_id not in {b.id for b in branches}:  # absente, invalide ou supprimée : première branche
        branch_id = branches[0].id if branches else None
    published = Course.objects.filter(status=Course.Status.PUBLISHED)
    totals, valid, tried = defaultdict(int), defaultdict(int), defaultdict(int)
    validated = services.validated_course_ids(user) if user else set()
    attempted = set(Progress.objects.filter(user=user, attempts_count__gt=0).values_list("course_id", flat=True)) if user else set()
    for course_id, subject_id in published.values_list("id", "subject_id"):
        totals[subject_id] += 1
        if course_id in validated:
            valid[subject_id] += 1
        if course_id in attempted:
            tried[subject_id] += 1

    subjects = list(Subject.objects.select_related("domain__branch").filter(domain__branch_id=branch_id).order_by("domain__name", "name"))
    try:
        subject_id = int(request.GET.get("matiere", ""))
    except ValueError:
        subject_id = next((s.id for s in subjects if totals.get(s.id)), subjects[0].id if subjects else None)
    groups = {}
    selected = None
    for s in subjects:
        group = groups.setdefault(s.domain_id, {"domain": s.domain, "subjects": []})
        total = totals.get(s.id, 0)
        item = {
            "subject": s,
            "total": total,
            "percent": round(valid.get(s.id, 0) * 100 / total) if total else 0,
            "tried": tried.get(s.id, 0),
        }
        group["subjects"].append(item)
        if s.id == subject_id:
            selected = s
    if selected is None and subject_id:
        selected = Subject.objects.select_related("domain__branch").filter(pk=subject_id).first()
        if selected and selected.domain.branch_id != branch_id:
            branch_id = selected.domain.branch_id
    return {"branches": branches, "branch_id": branch_id, "groups": list(groups.values()), "selected": selected}


def _course_rows(courses, user=None):
    """Lignes de cours avec niveaux disponibles et meilleur score de l'apprenant."""
    courses = list(courses)
    levels = defaultdict(list)
    for course in courses:
        for quiz in services.visible_quizzes(course, user if (user and user.is_authenticated) else None):
            levels[course.id].append(quiz)
    progress = {}
    readings = {}
    if user and user.is_authenticated:
        progress = {p.course_id: p for p in Progress.objects.filter(user=user, course__in=courses)}
        readings = {r.course_id: r for r in CourseReading.objects.filter(user=user, course__in=courses)}
    ratings = {
        row["course"]: row
        for row in CourseReview.objects.filter(course__in=courses).values("course").annotate(avg=Avg("rating"), n=Count("id"))
    }
    rows = []
    for course in courses:
        quizzes = sorted(levels.get(course.id, []), key=lambda q: services.LEVEL_ORDER[q.difficulty])
        best = None
        if course.id in progress and user:
            best_attempt = (
                QuizAttempt.objects.filter(user=user, quiz__course=course, submitted_at__isnull=False, mode="full")
                .select_related("quiz").order_by("-score").first()
            )
            if best_attempt:
                best = {"score": best_attempt.score, "total": services.quiz_total_points(best_attempt.quiz_id)}
        rows.append({
            "course": course,
            "quizzes": quizzes,
            "progress": progress.get(course.id),
            "reading": readings.get(course.id),
            "best": best,
            "rating": ratings.get(course.id),
        })
    return rows


@login_required
def browse(request):
    """Explorer v2 : branches, domaines, matières ; la matière choisie affiche ses cours."""
    ctx = _catalog_context(request, request.user)
    rows = []
    if ctx["selected"]:
        rows = _course_rows(
            Course.objects.filter(subject=ctx["selected"], status=Course.Status.PUBLISHED).order_by("published_at", "title"),
            request.user,
        )
    ctx.update(nav="explore", rows=rows)
    return render(request, "catalog/browse.html", ctx)


def public_catalog(request):
    """Catalogue consultable sans compte (la lecture des cours demande une connexion)."""
    ctx = _catalog_context(request, request.user if request.user.is_authenticated else None)
    rows = []
    if ctx["selected"]:
        rows = _course_rows(
            Course.objects.filter(subject=ctx["selected"], status=Course.Status.PUBLISHED).order_by("published_at", "title"),
            request.user,
        )
    ctx.update(rows=rows)
    return render(request, "catalog/public.html", ctx)


@login_required
def subject_courses(request, pk):
    """Ancienne adresse d'une matière : redirige vers l'Explorer avec la matière sélectionnée."""
    subject = get_object_or_404(Subject.objects.select_related("domain"), pk=pk)
    return redirect(f"{reverse('catalog:browse')}?branche={subject.domain.branch_id}&matiere={subject.id}")


@login_required
def search(request):
    q = request.GET.get("q", "").strip()
    courses, subjects = [], []
    if q:
        courses = _course_rows(
            _visible_courses(request.user).filter(status=Course.Status.PUBLISHED)
            .filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(subject__name__icontains=q))
            .order_by("title")[:30],
            request.user,
        )
        subjects = list(Subject.objects.select_related("domain").filter(Q(name__icontains=q) | Q(description__icontains=q))[:12])
    return render(request, "catalog/search.html", {"nav": "explore", "q": q, "search_q": q, "rows": courses, "subjects": subjects})


@login_required
def course_detail(request, pk):
    """Détail d'un cours : aperçu, lecteur PDF avec suivi « % lu », résumé, niveaux, avis, assistant."""
    course = get_object_or_404(_visible_courses(request.user), pk=pk)
    levels = []
    quizzes = {q.difficulty: q for q in services.visible_quizzes(course, request.user)}
    for difficulty in services.LEVELS:
        quiz = quizzes.get(difficulty.value)
        item = {"difficulty": difficulty, "quiz": quiz}
        if quiz:
            attempts = list(QuizAttempt.objects.filter(user=request.user, quiz=quiz, submitted_at__isnull=False, mode="full"))
            best = max(attempts, key=lambda a: a.score or 0, default=None)
            total = (
                services.attempt_total_points(best)
                if best
                else (
                    services.quiz_total_points(quiz.id)
                    if quiz.n <= quiz.target_question_count
                    else sum(quiz.questions.values_list("points", flat=True)[: quiz.target_question_count], services.ZERO)
                )
            )
            item.update(
                total=total,
                question_count=min(quiz.n, quiz.target_question_count),
                best=best,
                attempts=len(attempts),
                unfinished=QuizAttempt.objects.filter(user=request.user, quiz=quiz, submitted_at__isnull=True).exists(),
            )
        levels.append(item)
    reading = CourseReading.objects.filter(user=request.user, course=course).first()
    reviews = list(course.reviews.select_related("user")[:20])
    my_review = next((r for r in reviews if r.user_id == request.user.id), None) or course.reviews.filter(user=request.user).first()
    agg = course.reviews.aggregate(avg=Avg("rating"), n=Count("id"))
    tab = request.GET.get("onglet", "cours" if reading else "apercu")
    return render(
        request,
        "catalog/course.html",
        {
            "nav": "courses",
            "course": course,
            "levels": levels,
            "tab": tab,
            "reading": reading,
            "start_page": request.GET.get("page") or (reading.last_page if reading else 1),
            "reviews": reviews,
            "my_review": my_review,
            "rating": agg,
            "can_review": request.user.role == "learner",
            # Tiroir de l'assistant
            "provider": assistant_services.provider_name(),
            "quota_left": assistant_services.quota_left(request.user),
            "examples": [_(e) for e in EXAMPLES[:3]],
        },
    )


@login_required
def course_file(request, pk, kind):
    """Sert le PDF d'un cours ou d'un résumé (publié uniquement, sauf administrateur)."""
    course = get_object_or_404(_visible_courses(request.user), pk=pk)
    field = {"cours": course.course_pdf, "resume": course.summary_pdf}.get(kind)
    if field is None or not field.name:
        raise Http404(_("Fichier introuvable."))
    try:
        handle = field.open("rb")
    except FileNotFoundError:
        raise Http404(_("Fichier introuvable sur le serveur."))
    suffix = "" if kind == "cours" else "-resume"
    response = FileResponse(
        handle,
        as_attachment=request.GET.get("telecharger") == "1",
        filename=f"{slugify(course.title) or 'cours'}{suffix}.pdf",
        content_type="application/pdf",
    )
    response["Cache-Control"] = "private, max-age=0"
    return response


@login_required
@require_POST
def record_reading(request, pk):
    """Reçoit les pages vues par le lecteur PDF et renvoie le « % lu »."""
    course = get_object_or_404(_visible_courses(request.user), pk=pk)
    pages = [p for p in request.POST.get("pages", "").split(",") if p.strip()]
    try:
        count = int(request.POST.get("count", 0)) or None
    except ValueError:
        count = None
    reading = services.record_reading(request.user, course, pages, request.POST.get("last"), count)
    return JsonResponse({"ok": True, "percent": reading.percent, "completed": reading.is_completed})


@login_required
@require_POST
def review(request, pk):
    course = get_object_or_404(_visible_courses(request.user).filter(status=Course.Status.PUBLISHED), pk=pk)
    if request.user.role != "learner":
        raise Http404
    if request.POST.get("delete"):
        CourseReview.objects.filter(user=request.user, course=course).delete()
        messages.success(request, _("Votre avis a été supprimé."))
    else:
        try:
            rating = int(request.POST.get("rating", 0))
        except ValueError:
            rating = 0
        if not 1 <= rating <= 5:
            messages.error(request, _("Choisissez une note de 1 à 5 étoiles."))
        else:
            CourseReview.objects.update_or_create(
                user=request.user, course=course,
                defaults={"rating": rating, "comment": request.POST.get("comment", "").strip()[:1500]},
            )
            messages.success(request, _("Merci pour votre avis !"))
    return redirect(f"{reverse('catalog:course', args=[course.pk])}?onglet=avis#avis")
