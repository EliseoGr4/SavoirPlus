from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.tokens import default_token_generator
from django.core.paginator import Paginator
from django.db.models import Count, ProtectedError, Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from accounts.decorators import admin_required
from accounts.models import User
from activity import services as activity
from activity.models import ActivityLog, Notification
from catalog.models import Branch, Course, Domain, Subject
from learning import services as learning
from learning.models import Certification, CourseReading, Progress, Question, QuestionImport, Quiz, QuizAttempt
from learning.views import _chart_points

from . import importer, stats
from .forms import TAXONOMY, CourseForm, ImportForm, InviteForm, QuestionForm, QuizForm, UserEditForm, default_threshold


def _page(request, queryset, per_page=15):
    page = Paginator(queryset, per_page).get_page(request.GET.get("page"))
    page.elided = page.paginator.get_elided_page_range(page.number, on_each_side=1, on_ends=1)
    params = request.GET.copy()
    params.pop("page", None)
    return page, params.urlencode()


def _course_impact(course):
    return {
        "quizzes": course.quizzes.count(),
        "questions": Question.objects.filter(quiz__course=course).count(),
        "attempts": QuizAttempt.objects.filter(quiz__course=course).count(),
        "learners": QuizAttempt.objects.filter(quiz__course=course).values("user").distinct().count(),
    }


def _announce_course(course, actor):
    """Journal + notification des apprenants à la première publication d'un cours."""
    activity.log(actor, ActivityLog.Kind.COURSE_PUBLISHED, course.title, actor.full_name)
    learners = User.objects.filter(role=User.Role.LEARNER, is_active=True, notify_new_courses=True)
    url = reverse("catalog:course", args=[course.pk])
    for learner in learners:
        with translation.override(learner.language or settings.LANGUAGE_CODE):
            activity.notify(
                learner, Notification.Kind.NEW_COURSE,
                _("Nouveau cours : %(title)s") % {"title": course.title},
                _("Un nouveau cours est disponible en %(subject)s.") % {"subject": course.subject.name},
                url,
            )


# --- Vue d'ensemble ------------------------------------------------------------------
@admin_required
def dashboard(request):
    now = timezone.now()
    learners = User.objects.filter(role=User.Role.LEARNER)
    subjects_with_courses = Subject.objects.filter(courses__isnull=False).distinct()
    counts = stats.weekly_counts()
    ctx = {
        "section": "dashboard",
        "learners": learners.count(),
        "learners_new": learners.filter(created_at__gte=now - timedelta(days=30)).count(),
        "courses": Course.objects.exclude(status=Course.Status.ARCHIVED).count(),
        "drafts": Course.objects.filter(status=Course.Status.DRAFT).count(),
        "subjects": subjects_with_courses.count(),
        "domains": Domain.objects.filter(subjects__in=subjects_with_courses).distinct().count(),
        "quizzes": Quiz.objects.count(),
        "questions": Question.objects.count(),
        "chart": stats.bar_chart(counts),
        "week_total": sum(counts),
        "activities": ActivityLog.objects.select_related("actor")[:6],
        "drafts_list": Course.objects.filter(status=Course.Status.DRAFT).select_related("subject").order_by("-updated_at")[:4],
    }
    return render(request, "backoffice/dashboard.html", ctx)


@admin_required
def activity_log(request):
    kind = request.GET.get("type", "")
    qs = ActivityLog.objects.select_related("actor")
    if kind in ActivityLog.Kind.values:
        qs = qs.filter(kind=kind)
    page, querystring = _page(request, qs, 25)
    return render(request, "backoffice/activity.html",
                  {"section": "activity", "page": page, "querystring": querystring, "kind": kind, "kinds": ActivityLog.Kind.choices})


@admin_required
def search(request):
    q = request.GET.get("q", "").strip()
    courses = users = []
    if q:
        courses = Course.objects.select_related("subject", "created_by").filter(Q(title__icontains=q) | Q(subject__name__icontains=q))[:20]
        users = User.objects.filter(Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(email__icontains=q))[:20]
    return render(request, "backoffice/search.html", {"section": "", "q": q, "search_q": q, "courses": courses, "users": users})


# --- Catalogue (branches / domaines / matières + cours) --------------------------------
def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


