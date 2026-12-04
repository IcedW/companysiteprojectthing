import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "dev-only-change-me"
DEBUG = True  # поставте False, щоб побачити власну сторінку 404
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.staticfiles",
    "company_site",  # потрібно для templatetags/site_filters.py
    "catalog",
    "news",
    "django.contrib.messages",  # повідомлення в панелі керування
    "panel",
    "accounts",
    "rest_framework",
    "api",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]

ROOT_URLCONF = "company_site.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "company_site.context_processors.site",
                "django.contrib.messages.context_processors.messages",
                "accounts.context_processors.user",
            ],
        },
    },
]

WSGI_APPLICATION = "company_site.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LANGUAGE_CODE = "uk"
TIME_ZONE = "Europe/Kyiv"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

# ---------- панель керування (/panel/) ----------
# Пароль для входу. Змініть його або задайте змінну середовища PANEL_PASSWORD.
PANEL_PASSWORD = os.environ.get("PANEL_PASSWORD", "admin")
# Повідомлення зберігаються в cookie — сесії та таблиці в базі не потрібні.
MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"

# ---------- облікові записи (accounts) ----------
# Сесія зберігається в підписаному cookie — таблиця сесій у базі не потрібна.
# Самі користувачі живуть у пам'яті процесу (див. accounts/store.py).
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7  # тиждень

# ---------- Django REST Framework ----------
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",  # зручний HTML-інтерфейс у браузері
    ],
    # У проєкті немає django.contrib.auth, тому вбудований AnonymousUser DRF не підходить
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "UNAUTHENTICATED_USER": "api.users.AnonymousUser",
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "DEFAULT_PAGINATION_CLASS": "api.pagination.StandardPagination",
    "DEFAULT_THROTTLE_RATES": {"anon": "20/hour"},  # ліміт для відкритого створення скарг
}
