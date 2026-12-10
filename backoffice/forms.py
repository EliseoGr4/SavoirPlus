from decimal import Decimal

from django import forms
from django.conf import settings
from django.core.files.uploadedfile import UploadedFile
from django.utils.translation import gettext_lazy as _

from accounts.models import User
from catalog.models import Branch, Course, Domain, Subject
from catalog.validators import validate_pdf_upload
from learning.models import Choice, Question, Quiz

REQUIRED = _("Ce champ est obligatoire.")
MAX_IMAGE_MB = 3


class CourseForm(forms.ModelForm):
    domain = forms.ModelChoiceField(
        queryset=Domain.objects.select_related("branch").order_by("branch__name", "name"),
        label=_("Domaine *"),
        empty_label=_("Choisir un domaine"),
        error_messages={"required": REQUIRED},
    )
    remove_summary = forms.BooleanField(label=_("Supprimer le résumé actuel"), required=False)

    field_order = ["title", "domain", "subject", "description", "course_pdf", "summary_pdf", "remove_summary", "status"]

    class Meta:
        model = Course
        fields = ["title", "subject", "description", "course_pdf", "summary_pdf", "status"]
        labels = {
            "title": _("Titre du cours *"),
            "subject": _("Matière *"),
            "description": _("Description"),
            "course_pdf": _("Cours PDF *"),
            "summary_pdf": _("Résumé PDF"),
            "status": _("Statut de publication"),
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": _("Saisissez le titre")}),
            "description": forms.Textarea(attrs={"rows": 3}),
            "course_pdf": forms.FileInput(attrs={"accept": "application/pdf,.pdf"}),
            "summary_pdf": forms.FileInput(attrs={"accept": "application/pdf,.pdf"}),
            "status": forms.RadioSelect,
        }

    def __init__(self, *args, **kwargs):
        initial_subject = kwargs.pop("initial_subject", None)
        super().__init__(*args, **kwargs)
        self.fields["title"].error_messages["required"] = REQUIRED
        self.fields["subject"].error_messages["required"] = REQUIRED
        self.fields["subject"].queryset = Subject.objects.select_related("domain").order_by("domain__name", "name")
        self.fields["subject"].empty_label = _("Choisir une matière")
        self.fields["course_pdf"].error_messages["required"] = _("Ajoutez le PDF du cours.")
        choices = [(Course.Status.DRAFT, Course.Status.DRAFT.label), (Course.Status.PUBLISHED, Course.Status.PUBLISHED.label)]
        if self.instance.pk and self.instance.is_archived:
            choices.append((Course.Status.ARCHIVED, Course.Status.ARCHIVED.label))
        self.fields["status"].choices = choices
        self._old_files = (self.instance.course_pdf.name, self.instance.summary_pdf.name) if self.instance.pk else ("", "")
        self._old_status = self.instance.status if self.instance.pk else None
        if self.instance.pk:
            self.fields["domain"].initial = self.instance.subject.domain_id
        else:
            self.fields["status"].initial = Course.Status.DRAFT
            if initial_subject is not None:
                self.fields["subject"].initial = initial_subject.pk
                self.fields["domain"].initial = initial_subject.domain_id

    def _check_pdf(self, name):
        value = self.cleaned_data.get(name)
        if isinstance(value, UploadedFile):
            validate_pdf_upload(value)
        return value

    def clean_course_pdf(self):
        return self._check_pdf("course_pdf")

    def clean_summary_pdf(self):
        return self._check_pdf("summary_pdf")

    def clean(self):
        cleaned = super().clean()
        domain, subject = cleaned.get("domain"), cleaned.get("subject")
        if domain and subject and subject.domain_id != domain.id:
            self.add_error("subject", _("Cette matière n’appartient pas au domaine choisi."))
        return cleaned

    @property
    def newly_published(self):
        return self.cleaned_data.get("status") == Course.Status.PUBLISHED and self._old_status != Course.Status.PUBLISHED

    def save(self, user=None, commit=True):
        course = super().save(commit=False)
        if self.cleaned_data.get("remove_summary") and not isinstance(self.cleaned_data.get("summary_pdf"), UploadedFile):
            course.summary_pdf = ""
        if user is not None and not course.pk:
            course.created_by = user
        if commit:
            course.save()
            for old, new in zip(self._old_files, (course.course_pdf.name, course.summary_pdf.name)):
                if old and old != new:
                    course.course_pdf.storage.delete(old)
        return course


