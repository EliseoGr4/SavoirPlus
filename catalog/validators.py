from django import forms
from django.conf import settings


def validate_pdf_upload(upload):
    """Contrôle un fichier PDF fraîchement téléversé (extension, taille, signature)."""
    if not upload.name.lower().endswith(".pdf"):
        raise forms.ValidationError("Le fichier doit être au format PDF.")
    limit = settings.MAX_PDF_SIZE_MB * 1024 * 1024
    if upload.size > limit:
        raise forms.ValidationError(f"Le fichier dépasse la taille maximale de {settings.MAX_PDF_SIZE_MB} Mo.")
    head = upload.read(5)
    upload.seek(0)
    if head != b"%PDF-":
        raise forms.ValidationError("Le contenu du fichier n’est pas un PDF valide.")
    return upload
