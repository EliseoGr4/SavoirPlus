"""Import Excel des banques de questions (format proposé, à valider collectivement).

Colonnes attendues sur la première feuille (ligne 1 = en-têtes) :
    enonce | choix_1 | choix_2 | choix_3 | choix_4 | bonne_reponse | explication | points
Seules enonce, choix_1, choix_2 et bonne_reponse sont obligatoires.
"""
import csv
import io
import json
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.db import transaction
from django.utils.translation import gettext as _
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

from learning.models import Choice, Question, QuestionImport, Quiz

REQUIRED_COLUMNS = ["enonce", "choix_1", "choix_2", "bonne_reponse"]
CHOICE_COLUMNS = ["choix_1", "choix_2", "choix_3", "choix_4"]
ALL_COLUMNS = ["enonce", *CHOICE_COLUMNS, "bonne_reponse", "explication", "points"]


class ImportFileError(Exception):
    """Fichier inutilisable (format, colonnes manquantes…)."""


@dataclass
class ParsedRow:
    line: int
    statement: str
    choices: list
    correct_index: int
    explanation: str
    points: Decimal


@dataclass
class ImportReport:
    rows: list = field(default_factory=list)
    rejected: list = field(default_factory=list)  # [(ligne, motif)]
    imported: int = 0
    record: object = None

    @property
    def rejected_count(self):
        return len(self.rejected)