@admin_required
def catalog(request):
    branches = list(Branch.objects.annotate(n=Count("domains")))
    branch = next((b for b in branches if b.id == _int(request.GET.get("branche"))), branches[0] if branches else None)
    domains = list(Domain.objects.filter(branch=branch).annotate(n=Count("subjects"))) if branch else []
    domain = next((d for d in domains if d.id == _int(request.GET.get("domaine"))), domains[0] if domains else None)
    subjects = list(Subject.objects.filter(domain=domain).annotate(n=Count("courses"))) if domain else []
    subject = next((s for s in subjects if s.id == _int(request.GET.get("matiere"))), subjects[0] if subjects else None)
    courses = Course.objects.filter(subject=subject).select_related("created_by", "subject").order_by("published_at", "title") if subject else []
    to_delete = None
    if request.GET.get("supprimer"):
        to_delete = Course.objects.filter(pk=_int(request.GET["supprimer"]), subject=subject).first()
        if to_delete:
            to_delete.impact = _course_impact(to_delete)
    return render(request, "backoffice/catalog.html", {
        "section": "catalog", "branches": branches, "branch": branch, "domains": domains, "domain": domain,
        "subjects": subjects, "subject": subject, "courses": courses, "to_delete": to_delete,
    })


@admin_required
def taxonomy_edit(request, kind, pk=None):
    model, form_class, label = TAXONOMY.get(kind) or (None, None, None)
    if model is None:
        raise Http404
    obj = get_object_or_404(model, pk=pk) if pk else None
    initial = {}
    if not obj:
        for key in ("branch", "domain"):
            if request.GET.get(key, "").isdigit():
                initial[key] = int(request.GET[key])
        if kind == "domaine":
            initial["certification_threshold"] = default_threshold()
    form = form_class(request.POST or None, request.FILES or None, instance=obj, initial=initial)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        activity.log(request.user, ActivityLog.Kind.CATALOG_UPDATED, str(saved), label)
        messages.success(request, _("« %(name)s » a été enregistré.") % {"name": saved})
        params = {"branche": getattr(saved, "branch_id", None) or getattr(getattr(saved, "domain", None), "branch_id", None)}
        if kind == "branche":
            params["branche"] = saved.pk
        elif kind == "domaine":
            params["domaine"] = saved.pk
        else:
            params.update(domaine=saved.domain_id, matiere=saved.pk)
        return redirect(f"{reverse('backoffice:catalog')}?" + "&".join(f"{k}={v}" for k, v in params.items() if v))
    impact = None
    if obj is not None:
        impact = {"branche": lambda: obj.domains.count(), "domaine": lambda: obj.subjects.count(), "matiere": lambda: obj.courses.count()}[kind]()
    return render(request, "backoffice/taxonomy_form.html", {
        "section": "catalog", "form": form, "obj": obj, "kind": kind,
        "title": (_("Modifier %(what)s") if obj else _("Ajouter %(what)s")) % {"what": label},
        "children": impact, "subject_domains": {s.id: s.domain_id for s in Subject.objects.all()},
    })


@admin_required
@require_POST
def taxonomy_delete(request, kind, pk):
    model, _form, label = TAXONOMY.get(kind) or (None, None, None)
    if model is None:
        raise Http404
    obj = get_object_or_404(model, pk=pk)
    try:
        name = str(obj)
        obj.delete()
        activity.log(request.user, ActivityLog.Kind.CATALOG_UPDATED, name, _("suppression"))
        messages.success(request, _("« %(name)s » a été supprimé.") % {"name": name})
    except ProtectedError:
        messages.error(request, _("Suppression impossible : cet élément contient encore des domaines, des matières ou des cours."))
    return redirect("backoffice:catalog")


# --- Cours ------------------------------------------------------------------------------
@admin_required
def courses(request):
    q = request.GET.get("q", "").strip()
    subject = request.GET.get("matiere", "")
    status = request.GET.get("statut", "")
    qs = Course.objects.select_related("subject", "created_by").annotate(n_quiz=Count("quizzes", distinct=True))
    if q:
        qs = qs.filter(title__icontains=q)
    if subject.isdigit():
        qs = qs.filter(subject_id=int(subject))
    if status in Course.Status.values:
        qs = qs.filter(status=status)
    else:
        qs = qs.exclude(status=Course.Status.ARCHIVED)
    page, querystring = _page(request, qs.order_by("-updated_at"))
    return render(request, "backoffice/courses.html", {
        "section": "courses", "page": page, "querystring": querystring, "q": q, "subject": subject,
        "status": status, "subjects": Subject.objects.order_by("name"), "statuses": Course.Status.choices,
    })


