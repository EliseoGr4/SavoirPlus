"""Certificat de réussite (PDF, reportlab) aux couleurs de la charte v2, avec QR code de vérification."""
import io

from django.conf import settings
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.formats import date_format
from django.utils.translation import gettext as _
from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas

INK = HexColor("#153D3A")
TEAL = HexColor("#087F72")
ORANGE = HexColor("#F3AB45")
GREY = HexColor("#5D726D")
BG = HexColor("#F4F7F5")
LINE = HexColor("#DBE5DF")

def _fonts():
    """Polices standard PDF (identiques sur tous les serveurs, accents français inclus)."""
    return "Helvetica", "Helvetica-Bold", "Times-Roman"


def _qr_drawing(text, size):
    widget = QrCodeWidget(text)
    widget.barFillColor = INK
    x1, y1, x2, y2 = widget.getBounds()
    drawing = Drawing(size, size, transform=[size / (x2 - x1), 0, 0, size / (y2 - y1), 0, 0])
    drawing.add(widget)
    return drawing


def qr_svg(text, size=96):
    """QR code en SVG (aperçu web du certificat)."""
    svg = renderSVG.drawToString(_qr_drawing(text, size))
    return svg[svg.find("<svg"):]


def build_certificate_pdf(cert):
    regular, bold, serif = _fonts()
    verify_url = f"{settings.SITE_URL}{reverse('learning:verify', args=[cert.certificate_code])}"
    buffer = io.BytesIO()
    width, height = landscape(A4)
    pdf = canvas.Canvas(buffer, pagesize=(width, height))
    with translation.override(cert.user.language or settings.LANGUAGE_CODE):
        pdf.setTitle(f"{_('Certificat')} {settings.SITE_NAME} – {cert.domain.name}")
        pdf.setFillColor(BG)
        pdf.rect(0, 0, width, height, stroke=0, fill=1)
        pdf.setFillColor(HexColor("#FFFFFF"))
        pdf.setStrokeColor(ORANGE)
        pdf.setLineWidth(2.5)
        pdf.roundRect(28, 28, width - 56, height - 56, 18, stroke=1, fill=1)
        pdf.setFillColor(INK)

        cx = width / 2
        pdf.setFillColor(INK)
        pdf.setFont(bold, 30)
        pdf.drawCentredString(cx - 8, height - 105, "savoir")
        pdf.setFillColor(TEAL)
        pdf.drawString(cx + pdfmetrics.stringWidth("savoir", bold, 30) / 2 - 4, height - 105, "+")

        pdf.setFillColor(TEAL)
        pdf.setFont(bold, 12)
        pdf.drawCentredString(cx, height - 142, _("CERTIFICAT DE RÉUSSITE"))

        pdf.setFillColor(INK)
        pdf.setFont(serif, 40)
        pdf.drawCentredString(cx, height - 210, cert.user.full_name)

        pdf.setFillColor(GREY)
        pdf.setFont(regular, 13)
        pdf.drawCentredString(cx, height - 248, _("a validé avec succès le domaine"))

        pdf.setFillColor(TEAL)
        pdf.setFont(serif, 28)
        pdf.drawCentredString(cx, height - 292, cert.domain.name)

        pdf.setStrokeColor(LINE)
        pdf.setLineWidth(1)
        pdf.line(cx - 160, height - 318, cx + 160, height - 318)

        issued = date_format(timezone.localtime(cert.issued_at), "j F Y")
        avg = cert.average_score
        average = f"{avg:.0f}" if avg == avg.to_integral() else f"{avg:.1f}"
        pdf.setFillColor(INK)
        pdf.setFont(regular, 12)
        pdf.drawCentredString(cx, height - 344, _("Moyenne obtenue : %(avg)s %%  ·  Délivré le %(date)s") % {"avg": average, "date": issued})

        # Bas de page : code, QR code, signature
        pdf.setFont(regular, 9)
        pdf.setFillColor(GREY)
        pdf.drawString(70, 104, _("CODE DE VÉRIFICATION"))
        pdf.setFillColor(INK)
        pdf.setFont(bold, 15)
        pdf.drawString(70, 84, cert.certificate_code)
        pdf.setFont(regular, 8.5)
        pdf.setFillColor(GREY)
        pdf.drawString(70, 66, verify_url)
        renderPDF.draw(_qr_drawing(verify_url, 76), pdf, cx - 38, 56)
        pdf.setFont(regular, 8)
        pdf.drawCentredString(cx, 46, _("Scannez pour vérifier"))
        pdf.setFillColor(INK)
        pdf.setFont(serif, 14)
        pdf.drawRightString(width - 70, 84, _("L’équipe Savoir+"))
        pdf.setStrokeColor(ORANGE)
        pdf.setLineWidth(1.5)
        pdf.line(width - 230, 76, width - 70, 76)
        pdf.showPage()
    pdf.save()
    return buffer.getvalue()
