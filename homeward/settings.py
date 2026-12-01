"""Django settings for Homeward, adapted from the CampusConnect reference."""
import os
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

IS_PRODUCTION = os.environ.get("DJANGO_SETTINGS_MODULE") == "homeward.production"


def env_first(*names, default=""):
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return default


def is_placeholder(value):
    cleaned = value.strip()
    if not cleaned:
        return True
    upper = cleaned.upper()
    return upper.startswith("CHANGE_ME") or "CHANGE_ME" in upper or "YOUR_PROJECT_REF" in upper


def postgres_config_from_env():
    database_url = env_first("DATABASE_URL")
    if database_url and not is_placeholder(database_url):
        parsed = urlparse(database_url)
        if parsed.scheme in ("postgres", "postgresql") and parsed.hostname and parsed.username and parsed.password:
            query = parse_qs(parsed.query)
            sslmode = query.get("sslmode", [env_first("DB_SSLMODE", default="require")])[0]
            return {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": unquote(parsed.path.lstrip("/")) or "postgres",
                "USER": unquote(parsed.username),
                "PASSWORD": unquote(parsed.password),
                "HOST": parsed.hostname,
                "PORT": str(parsed.port or 5432),
                "OPTIONS": {
                    "sslmode": sslmode,
                    "connect_timeout": 10,
                },
                "CONN_MAX_AGE": 0,
            }

    db_host = env_first("DB_HOST")
    db_user = env_first("DB_USER")
    db_password = env_first("DB_PASSWORD")
    if not any(is_placeholder(v) for v in (db_host, db_user, db_password)):
        return {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env_first("DB_NAME", default="postgres"),
            "USER": db_user,
            "PASSWORD": db_password,
            "HOST": db_host,
            "PORT": env_first("DB_PORT", default="5432"),
            "OPTIONS": {
                "sslmode": env_first("DB_SSLMODE", default="require"),
                "connect_timeout": 10,
            },
            "CONN_MAX_AGE": 0,
        }
    return None


def can_connect_postgres(config):
    try:
        import psycopg

        with psycopg.connect(
            dbname=config["NAME"],
            user=config["USER"],
            password=config["PASSWORD"],
            host=config["HOST"],
            port=config["PORT"],
            sslmode=config.get("OPTIONS", {}).get("sslmode", "prefer"),
            connect_timeout=3,
        ):
            return True
    except Exception:
        return False


DEBUG = env_first("DJANGO_DEBUG", "DEBUG", default="False").lower() == "true"

_secret_key = env_first("DJANGO_SECRET_KEY", "SECRET_KEY")
if is_placeholder(_secret_key):
    if IS_PRODUCTION:
        raise ImproperlyConfigured("Set DJANGO_SECRET_KEY in your environment or .env file.")
    SECRET_KEY = "django-insecure-local-dev-fallback-key"
else:
    SECRET_KEY = _secret_key

_default_hosts = "" if IS_PRODUCTION else "localhost,127.0.0.1"
ALLOWED_HOSTS = [
    host.strip()
    for host in env_first("DJANGO_ALLOWED_HOSTS", "ALLOWED_HOSTS", default=_default_hosts).split(",")
    if host.strip()
]

# Homeward will provide its own user management pages, not Django's admin.
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts.apps.AccountsConfig",
    "cases",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "homeward.urls"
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
            ],
        },
    },
]
WSGI_APPLICATION = "homeward.wsgi.application"
ASGI_APPLICATION = "homeward.asgi.application"

# Use PostgreSQL when configured (required in production); fall back to SQLite locally
# when database credentials are absent, placeholders, or unreachable.
SQLITE_DATABASE = {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": BASE_DIR / "db.sqlite3",
}

_postgres_db = postgres_config_from_env()
if IS_PRODUCTION:
    if _postgres_db is None:
        raise ImproperlyConfigured(
            "Set DATABASE_URL or DB_HOST, DB_USER, and DB_PASSWORD in your environment."
        )
    DATABASES = {"default": _postgres_db}
elif _postgres_db is not None and (
    env_first("DJANGO_DISABLE_SQLITE_FALLBACK", default="False").lower() == "true"
    or can_connect_postgres(_postgres_db)
):
    DATABASES = {"default": _postgres_db}
else:
    DATABASES = {"default": SQLITE_DATABASE}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
        "OPTIONS": {"user_attributes": ("email", "full_name")},
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"
LOGOUT_REDIRECT_URL = "login"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Manila"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Local password reset messages appear in the runserver terminal.
PASSWORD_RESET_ENABLED = True
MAILERS = {"default": {"BACKEND": "django.core.mail.backends.console.EmailBackend"}}