@admin_required
def course_edit(request, pk=None):
    course = get_object_or_404(Course.objects.select_related("subject__domain", "created_by"), pk=pk) if pk else None
    initial_subject = Subject.objects.filter(pk=_int(request.GET.get("matiere"))).first() if not course else None
    form = CourseForm(request.POST or None, request.FILES or None, instance=course, initial_subject=initial_subject)
    if request.method == "POST" and form.is_valid():
        announce = form.newly_published
        saved = form.save(user=request.user)
        if announce:
            _announce_course(saved, request.user)
        elif saved.status == Course.Status.DRAFT and (course is None or course.status != Course.Status.DRAFT):
            activity.log(request.user, ActivityLog.Kind.COURSE_DRAFT, saved.title, request.user.full_name)
        messages.success(request, _("Le cours « %(title)s » a été enregistré.") % {"title": saved.title})
        return redirect(f"{reverse('backoffice:catalog')}?branche={saved.subject.domain.branch_id}&domaine={saved.subject.domain_id}&matiere={saved.subject_id}")
    details = None
    if course:
        details = {
            "quizzes": ", ".join(q.get_difficulty_display() for q in sorted(course.quizzes.all(), key=lambda q: learning.LEVEL_ORDER[q.difficulty])),
            "readers": CourseReading.objects.filter(course=course).count(),
            "attempts": QuizAttempt.objects.filter(quiz__course=course, submitted_at__isnull=False).count(),
        }
    return render(request, "backoffice/course_form.html", {
        "section": "courses", "form": form, "course": course, "details": details,
        "error_count": len(form.errors) if form.is_bound else 0,
        "subject_domains": {s.id: s.domain_id for s in Subject.objects.all()},
    })


@admin_required
def course_delete(request, pk):
    course = get_object_or_404(Course.objects.select_related("subject__domain"), pk=pk)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "archive":
            course.status = Course.Status.ARCHIVED
            course.save(update_fields=["status", "updated_at"])
            activity.log(request.user, ActivityLog.Kind.COURSE_ARCHIVED, course.title, request.user.full_name)
            messages.success(request, _("Le cours « %(title)s » a été archivé : il n’est plus visible, ses résultats sont conservés.") % {"title": course.title})
        elif action == "delete":
            title = course.title
            course.delete()
            activity.log(request.user, ActivityLog.Kind.COURSE_DELETED, title, request.user.full_name)
            messages.success(request, _("Le cours « %(title)s » a été supprimé.") % {"title": title})
        return redirect(request.POST.get("next") or "backoffice:courses")
    return render(request, "backoffice/course_delete.html", {"section": "courses", "course": course, "impact": _course_impact(course)})


@admin_required
@require_POST
def course_restore(request, pk):
    course = get_object_or_404(Course, pk=pk, status=Course.Status.ARCHIVED)
    course.status = Course.Status.DRAFT
    course.save(update_fields=["status", "updated_at"])
    messages.success(request, _("Le cours « %(title)s » est revenu en brouillon.") % {"title": course.title})
    return redirect("backoffice:course_edit", pk=course.pk)


# --- Quiz et questions -------------------------------------------------------------------
@admin_required
def quizzes(request):
    q = request.GET.get("q", "").strip()
    qs = Quiz.objects.select_related("course__subject").annotate(
        n_questions=Count("questions", distinct=True), n_attempts=Count("attempts", distinct=True)
    )
    if q:
        qs = qs.filter(Q(course__title__icontains=q) | Q(title__icontains=q) | Q(course__subject__name__icontains=q))
    page, querystring = _page(request, qs.order_by("course__subject__name", "course__title", "difficulty"))
    form = QuizForm(initial={"course": _int(request.GET.get("cours"))} if request.GET.get("cours") else None)
    return render(request, "backoffice/quizzes.html", {"section": "quizzes", "page": page, "querystring": querystring, "form": form, "q": q})


