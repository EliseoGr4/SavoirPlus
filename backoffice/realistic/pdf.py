"""Mise en page des PDF de cours et de résumés (charte Savoir+ : encre #153D3A, principal #087F72, accent #F3AB45)."""
import io
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

INK, TEAL, ACCENT, GREY, SOFT, LINE = (HexColor(c) for c in ("#153D3A", "#087F72", "#F3AB45", "#5D726D", "#E6F0EC", "#DBE5DF"))

S = {
    "kicker": ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=9, textColor=TEAL, leading=12, spaceAfter=6),
    "title": ParagraphStyle("title", fontName="Times-Roman", fontSize=26, textColor=INK, leading=31, spaceAfter=10),
    "lead": ParagraphStyle("lead", fontName="Helvetica", fontSize=12, textColor=GREY, leading=18, spaceAfter=14),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=16, textColor=TEAL, leading=21, spaceBefore=4, spaceAfter=10),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=11.5, textColor=INK, leading=17.5, spaceAfter=9),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=10, textColor=HexColor("#E9F4F1"), leading=14),
    "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=11.5, textColor=INK, leading=17, leftIndent=14, bulletIndent=2, spaceAfter=6),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=9.5, textColor=GREY, leading=13),
}


def _p(text, style):
    return Paragraph(escape(text), S[style])


def _code_block(text):
    table = Table([[Preformatted(text, S["code"])]], colWidths=[160 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), INK), ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10), ("ROUNDEDCORNERS", [6, 6, 6, 6]),
    ]))
    return table


def _box(title, items):
    rows = [[Paragraph(f"<b>{escape(title)}</b>", S["body"])]] + [[Paragraph(escape(i), S["bullet"], bulletText="•")] for i in items]
    table = Table(rows, colWidths=[160 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SOFT), ("LINEBEFORE", (0, 0), (0, -1), 3, ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def _decorate(header):
    def draw(canvas, doc):
        width, height = A4
        canvas.saveState()
        canvas.setFillColor(TEAL)
        canvas.rect(0, height - 6, width, 6, stroke=0, fill=1)
        canvas.setFont("Helvetica-Bold", 10)
        canvas.setFillColor(INK)
        canvas.drawString(20 * mm, height - 15 * mm, "savoir")
        canvas.setFillColor(TEAL)
        canvas.drawString(20 * mm + canvas.stringWidth("savoir", "Helvetica-Bold", 10), height - 15 * mm, "+")
        canvas.setFont("Helvetica", 8.5)
        canvas.setFillColor(GREY)
        canvas.drawRightString(width - 20 * mm, height - 15 * mm, header)
        canvas.setStrokeColor(LINE)
        canvas.line(20 * mm, 15 * mm, width - 20 * mm, 15 * mm)
        canvas.drawString(20 * mm, 10 * mm, "Savoir+ · support de cours")
        canvas.drawRightString(width - 20 * mm, 10 * mm, f"page {doc.page}")
        canvas.restoreState()
    return draw


def _doc(buffer, title, author):
    return SimpleDocTemplate(buffer, pagesize=A4, leftMargin=25 * mm, rightMargin=25 * mm, topMargin=25 * mm,
                             bottomMargin=22 * mm, title=title, author=author, subject="Savoir+")


def course_pdf(course, author_name):
    """PDF du cours : une page d'introduction, puis une page par partie, puis « À retenir »."""
    buffer = io.BytesIO()
    header = f"{course['subject']} · {course['domain']}"
    story = [
        _p(f"{course['branch']} / {course['domain']} / {course['subject']}".upper(), "kicker"),
        _p(course["title"], "title"),
        _p(course["description"], "lead"),
        _box("Au programme", [f"{i}. {h}" for i, (h, _t, _e) in enumerate(course["sections"], start=1)]),
        Spacer(1, 10),
        _p(f"Auteur : {author_name}. Durée de lecture estimée : {8 + 4 * len(course['sections'])} minutes. "
           "Testez-vous ensuite avec les quiz facile, moyen et difficile.", "small"),
    ]
    for i, (heading, text, example) in enumerate(course["sections"], start=1):
        story.append(PageBreak())
        story.append(_p(f"PARTIE {i:02d} / {len(course['sections']):02d}", "kicker"))
        story.append(_p(heading, "h2"))
        for para in text.split("\n\n"):
            story.append(_p(para.strip(), "body"))
        if example:
            story += [Spacer(1, 4), KeepTogether([_p("Exemple", "small"), Spacer(1, 3), _code_block(example)])]
    story += [PageBreak(), _p("SYNTHÈSE", "kicker"), _p("À retenir", "h2"), _box("Les points essentiels", course["summary"])]
    _doc(buffer, course["title"], author_name).build(story, onFirstPage=_decorate(header), onLaterPages=_decorate(header))
    return buffer.getvalue()


def summary_pdf(course, author_name):
    """Résumé d'une page : points essentiels et exemples clés."""
    buffer = io.BytesIO()
    header = f"Résumé · {course['subject']}"
    story = [
        _p("RÉSUMÉ", "kicker"),
        _p(course["title"], "title"),
        _box("À retenir", course["summary"]),
        Spacer(1, 12),
        _p("Plan du cours", "h2"),
    ]
    story += [Paragraph(escape(h), S["bullet"], bulletText=f"{i}.") for i, (h, _t, _e) in enumerate(course["sections"], start=1)]
    examples = [e for _h, _t, e in course["sections"] if e]
    if examples:
        story += [Spacer(1, 8), _p("Exemple clé", "h2"), _code_block(examples[0])]
    _doc(buffer, f"Résumé – {course['title']}", author_name).build(story, onFirstPage=_decorate(header), onLaterPages=_decorate(header))
    return buffer.getvalue()
