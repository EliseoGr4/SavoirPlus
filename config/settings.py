"""Configuration de Savoir+ (lue depuis les variables d'environnement ou le fichier .env)."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file(path):
    """Charge un fichier .env simple (CLE=valeur) sans dépendance externe."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file(BASE_DIR / ".env")


def env(name, default=""):
    value = os.environ.get(name)
    return default if value is None or value == "" else value


def env_bool(name, default=False):
    return str(env(name, "1" if default else "0")).strip().lower() in {"1", "true", "yes", "on", "oui"}


def env_list(name, default=""):
    return [v.strip() for v in str(env(name, default)).split(",") if v.strip()]


# --- Sécurité -----------------------------------------------------------
DEBUG = env_bool("DEBUG", True)
SECRET_KEY = env("SECRET_KEY")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "dev-only-insecure-key-change-me"
    else:
        raise ImproperlyConfigured("La variable SECRET_KEY est obligatoire quand DEBUG=0.")

ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")

if not DEBUG:
    SESSION_COOKIE_SECURE = env_bool("SECURE_SSL_REDIRECT", False)
    CSRF_COOKIE_SECURE = env_bool("SECURE_SSL_REDIRECT", False)
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", False)
if env_bool("BEHIND_PROXY", False):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    USE_X_FORWARDED_HOST = True

X_FRAME_OPTIONS = "SAMEORIGIN"  # nécessaire pour prévisualiser les PDF dans la page du cours

# --- Applications -------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "catalog",
    "learning",
    "backoffice",
    "activity",
    "assistant",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.i18n",
                "config.context_processors.site",
            ],
        },
    },
]

# --- Base de données ----------------------------------------------------
DB_ENGINE = env("DB_ENGINE", "sqlite").lower()
if DB_ENGINE == "sqlite":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": env("DB_NAME", str(BASE_DIR / "db.sqlite3")),
        }
    }
elif DB_ENGINE in {"postgresql", "mysql"}:
    DATABASES = {
        "default": {
            "ENGINE": f"django.db.backends.{DB_ENGINE}",
            "NAME": env("DB_NAME", "savoirplus"),
            "USER": env("DB_USER", "savoirplus"),
            "PASSWORD": env("DB_PASSWORD", ""),
            "HOST": env("DB_HOST", "localhost"),
            "PORT": env("DB_PORT", ""),
        }
    }
else:
    raise ImproperlyConfigured("DB_ENGINE doit valoir sqlite, postgresql ou mysql.")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Authentification ---------------------------------------------------
AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"
# « Se souvenir de moi » : session de 30 jours ; sinon fermée avec le navigateur.
REMEMBER_ME_DAYS = int(env("REMEMBER_ME_DAYS", "30"))
PASSWORD_RESET_TIMEOUT = 60 * 60 * 24 * 3  # liens de réinitialisation et d'invitation valables 3 jours

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": int(env("PASSWORD_MIN_LENGTH", "6"))}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# --- Internationalisation ------------------------------------------------
LANGUAGE_CODE = "fr"
LANGUAGES = [("fr", "Français"), ("en", "English")]
LOCALE_PATHS = [BASE_DIR / "locale"]
LANGUAGE_COOKIE_NAME = "savoir_lang"
LANGUAGE_COOKIE_AGE = 60 * 60 * 24 * 365
TIME_ZONE = env("TIME_ZONE", "Africa/Douala")
USE_I18N = True
USE_TZ = True

# --- Fichiers statiques et déposés ---------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedStaticFilesStorage"
    },
}
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(env("MEDIA_ROOT", str(BASE_DIR / "media")))

# --- E-mails ---------------------------------------------------------------
# Sans EMAIL_HOST : les e-mails sont affichés dans la console (développement).
# Avec un compte SMTP gratuit (Brevo, Gmail + mot de passe d'application…) : voir instructions.md, section 3.
EMAIL_HOST = env("EMAIL_HOST", "")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
EMAIL_USE_SSL = env_bool("EMAIL_USE_SSL", False)
EMAIL_TIMEOUT = 15
EMAIL_BACKEND = env(
    "EMAIL_BACKEND",
    "django.core.mail.backends.smtp.EmailBackend" if EMAIL_HOST else "django.core.mail.backends.console.EmailBackend",
)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "Savoir+ <no-reply@savoirplus.local>")
# Adresse publique du site, utilisée dans les liens des e-mails et le QR code des certificats.
SITE_URL = env("SITE_URL", "http://127.0.0.1:8000").rstrip("/")

# --- Assistant pédagogique (modèle de langage) -----------------------------
# AI_PROVIDER : anthropic, openai (ou toute API compatible : Mistral, Groq, Ollama…), ou local (sans API).
AI_PROVIDER = env("AI_PROVIDER", "local").lower()
AI_API_KEY = env("AI_API_KEY", "")
AI_MODEL = env("AI_MODEL", "")
AI_BASE_URL = env("AI_BASE_URL", "")  # requis pour une API compatible OpenAI autre qu'OpenAI
AI_MAX_TOKENS = int(env("AI_MAX_TOKENS", "700"))
AI_TIMEOUT = int(env("AI_TIMEOUT", "40"))
AI_DAILY_QUOTA = int(env("AI_DAILY_QUOTA", "40"))  # questions par apprenant et par jour (0 = illimité)
AI_MAX_QUESTION_CHARS = int(env("AI_MAX_QUESTION_CHARS", "1200"))

# --- Paramètres propres à Savoir+ ---------------------------------------
SITE_NAME = env("SITE_NAME", "Savoir+")
SITE_TAGLINE = "Apprendre avec confiance. Progresser à son rythme."
# Seuil de certification appliqué aux nouveaux domaines (valeur provisoire, modifiable par domaine).
DEFAULT_CERTIFICATION_THRESHOLD = int(env("DEFAULT_CERTIFICATION_THRESHOLD", "70"))
# Si 1 : tous les cours (ayant un quiz) du domaine doivent avoir été tentés pour obtenir la certification.
CERTIFICATION_REQUIRE_ALL_COURSES = env_bool("CERTIFICATION_REQUIRE_ALL_COURSES", True)
MAX_PDF_SIZE_MB = int(env("MAX_PDF_SIZE_MB", "25"))
MAX_IMPORT_ROWS = int(env("MAX_IMPORT_ROWS", "2000"))
# Images : les photos de la maquette sont fournies en local (static/img/). Les vignettes de matières
# peuvent être déposées (fichier) ou indiquées par adresse ; USE_ONLINE_IMAGES=0 ignore les adresses en ligne.
USE_ONLINE_IMAGES = env_bool("USE_ONLINE_IMAGES", True)
SITE_IMAGES = {
    "hero": "img/hero.jpg",  # chemin dans static/ ou adresse https://
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