@admin_required
def quiz_edit(request, pk=None):
    quiz = get_object_or_404(Quiz, pk=pk) if pk else None
    form = QuizForm(request.POST or None, instance=quiz)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        activity.log(request.user, ActivityLog.Kind.QUIZ_UPDATED, saved.title, saved.get_status_display())
        messages.success(request, _("Quiz enregistré."))
        n_q = saved.questions.count()
        if saved.is_published and n_q < saved.target_question_count:
            messages.warning(
                request,
                _("Ce quiz %(level)s contient %(n)s question(s) sur les %(target)s recommandées.")
                % {"level": saved.get_difficulty_display().lower(), "n": n_q, "target": saved.target_question_count},
            )
        return redirect("backoffice:quiz", pk=saved.pk)
    if request.method == "POST":
        messages.error(request, _("Le quiz n’a pas pu être enregistré : corrigez les champs signalés."))
    if quiz:
        return quiz_detail(request, quiz.pk, quiz_form=form)
    return render(request, "backoffice/quiz_new.html", {"section": "quizzes", "form": form})


@admin_required
def quiz_detail(request, pk, quiz_form=None, question_form=None, question=None):
    quiz = get_object_or_404(Quiz.objects.select_related("course__subject"), pk=pk)
    questions = list(quiz.questions.prefetch_related("choices"))
    if question is None and request.GET.get("question"):
        question = next((q for q in questions if q.pk == _int(request.GET["question"])), None)
    if question_form is None:
        question_form = QuestionForm(quiz=quiz, instance=question)
    checks = {
        "two_choices": all(q.choices.count() >= 2 for q in questions) if questions else False,
        "one_correct": all(sum(1 for c in q.choices.all() if c.is_correct) == 1 for q in questions) if questions else False,
        "explanations": all(q.explanation for q in questions) if questions else False,
        "target_count": len(questions) >= quiz.target_question_count,
        "unique": True,
    }
    return render(request, "backoffice/quiz_detail.html", {
        "section": "quizzes", "quiz": quiz, "questions": questions, "quiz_form": quiz_form or QuizForm(instance=quiz),
        "question_form": question_form, "question": question, "checks": checks,
        "attempts": quiz.attempts.filter(submitted_at__isnull=False).count(),
    })


@admin_required
def quiz_delete(request, pk):
    quiz = get_object_or_404(Quiz.objects.select_related("course"), pk=pk)
    if request.method == "POST":
        title = quiz.title
        quiz.delete()
        activity.log(request.user, ActivityLog.Kind.QUIZ_UPDATED, title, _("suppression"))
        messages.success(request, _("Quiz supprimé."))
        return redirect("backoffice:quizzes")
    impact = {"questions": quiz.questions.count(), "attempts": quiz.attempts.count()}
    return render(request, "backoffice/confirm_delete.html", {
        "section": "quizzes", "label": _("le quiz « %(title)s »") % {"title": quiz.title}, "impact": impact,
        "cancel": reverse("backoffice:quiz", args=[quiz.pk]),
    })


@admin_required
def question_edit(request, quiz_pk=None, pk=None):
    question = get_object_or_404(Question.objects.select_related("quiz__course"), pk=pk) if pk else None
    quiz = question.quiz if question else get_object_or_404(Quiz, pk=quiz_pk)
    if request.method != "POST":
        url = reverse("backoffice:quiz", args=[quiz.pk])
        return redirect(f"{url}?question={question.pk}#editeur" if question else f"{url}#editeur")
    form = QuestionForm(request.POST, quiz=quiz, instance=question)
    if form.is_valid():
        saved = form.save()
        messages.success(request, _("Question enregistrée."))
        if "add_another" in request.POST:
            return redirect(f"{reverse('backoffice:quiz', args=[quiz.pk])}#editeur")
        return redirect(f"{reverse('backoffice:quiz', args=[quiz.pk])}?question={saved.pk}#editeur")
    return quiz_detail(request, quiz.pk, question_form=form, question=question)