def _text(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


def parse_workbook(upload):
    """Lit le fichier et retourne un ImportReport (lignes valides + lignes rejetées avec motif)."""
    try:
        workbook = load_workbook(io.BytesIO(upload.read()), read_only=True, data_only=True)
    except Exception as exc:  # fichier corrompu ou non xlsx
        raise ImportFileError(_("Le fichier n’est pas un classeur Excel (.xlsx) valide.")) from exc
    sheet = workbook.worksheets[0]
    rows = sheet.iter_rows(values_only=True)
    header = next(rows, None)
    if not header:
        raise ImportFileError(_("Le fichier est vide."))
    columns = {_text(name).lower(): i for i, name in enumerate(header) if _text(name)}
    missing = [c for c in REQUIRED_COLUMNS if c not in columns]
    if missing:
        raise ImportFileError(_("Colonnes manquantes : %(cols)s.") % {"cols": ", ".join(missing)})

    def cell(row, name):
        i = columns.get(name)
        return _text(row[i]) if i is not None and i < len(row) else ""

    report = ImportReport()
    seen = set()
    for line, row in enumerate(rows, start=2):
        if line - 1 > settings.MAX_IMPORT_ROWS:
            raise ImportFileError(_("Le fichier dépasse %(n)s lignes.") % {"n": settings.MAX_IMPORT_ROWS})
        if all(_text(v) == "" for v in row):
            continue  # ligne vide ignorée
        statement = cell(row, "enonce")
        choices = [cell(row, c) for c in CHOICE_COLUMNS]
        if not statement:
            report.rejected.append((line, _("Énoncé vide.")))
            continue
        if sum(1 for c in choices if c) < 2:
            report.rejected.append((line, _("Moins de deux choix proposés.")))
            continue
        raw_correct = cell(row, "bonne_reponse")
        if not raw_correct:
            report.rejected.append((line, _("Aucune bonne réponse indiquée.")))
            continue
        try:
            correct = int(Decimal(raw_correct.replace(",", ".")))
            assert 1 <= correct <= 4
        except (InvalidOperation, AssertionError, ValueError):
            report.rejected.append((line, _("Numéro de bonne réponse invalide (attendu : 1 à 4).")))
            continue
        if not choices[correct - 1]:
            report.rejected.append((line, _("La bonne réponse désigne un choix vide.")))
            continue
        raw_points = cell(row, "points")
        try:
            points = Decimal(raw_points.replace(",", ".")) if raw_points else Decimal("1")
            assert points > 0
        except (InvalidOperation, AssertionError):
            report.rejected.append((line, _("Valeur de points invalide.")))
            continue
        key = statement.lower()
        if key in seen:
            report.rejected.append((line, _("Question en double dans le fichier.")))
            continue
        seen.add(key)
        report.rows.append(
            ParsedRow(line, statement, choices, correct - 1, cell(row, "explication"), points)
        )
    return report


@transaction.atomic
def run_import(upload, course, difficulty, user):
    """Importe un fichier dans le quiz (cours, niveau) et enregistre l'historique."""
    report = parse_workbook(upload)
    quiz, _created = Quiz.objects.get_or_create(
        course=course,
        difficulty=difficulty,
        defaults={"title": f"{course.title} – {Quiz.Difficulty(difficulty).label}", "status": Quiz.Status.DRAFT},
    )
    existing = {s.lower() for s in quiz.questions.values_list("statement", flat=True)}
    accepted = []
    for row in report.rows:
        if row.statement.lower() in existing:
            report.rejected.append((row.line, _("Question déjà présente dans ce quiz.")))
        else:
            accepted.append(row)
    report.rejected.sort(key=lambda item: item[0])
    record = QuestionImport.objects.create(
        course=course,
        imported_by=user,
        file_name=upload.name[:255],
        rows_imported=len(accepted),
        rows_rejected=len(report.rejected),
        difficulty=difficulty,
        report=json.dumps([[line, str(reason)] for line, reason in report.rejected], ensure_ascii=False),
    )
    report.record = record
    for row in accepted:
        question = Question.objects.create(
            quiz=quiz,
            statement=row.statement,
            explanation=row.explanation,
            points=row.points,
            question_import=record,
        )
        Choice.objects.bulk_create(
            [Choice(question=question, label=label, is_correct=(i == row.correct_index))
             for i, label in enumerate(row.choices) if label]
        )
    report.imported = len(accepted)
    return report


def build_template_xlsx():
    """Modèle .xlsx téléchargeable (en-têtes + exemples + consignes)."""
    wb = Workbook()
    ws = wb.active
    ws.title = "questions"
    ws.append(ALL_COLUMNS)
    ws.append(["Que renvoie type(\"12\") ?", "int", "str", "float", "bool", 2, "Les guillemets créent une chaîne de caractères.", 1])
    ws.append(["Quel opérateur élève à une puissance ?", "^", "**", "//", "%", 2, "En Python, ** est l’opérateur de puissance.", 1])
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="153D3A")
        cell.alignment = Alignment(horizontal="center")
    widths = [46, 18, 18, 18, 18, 15, 46, 8]
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    notes = wb.create_sheet("consignes")
    for line in [
        ["Une ligne par question. La première feuille (« questions ») est lue ; ne renommez pas les colonnes."],
        ["enonce : texte de la question (obligatoire)."],
        ["choix_1 … choix_4 : libellés des choix ; au moins deux sont obligatoires."],
        ["bonne_reponse : numéro (1 à 4) du choix correct (obligatoire, un seul choix correct)."],
        ["explication : texte de correction affiché après le quiz (facultatif)."],
        ["points : valeur de la question (facultatif, 1 par défaut)."],
        ["Les lignes invalides sont rejetées avec leur motif ; les autres sont importées."],
    ]:
        notes.append(line)
    notes.column_dimensions["A"].width = 110
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def rejected_rows(record):
    try:
        return [(int(line), reason) for line, reason in json.loads(record.report or "[]")]
    except (ValueError, TypeError):
        return []


def build_report_csv(record):
    """Rapport des lignes rejetées d'un import (CSV séparé par des points-virgules, ouvrable dans Excel)."""
    buffer = io.StringIO()
    buffer.write("\ufeff")  # BOM : accents corrects dans Excel
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(["fichier", "cours", "ligne", "motif"])
    for line, reason in rejected_rows(record):
        writer.writerow([record.file_name, record.course.title, line, reason])
    return buffer.getvalue().encode("utf-8")