class BranchForm(forms.ModelForm):
    class Meta:
        model = Branch
        fields = ["name", "description"]
        labels = {"name": _("Nom *"), "description": _("Description")}
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class DomainForm(forms.ModelForm):
    """Le seuil de certification est commun à tous les domaines : le modifier ici l'applique partout."""

    class Meta:
        model = Domain
        fields = ["branch", "name", "description", "certification_threshold"]
        labels = {"branch": _("Branche *"), "name": _("Nom du domaine *"), "description": _("Description"),
                  "certification_threshold": _("Seuil de certification (%)")}
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}
        help_texts = {"certification_threshold": _("Valeur commune à tous les domaines : la modifier ici l’applique à l’ensemble de la plateforme.")}

    def save(self, commit=True):
        domain = super().save(commit=commit)
        if commit:
            Domain.objects.exclude(pk=domain.pk).update(certification_threshold=domain.certification_threshold)
        return domain


class SubjectForm(forms.ModelForm):
    remove_image = forms.BooleanField(label=_("Retirer l’image déposée"), required=False)

    class Meta:
        model = Subject
        fields = ["domain", "name", "description", "image", "image_url"]
        labels = {"domain": _("Domaine *"), "name": _("Nom *"), "description": _("Description"),
                  "image": _("Vignette (fichier image)"), "image_url": _("ou adresse d’une image en ligne")}
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "image": forms.FileInput(attrs={"accept": "image/png,image/jpeg,image/webp"}),
            "image_url": forms.URLInput(attrs={"placeholder": "https://…"}),
        }
        help_texts = {"image": _("JPG, PNG ou WebP, 3 Mo maximum. Le fichier déposé est prioritaire sur l’adresse.")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._old_image = self.instance.image.name if self.instance.pk else ""

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if isinstance(image, UploadedFile) and image.size > MAX_IMAGE_MB * 1024 * 1024:
            raise forms.ValidationError(_("L’image dépasse %(n)s Mo.") % {"n": MAX_IMAGE_MB})
        return image

    def save(self, commit=True):
        subject = super().save(commit=False)
        if self.cleaned_data.get("remove_image") and not isinstance(self.cleaned_data.get("image"), UploadedFile):
            subject.image = ""
        if commit:
            subject.save()
            if self._old_image and self._old_image != subject.image.name:
                subject.image.storage.delete(self._old_image)
        return subject


TAXONOMY = {
    "branche": (Branch, BranchForm, _("une branche")),
    "domaine": (Domain, DomainForm, _("un domaine")),
    "matiere": (Subject, SubjectForm, _("une matière")),
}


class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ["course", "difficulty", "status", "shuffle", "time_limit"]
        labels = {"course": _("Cours cible *"), "difficulty": _("Niveau *"), "status": _("Statut"),
                  "shuffle": _("Ordre aléatoire des questions et des choix"), "time_limit": _("Chronomètre (minutes, facultatif)")}
        help_texts = {
            "difficulty": _("Facile : 5 questions · Moyen : 10 questions · Difficile : 20 questions."),
            "time_limit": _("Laisser vide pour un quiz sans limite de temps."),
            "status": _("Un quiz brouillon est invisible pour les apprenants."),
        }
        widgets = {"time_limit": forms.NumberInput(attrs={"min": 1, "max": 600, "placeholder": "—"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["course"].queryset = Course.objects.select_related("subject").order_by("subject__name", "title")
        self.fields["course"].label_from_instance = lambda c: f"{c.subject.name} › {c.title}"
        if not self.instance.pk:
            self.fields["status"].initial = Quiz.Status.DRAFT

    def clean(self):
        cleaned = super().clean()
        course, difficulty = cleaned.get("course"), cleaned.get("difficulty")
        if course and difficulty and Quiz.objects.filter(course=course, difficulty=difficulty).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(_("Un quiz existe déjà pour ce cours et ce niveau."))
        return cleaned

    def save(self, commit=True):
        quiz = super().save(commit=False)
        quiz.title = f"{quiz.course.title} – {Quiz.Difficulty(quiz.difficulty).label}"
        if commit:
            quiz.save()
        return quiz


class QuestionForm(forms.Form):
    statement = forms.CharField(label=_("Énoncé *"), widget=forms.Textarea(attrs={"rows": 3}), error_messages={"required": REQUIRED})
    choice_1 = forms.CharField(label=_("Choix 1 *"), max_length=500, error_messages={"required": REQUIRED})
    choice_2 = forms.CharField(label=_("Choix 2 *"), max_length=500, error_messages={"required": REQUIRED})
    choice_3 = forms.CharField(label=_("Choix 3"), max_length=500, required=False)
    choice_4 = forms.CharField(label=_("Choix 4"), max_length=500, required=False)
    correct = forms.ChoiceField(
        label=_("Bonne réponse *"),
        choices=[("1", "1"), ("2", "2"), ("3", "3"), ("4", "4")],
        widget=forms.RadioSelect,
        error_messages={"required": _("Sélectionnez l’unique bonne réponse.")},
    )
    explanation = forms.CharField(label=_("Explication"), required=False, widget=forms.Textarea(attrs={"rows": 2}))
    points = forms.DecimalField(label=_("Points *"), min_value=Decimal("0.01"), max_digits=5, decimal_places=2, initial=1)

    def __init__(self, *args, quiz, instance=None, **kwargs):
        self.quiz, self.instance = quiz, instance
        if instance is not None and "initial" not in kwargs:
            choices = list(instance.choices.order_by("id"))
            initial = {"statement": instance.statement, "explanation": instance.explanation, "points": instance.points}
            for i, choice in enumerate(choices, start=1):
                initial[f"choice_{i}"] = choice.label
                if choice.is_correct:
                    initial["correct"] = str(i)
            kwargs["initial"] = initial
        super().__init__(*args, **kwargs)
        for i in range(1, 5):
            self.fields[f"choice_{i}"].widget.attrs["placeholder"] = _("Choix %(n)s") % {"n": i}

    def choice_rows(self):
        return [(self[f"choice_{i}"], str(i)) for i in range(1, 5)]

    def clean(self):
        cleaned = super().clean()
        correct = cleaned.get("correct")
        if correct and not cleaned.get(f"choice_{correct}"):
            self.add_error("correct", _("La bonne réponse désigne un choix vide."))
        return cleaned

    def save(self):
        data = self.cleaned_data
        question = self.instance or Question(quiz=self.quiz)
        question.statement, question.explanation, question.points = data["statement"], data["explanation"], data["points"]
        question.save()
        wanted = [(data[f"choice_{i}"], str(i) == data["correct"]) for i in range(1, 5) if data.get(f"choice_{i}")]
        existing = list(question.choices.order_by("id"))
        for choice, (label, ok) in zip(existing, wanted):
            choice.label, choice.is_correct = label, ok
            choice.save()
        for label, ok in wanted[len(existing):]:
            Choice.objects.create(question=question, label=label, is_correct=ok)
        for choice in existing[len(wanted):]:
            choice.delete()
        return question


class ImportForm(forms.Form):
    course = forms.ModelChoiceField(
        queryset=Course.objects.select_related("subject").order_by("subject__name", "title"),
        label=_("Cours cible *"),
        empty_label=_("Choisir un cours"),
        error_messages={"required": REQUIRED},
    )
    difficulty = forms.ChoiceField(choices=Quiz.Difficulty.choices, label=_("Niveau du quiz *"), initial="medium")
    file = forms.FileField(
        label=_("Fichier Excel *"),
        widget=forms.FileInput(attrs={"accept": ".xlsx"}),
        error_messages={"required": _("Sélectionnez un fichier Excel (.xlsx).")},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["course"].label_from_instance = lambda c: f"{c.subject.name} › {c.title}"

    def clean_file(self):
        f = self.cleaned_data["file"]
        if not f.name.lower().endswith(".xlsx"):
            raise forms.ValidationError(_("Seuls les fichiers .xlsx sont acceptés."))
        if f.size > 5 * 1024 * 1024:
            raise forms.ValidationError(_("Le fichier dépasse 5 Mo."))
        return f


class UserEditForm(forms.ModelForm):
    full_name = forms.CharField(label=_("Prénom et nom *"), max_length=201, error_messages={"required": REQUIRED})
    status = forms.ChoiceField(label=_("Statut du compte"), choices=[("active", _("Actif")), ("inactive", _("Désactivé"))])

    class Meta:
        model = User
        fields = ["email", "role"]
        labels = {"email": _("Adresse e-mail *"), "role": _("Rôle")}

    field_order = ["full_name", "email", "role", "status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["full_name"].initial = self.instance.full_name
        self.fields["status"].initial = "active" if self.instance.is_active else "inactive"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(_("Un compte existe déjà avec cette adresse e-mail."))
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        first, _sep, last = self.cleaned_data["full_name"].strip().partition(" ")
        user.first_name, user.last_name = first, last.strip()
        active = self.cleaned_data["status"] == "active"
        if active != user.is_active:
            user.set_active(active)
        if commit:
            user.save()
        return user


class InviteForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "role"]
        labels = {"first_name": _("Prénom *"), "last_name": _("Nom *"), "email": _("Adresse e-mail *"), "role": _("Rôle")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name", "email"):
            self.fields[name].error_messages["required"] = REQUIRED

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(_("Un compte existe déjà avec cette adresse e-mail."))
        return email


def default_threshold():
    first = Domain.objects.order_by("id").first()
    return first.certification_threshold if first else settings.DEFAULT_CERTIFICATION_THRESHOLD