@admin_required
@require_POST
def question_delete(request, pk):
    question = get_object_or_404(Question, pk=pk)
    quiz_id = question.quiz_id
    question.delete()
    messages.success(request, _("Question supprimée."))
    return redirect("backoffice:quiz", pk=quiz_id)


# --- Imports Excel -------------------------------------------------------------------------
@admin_required
def imports(request):
    form = ImportForm(request.POST or None, request.FILES or None, initial={"course": _int(request.GET.get("cours"))})
    report = None
    if request.method == "POST" and form.is_valid():
        try:
            report = importer.run_import(
                form.cleaned_data["file"], form.cleaned_data["course"], form.cleaned_data["difficulty"], request.user
            )
            activity.log(request.user, ActivityLog.Kind.IMPORT, report.record.file_name,
                         _("%(n)s lignes importées") % {"n": report.imported})
        except importer.ImportFileError as exc:
            form.add_error("file", str(exc))
    history = QuestionImport.objects.select_related("course", "imported_by")[:15]
    return render(request, "backoffice/imports.html", {
        "section": "imports", "form": form, "report": report, "history": history, "columns": importer.ALL_COLUMNS,
    })


@admin_required
def import_template(request):
    response = HttpResponse(importer.build_template_xlsx(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="modele_banque_questions.xlsx"'
    return response


@admin_required
def import_report(request, pk):
    record = get_object_or_404(QuestionImport.objects.select_related("course"), pk=pk)
    response = HttpResponse(importer.build_report_csv(record), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="rapport_import_{record.pk}.csv"'
    return response


# --- Utilisateurs ----------------------------------------------------------------------------
def _user_stats(user):
    attempts = list(learning.submitted_attempts(user))
    count, average = learning.attempts_stats(attempts)
    return {
        "courses": Progress.objects.filter(user=user, attempts_count__gt=0).count(),
        "attempts": count,
        "average": average,
        "certifications": Certification.objects.filter(user=user).count(),
        "readings": CourseReading.objects.filter(user=user).count(),
    }


@admin_required
def users(request):
    q = request.GET.get("q", "").strip()
    role = request.GET.get("role", "")
    state = request.GET.get("etat", "")
    qs = User.objects.all()
    if q:
        qs = qs.filter(Q(last_name__icontains=q) | Q(first_name__icontains=q) | Q(email__icontains=q))
    if role in User.Role.values:
        qs = qs.filter(role=role)
    if state == "actif":
        qs = qs.filter(is_active=True)
    elif state == "desactive":
        qs = qs.filter(is_active=False, invited_at__isnull=True)
    elif state == "invite":
        qs = qs.filter(is_active=False, invited_at__isnull=False)
    page, querystring = _page(request, qs.order_by("last_name", "first_name"), 12)
    selected = User.objects.filter(pk=_int(request.GET.get("u"))).first()
    if selected is None and page.object_list:
        selected = page.object_list[0]
    return render(request, "backoffice/users.html", {
        "section": "users", "page": page, "querystring": querystring, "q": q, "role": role, "state": state,
        "roles": User.Role.choices, "selected": selected, "selected_stats": _user_stats(selected) if selected else None,
    })


@admin_required
def user_edit(request, pk):
    target = get_object_or_404(User, pk=pk)
    form = UserEditForm(request.POST or None, instance=target)
    if request.method == "POST":
        if target.pk == request.user.pk:
            messages.error(request, _("Vous ne pouvez pas modifier votre propre rôle ou statut ici : utilisez « Mon profil »."))
            return redirect(f"{reverse('backoffice:users')}?u={target.pk}")
        if form.is_valid():
            saved = form.save()
            activity.log(request.user, ActivityLog.Kind.USER_UPDATED, saved.full_name,
                         f"{saved.get_role_display()} · {_('Actif') if saved.is_active else _('Désactivé')}")
            messages.success(request, _("Le compte de %(name)s a été mis à jour.") % {"name": saved.full_name})
            return redirect(f"{reverse('backoffice:users')}?u={saved.pk}")
    return render(request, "backoffice/user_form.html", {"section": "users", "form": form, "target": target})


@admin_required
@require_POST
def user_toggle(request, pk):
    """Active / désactive un compte (les résultats sont conservés)."""
    target = get_object_or_404(User, pk=pk)
    if target.pk == request.user.pk:
        messages.error(request, _("Vous ne pouvez pas désactiver votre propre compte."))
    else:
        target.set_active(not target.is_active)
        target.save(update_fields=["is_active", "deactivated_at"])
        activity.log(request.user, ActivityLog.Kind.USER_UPDATED, target.full_name, _("Actif") if target.is_active else _("Désactivé"))
        messages.success(request, (_("%(name)s : compte activé.") if target.is_active else _("%(name)s : compte désactivé.")) % {"name": target.full_name})
    return redirect(f"{reverse('backoffice:users')}?u={target.pk}")


def send_invitation(request, target):
    """Envoie l'e-mail d'invitation ; retourne le lien d'activation (affiché si aucun serveur SMTP)."""
    uid = urlsafe_base64_encode(force_bytes(target.pk))
    link = settings.SITE_URL + reverse("accounts:activate", args=[uid, default_token_generator.make_token(target)])
    with translation.override(target.language or settings.LANGUAGE_CODE):
        body = render_to_string("accounts/email/invitation.txt", {"user": target, "inviter": request.user, "link": link})
        sent = activity.send_email(target.email, _("Invitation à rejoindre %(site)s") % {"site": settings.SITE_NAME}, body)
    return link, sent


@admin_required
def user_invite(request):
    form = InviteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        target = form.save(commit=False)
        target.set_unusable_password()
        target.is_active = False
        target.invited_at = timezone.now()
        target.language = translation.get_language()[:2]
        target.save()
        link, sent = send_invitation(request, target)
        activity.log(request.user, ActivityLog.Kind.USER_INVITED, target.full_name, target.email)
        if sent and settings.EMAIL_HOST:
            messages.success(request, _("Invitation envoyée à %(email)s.") % {"email": target.email})
        else:
            messages.warning(request, _("Aucun serveur d’e-mail n’est configuré : transmettez ce lien d’activation à %(email)s : %(link)s") % {"email": target.email, "link": link})
        return redirect(f"{reverse('backoffice:users')}?u={target.pk}")
    return render(request, "backoffice/user_invite.html", {"section": "users", "form": form})


@admin_required
@require_POST
def user_reinvite(request, pk):
    target = get_object_or_404(User, pk=pk, invited_at__isnull=False)
    if target.has_usable_password():
        messages.info(request, _("Ce compte est déjà activé."))
    else:
        link, sent = send_invitation(request, target)
        if sent and settings.EMAIL_HOST:
            messages.success(request, _("Invitation renvoyée à %(email)s.") % {"email": target.email})
        else:
            messages.warning(request, _("Aucun serveur d’e-mail n’est configuré : transmettez ce lien d’activation à %(email)s : %(link)s") % {"email": target.email, "link": link})
    return redirect(f"{reverse('backoffice:users')}?u={target.pk}")


# --- Statistiques et exports -----------------------------------------------------------------------
@admin_required
def statistics(request):
    data = stats.platform_stats()
    rows = sorted(stats.learner_rows(), key=lambda r: (r["attempts"] == 0, -(r["average"] or 0)))
    page, querystring = _page(request, rows, 10)
    return render(request, "backoffice/stats.html", {
        "section": "stats", "s": data, "chart": _chart_points(data["weekly"]), "page": page, "querystring": querystring,
        "certifications": Certification.objects.count(),
        "certifications_by_domain": Certification.objects.values("domain__name").annotate(n=Count("id")).order_by("-n"),
    })


@admin_required
def export(request, kind, fmt):
    if kind == "resultats":
        header, rows = stats.results_table()
        title = _("Résultats")
    elif kind == "apprenants":
        header, rows = stats.learners_table()
        title = _("Apprenants")
    else:
        raise Http404
    stamp = timezone.localtime().strftime("%Y%m%d")
    if fmt == "csv":
        response = HttpResponse(stats.to_csv(header, rows), content_type="text/csv; charset=utf-8")
    elif fmt == "xlsx":
        response = HttpResponse(stats.to_xlsx(header, rows, title),
                                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    else:
        raise Http404
    response["Content-Disposition"] = f'attachment; filename="savoirplus_{kind}_{stamp}.{fmt}"'
    return response
