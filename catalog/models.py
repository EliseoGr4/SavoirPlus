import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


def _upload(folder, instance):
    base = slugify(instance.title)[:60] or "cours"
    return f"courses/{folder}/{uuid.uuid4().hex[:10]}_{base}.pdf"


def subject_image_path(instance, filename):
    ext = (filename.rsplit(".", 1)[-1] if "." in filename else "jpg").lower()[:5]
    return f"subjects/{uuid.uuid4().hex[:10]}_{slugify(instance.name)[:40] or 'matiere'}.{ext}"


def course_pdf_path(instance, filename):
    return _upload("cours", instance)


def summary_pdf_path(instance, filename):
    return _upload("resumes", instance)


class Branch(models.Model):
    """Branche (ex. Informatique, Sciences, Gestion)."""

    name = models.CharField("nom", max_length=100, unique=True)
    description = models.TextField("description", blank=True)

    class Meta:
        db_table = "branch"
        verbose_name = "branche"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Domain(models.Model):
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name="domains", verbose_name="branche")
    name = models.CharField("nom", max_length=150)
    description = models.TextField("description", blank=True)
    certification_threshold = models.DecimalField(
        "seuil de certification (%)",
        max_digits=5,
        decimal_places=2,
        default=70,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Moyenne minimale (en %) pour obtenir la certification du domaine. Valeur provisoire.",
    )

    class Meta:
        db_table = "domain"
        verbose_name = "domaine"
        ordering = ["branch__name", "name"]
        constraints = [models.UniqueConstraint(fields=["branch", "name"], name="uq_domain_branch_name")]

    def __str__(self):
        return self.name


class Subject(models.Model):
    domain = models.ForeignKey(Domain, on_delete=models.PROTECT, related_name="subjects", verbose_name="domaine")
    name = models.CharField("nom", max_length=150)
    description = models.TextField("description", blank=True)
    # Vignette : fichier déposé (prioritaire) ou adresse d'une image en ligne.
    image = models.ImageField("image (fichier)", upload_to=subject_image_path, max_length=255, blank=True)
    image_url = models.URLField("image (adresse en ligne)", max_length=500, blank=True)

    class Meta:
        db_table = "subject"
        verbose_name = "matière"
        verbose_name_plural = "matières"
        ordering = ["domain__name", "name"]
        constraints = [models.UniqueConstraint(fields=["domain", "name"], name="uq_subject_domain_name")]

    def __str__(self):
        return self.name


class Course(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", _("Brouillon")
        PUBLISHED = "published", _("Publié")
        ARCHIVED = "archived", _("Archivé")

    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="courses", verbose_name="matière")
    title = models.CharField("titre", max_length=200)
    description = models.TextField("description", blank=True)
    course_pdf = models.FileField("fichier du cours (PDF)", upload_to=course_pdf_path, max_length=255)
    summary_pdf = models.FileField("fichier du résumé (PDF)", upload_to=summary_pdf_path, max_length=255, blank=True)
    status = models.CharField("statut", max_length=20, choices=Status.choices, default=Status.DRAFT)
    published_at = models.DateTimeField("publié le", null=True, blank=True)
    page_count = models.PositiveIntegerField("nombre de pages du PDF", default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="courses_created",
        db_column="created_by",
        verbose_name="créé par",
    )
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    updated_at = models.DateTimeField("mis à jour le", auto_now=True)

    class Meta:
        db_table = "course"
        verbose_name = "cours"
        verbose_name_plural = "cours"
        ordering = ["subject__name", "published_at", "title"]

    def __str__(self):
        return self.title

    @property
    def is_archived(self):
        return self.status == self.Status.ARCHIVED

    @property
    def is_published(self):
        return self.status == self.Status.PUBLISHED

    def save(self, *args, **kwargs):
        # La date de publication est posée à la première publication.
        if self.is_published and self.published_at is None:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)


def pdf_page_count(field):
    """Nombre de pages d'un PDF stocké (0 si illisible)."""
    try:
        from pypdf import PdfReader

        with field.open("rb") as handle:
            return len(PdfReader(handle).pages)
    except Exception:  # fichier absent ou corrompu
        return 0
