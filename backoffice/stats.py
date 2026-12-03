"""Indicateurs de l'espace administrateur (définitions D1) et exports CSV / Excel."""
import csv
import io
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone
from django.utils.translation import gettext as _
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from accounts.models import User
from learning import services
from learning.models import Progress, Question, QuizAttempt

ACTIVE_DAYS = 30  # « apprenant actif » : connecté dans les 30 derniers jours


def quiz_totals():
    return {row["quiz_id"]: row["t"] or Decimal(0) for row in Question.objects.values("quiz_id").annotate(t=Sum("points"))}


def scored_attempts(since=None, until=None):
    """[(tentative, pourcentage)] des tentatives soumises comptées (hors révisions des erreurs)."""
    qs = QuizAttempt.objects.filter(submitted_at__isnull=False, mode=QuizAttempt.Mode.FULL).select_related(
        "user", "quiz__course__subject__domain"
    )
    if since:
        qs = qs.filter(submitted_at__gte=since)
    if until:
        qs = qs.filter(submitted_at__lt=until)
    totals = quiz_totals()
    return [(a, services.percent(a.score, totals.get(a.quiz_id))) for a in qs]


def average(values):
    values = list(values)
    return services.q2(sum(values) / len(values)) if values else None


def platform_stats():
    now = timezone.now()
    rows = scored_attempts()
    month_start = now - timedelta(days=30)
    current = [p for a, p in rows if a.submitted_at >= month_start]
    previous = [p for a, p in rows if month_start - timedelta(days=30) <= a.submitted_at < month_start]
    passed = [p for a, p in rows if p >= a.quiz.course.subject.domain.certification_threshold]
    learners = User.objects.filter(role=User.Role.LEARNER)
    avg_all = average(p for _a, p in rows)
    avg_cur, avg_prev = average(current), average(previous)
    # score moyen par niveau
    by_level = defaultdict(list)
    for a, p in rows:
        by_level[a.quiz.difficulty].append(p)
    levels = [{"level": lvl, "average": average(by_level.get(lvl.value, []))} for lvl in services.LEVELS]
    # quiz les plus difficiles (moyenne la plus basse, au moins 1 tentative)
    by_quiz = defaultdict(list)
    for a, p in rows:
        by_quiz[a.quiz].append(p)
    hardest = sorted(
        ({"quiz": q, "average": average(v), "attempts": len(v)} for q, v in by_quiz.items()), key=lambda x: x["average"]
    )[:5]
    weekly = services.weekly_scores([a for a, _p in rows])
    return {
        "success_rate": services.q2(Decimal(len(passed)) * 100 / len(rows)) if rows else None,
        "attempts": len(rows),
        "average": avg_all,
        "average_delta": (avg_cur - avg_prev) if (avg_cur is not None and avg_prev is not None) else None,
        "active": learners.filter(last_login__gte=now - timedelta(days=ACTIVE_DAYS)).count(),
        "learners": learners.count(),
        "levels": levels,
        "hardest": hardest,
        "weekly": weekly,
    }


def learner_rows(queryset=None):
    """Suivi des apprenants : tentatives, score moyen, progression globale."""
    learners = queryset if queryset is not None else User.objects.filter(role=User.Role.LEARNER)
    learners = list(learners.order_by("last_name", "first_name"))
    by_user = defaultdict(list)
    for a, p in scored_attempts():
        by_user[a.user_id].append(p)
    progress = defaultdict(list)
    for user_id, best in Progress.objects.filter(attempts_count__gt=0).values_list("user_id", "best_score"):
        progress[user_id].append(best)
    certs = defaultdict(int)
    from learning.models import Certification

    for user_id in Certification.objects.values_list("user_id", flat=True):
        certs[user_id] += 1
    rows = []
    for u in learners:
        values = by_user.get(u.id, [])
        rows.append({
            "user": u,
            "attempts": len(values),
            "average": average(values),
            "progress": average(progress.get(u.id, [])),
            "courses": len(progress.get(u.id, [])),
            "certifications": certs.get(u.id, 0),
        })
    return rows


def weekly_counts(weeks=7):
    now = timezone.now()
    counts = [0] * weeks
    for submitted in QuizAttempt.objects.filter(
        submitted_at__gte=now - timedelta(days=7 * weeks), mode=QuizAttempt.Mode.FULL
    ).values_list("submitted_at", flat=True):
        age = (now - submitted).days // 7
        if 0 <= age < weeks:
            counts[weeks - 1 - age] += 1
    return counts


def bar_chart(values, width=560, height=220, pad=28):
    f = lambda v: f"{v:.1f}"  # noqa: E731 – point décimal pour le SVG
    top = max(values) if values and max(values) > 0 else 1
    step = (width - pad) / len(values)
    bars = []
    for i, v in enumerate(values):
        h = (height - 2 * pad) * v / top
        y = height - pad - h
        bars.append({
            "x": f(pad + i * step + step * 0.2), "w": f(step * 0.6), "y": f(y), "h": f(h), "ty": f(y - 6),
            "v": v, "label": _("S%(n)s") % {"n": i + 1}, "cx": f(pad + i * step + step * 0.5), "last": i == len(values) - 1,
        })
    grid = []
    for frac in (1, 0.5, 0):
        y = pad + (height - 2 * pad) * (1 - frac)
        grid.append({"y": f(y), "ty": f(y + 4), "label": round(top * frac)})
    return {"bars": bars, "grid": grid, "width": width, "height": height, "vb": f"0 0 {width} {height + 8}", "base": f(height - pad + 16)}


# --- Exports -------------------------------------------------------------------------
def results_table():
    header = [_("Date"), _("Apprenant"), _("E-mail"), _("Domaine"), _("Matière"), _("Cours"), _("Niveau"), _("Score"), _("Total"), _("Pourcentage")]
    totals = quiz_totals()
    rows = []
    for a, p in sorted(scored_attempts(), key=lambda x: x[0].submitted_at, reverse=True):
        course = a.quiz.course
        rows.append([
            timezone.localtime(a.submitted_at).strftime("%Y-%m-%d %H:%M"), a.user.full_name, a.user.email,
            course.subject.domain.name, course.subject.name, course.title, a.quiz.get_difficulty_display(),
            float(a.score or 0), float(totals.get(a.quiz_id, 0)), float(p),
        ])
    return header, rows


def learners_table():
    header = [_("Apprenant"), _("E-mail"), _("Inscrit le"), _("Dernière connexion"), _("Cours tentés"), _("Tentatives"),
              _("Score moyen (%)"), _("Progression globale (%)"), _("Certifications"), _("Statut")]
    rows = []
    for r in learner_rows():
        u = r["user"]
        rows.append([
            u.full_name, u.email, timezone.localtime(u.created_at).strftime("%Y-%m-%d"),
            timezone.localtime(u.last_login).strftime("%Y-%m-%d") if u.last_login else "",
            r["courses"], r["attempts"], float(r["average"]) if r["average"] is not None else "",
            float(r["progress"]) if r["progress"] is not None else "", r["certifications"],
            _("Actif") if u.is_active else _("Désactivé"),
        ])
    return header, rows


def to_csv(header, rows):
    buffer = io.StringIO()
    buffer.write("﻿")
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(header)
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def to_xlsx(header, rows, title):
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]
    ws.append(header)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="153D3A")
    for row in rows:
        ws.append(row)
    for i, col in enumerate(header, start=1):
        width = max([len(str(col))] + [len(str(r[i - 1])) for r in rows[:200]]) + 2
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = min(48, width)
    ws.freeze_panes = "A2"
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
