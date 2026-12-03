from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
import uuid

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


def avatar_path(instance, filename):
    ext = (filename.rsplit(".", 1)[-1] if "." in filename else "jpg").lower()[:5]
    return f"avatars/{uuid.uuid4().hex[:12]}.{ext}"


class UserManager(BaseUserManager):
    use_in_migrations = True

    def get_by_natural_key(self, email):
        return self.get(email__iexact=email)

    def _create(self, email, password, **extra):
        if not email:
            raise ValueError("L'adresse e-mail est obligatoire.")
        user = self.model(email=self.normalize_email(email).lower(), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("role", User.Role.LEARNER)
        return self._create(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra["role"] = User.Role.ADMIN
        return self._create(email, password, **extra)


class User(AbstractBaseUser):
    """Table `user` du dictionnaire de données (deux rôles : administrateur, apprenant)."""

    class Role(models.TextChoices):
        ADMIN = "admin", _("Administrateur")
        LEARNER = "learner", _("Apprenant")

    class Language(models.TextChoices):
        FR = "fr", "Français"
        EN = "en", "English"

    last_name = models.CharField("nom", max_length=100)
    first_name = models.CharField("prénom", max_length=100)
    email = models.EmailField("adresse e-mail", max_length=255, unique=True)
    role = models.CharField("rôle", max_length=20, choices=Role.choices, default=Role.LEARNER)
    is_active = models.BooleanField("actif", default=True)
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    # --- Profil (v2, champs facultatifs) ---
    study_level = models.CharField("niveau d'études", max_length=60, blank=True)
    field_of_study = models.CharField("filière", max_length=100, blank=True)
    avatar = models.ImageField("photo", upload_to=avatar_path, max_length=255, blank=True)
    language = models.CharField("langue", max_length=5, choices=Language.choices, default=Language.FR)
    terms_accepted_at = models.DateTimeField("conditions acceptées le", null=True, blank=True)
    deactivated_at = models.DateTimeField("désactivé le", null=True, blank=True)
    invited_at = models.DateTimeField("invité le", null=True, blank=True)
    # --- Préférences de notifications ---
    notify_new_courses = models.BooleanField("nouveaux cours publiés", default=True)
    notify_results = models.BooleanField("résultats de quiz", default=True)
    notify_reminders = models.BooleanField("rappels de révision", default=True)
    notify_assistant = models.BooleanField("réponses de l'assistant", default=False)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        db_table = "user"
        verbose_name = "utilisateur"
        verbose_name_plural = "utilisateurs"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return self.full_name

    # --- Rôles ---
    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    @property
    def is_staff(self):  # accès à /admin/ (administration technique Django)
        return self.is_active and self.is_admin_role

    @property
    def is_superuser(self):
        return self.is_active and self.is_admin_role

    def has_perm(self, perm, obj=None):
        return self.is_staff

    def has_module_perms(self, app_label):
        return self.is_staff

    # --- Affichage ---
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def profile_line(self):
        """« Master 1 · Data » (vide si non renseigné)."""
        return " · ".join(v for v in (self.study_level, self.field_of_study) if v)

    @property
    def is_pending_invitation(self):
        return self.invited_at is not None and not self.has_usable_password()

    def set_active(self, active):
        self.is_active = active
        self.deactivated_at = None if active else timezone.now()

    @property
    def initials(self):
        return (self.first_name[:1] + self.last_name[:1]).upper() or "?"
