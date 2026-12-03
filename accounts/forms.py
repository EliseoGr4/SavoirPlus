from django import forms
from django.conf import settings
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, SetPasswordForm
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .models import User

REQUIRED = _("Ce champ est obligatoire.")
MAX_AVATAR_MB = 3


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label=_("Adresse e-mail"),
        widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "email", "placeholder": "prenom.nom@exemple.fr"}),
    )
    password = forms.CharField(
        label=_("Mot de passe"),
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password", "placeholder": "••••••••"}),
    )
    remember = forms.BooleanField(label=_("Se souvenir de moi"), required=False, initial=True)
    error_messages = {
        "invalid_login": _("Adresse e-mail ou mot de passe incorrect."),
        "inactive": _("Ce compte est désactivé. Contactez un administrateur."),
    }


class AdminLoginForm(LoginForm):
    """Connexion de l'espace d'administration : refuse les comptes apprenants."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_admin_role:
            raise forms.ValidationError(
                _("Accès réservé aux administrateurs. Utilisez la connexion apprenant."), code="not_admin"
            )


class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(
        label=_("Mot de passe"),
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        error_messages={"required": REQUIRED},
    )
    password2 = forms.CharField(
        label=_("Confirmer le mot de passe"),
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        error_messages={"required": REQUIRED},
    )
    accept_terms = forms.BooleanField(
        label=_("J’accepte les conditions d’utilisation."),
        error_messages={"required": _("Vous devez accepter les conditions d’utilisation.")},
    )

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        labels = {"last_name": _("Nom"), "first_name": _("Prénom"), "email": _("Adresse e-mail")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("last_name", "first_name", "email"):
            self.fields[name].error_messages["required"] = REQUIRED
        self.fields["email"].widget.attrs.update({"autocomplete": "email", "placeholder": "prenom.nom@exemple.fr"})
        self.fields["first_name"].widget.attrs.update({"autocomplete": "given-name"})
        self.fields["last_name"].widget.attrs.update({"autocomplete": "family-name"})
        min_length = password_min_length()
        self.fields["password1"].help_text = _("%(n)s caractères minimum.") % {"n": min_length}
        self.fields["password1"].widget.attrs["minlength"] = min_length

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(_("Un compte existe déjà avec cette adresse e-mail."))
        return email

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", _("Les mots de passe ne correspondent pas."))
        elif p1:
            temp = User(
                first_name=cleaned.get("first_name", ""),
                last_name=cleaned.get("last_name", ""),
                email=cleaned.get("email", ""),
            )
            try:
                password_validation.validate_password(p1, temp)
            except forms.ValidationError as exc:
                self.add_error("password1", exc)
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.LEARNER  # rôle apprenant attribué par défaut
        user.set_password(self.cleaned_data["password1"])
        user.terms_accepted_at = timezone.now()
        if commit:
            user.save()
        return user


def password_min_length():
    for validator in settings.AUTH_PASSWORD_VALIDATORS:
        if validator["NAME"].endswith("MinimumLengthValidator"):
            return validator.get("OPTIONS", {}).get("min_length", 8)
    return 8


class ProfileForm(forms.ModelForm):
    remove_avatar = forms.BooleanField(label=_("Retirer la photo"), required=False)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "study_level", "field_of_study", "avatar"]
        labels = {
            "first_name": _("Prénom"),
            "last_name": _("Nom"),
            "email": _("Adresse e-mail"),
            "study_level": _("Niveau d’études (facultatif)"),
            "field_of_study": _("Filière (facultatif)"),
            "avatar": _("Photo"),
        }
        widgets = {
            "avatar": forms.FileInput(attrs={"accept": "image/png,image/jpeg,image/webp"}),
            "study_level": forms.TextInput(attrs={"placeholder": _("Ex. Master 1"), "list": "study-levels"}),
            "field_of_study": forms.TextInput(attrs={"placeholder": _("Ex. Data")}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name", "email"):
            self.fields[name].error_messages["required"] = REQUIRED
        self._old_avatar = self.instance.avatar.name if self.instance.pk else ""

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(_("Un compte existe déjà avec cette adresse e-mail."))
        return email

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if avatar and hasattr(avatar, "size") and avatar.size > MAX_AVATAR_MB * 1024 * 1024:
            raise forms.ValidationError(_("La photo dépasse %(n)s Mo.") % {"n": MAX_AVATAR_MB})
        return avatar

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data.get("remove_avatar") and not self.files.get("avatar"):
            user.avatar = ""
        if commit:
            user.save()
            if self._old_avatar and self._old_avatar != user.avatar.name:
                user.avatar.storage.delete(self._old_avatar)
        return user


class NotificationPrefsForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["notify_new_courses", "notify_results", "notify_reminders", "notify_assistant"]
        labels = {
            "notify_new_courses": _("Nouveaux cours publiés"),
            "notify_results": _("Résultats de quiz"),
            "notify_reminders": _("Rappels de révision"),
            "notify_assistant": _("Réponses de l’assistant"),
        }


class LanguageForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["language"]
        labels = {"language": _("Langue")}


class SavoirPasswordChangeForm(PasswordChangeForm):
    pass


class ActivationForm(SetPasswordForm):
    """Choix du mot de passe à l'activation d'un compte invité (avec acceptation des conditions)."""

    accept_terms = forms.BooleanField(
        label=_("J’accepte les conditions d’utilisation."),
        error_messages={"required": _("Vous devez accepter les conditions d’utilisation.")},
    )
