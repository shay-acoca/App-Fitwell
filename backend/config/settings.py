import os
from pathlib import Path
from decouple import Csv, config
from datetime import timedelta
import dj_database_url

# -----------------------------------------------------------------------------
# BASIC CONFIGURATION
# -----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# Debug mode: True for dev, False for prod
# Force DEBUG=False on Render no matter what (security: never show traceback in prod)
_FORCE_PRODUCTION = bool(os.environ.get('RENDER'))
DEBUG = False if _FORCE_PRODUCTION else config('DEBUG', default=True, cast=bool)

# Secret key. It signs sessions, password-reset links and API tokens (SimpleJWT
# uses it by default), so production must never fall back to a value that is
# published in this repository.
SECRET_KEY = config('SECRET_KEY', default='')
if not SECRET_KEY:
    if _FORCE_PRODUCTION or not DEBUG:
        # Any non-debug run (Render, Docker, another host) must bring its own key.
        from django.core.exceptions import ImproperlyConfigured
        raise ImproperlyConfigured('SECRET_KEY is not set. Set it in the environment (50+ random characters).')
    SECRET_KEY = 'django-insecure-local-development-only-never-use-in-production'

# -----------------------------------------------------------------------------
# SECURITY, CORS & CSRF
# -----------------------------------------------------------------------------

# 1. ALLOWED_HOSTS
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1', cast=Csv())

# Automatic support for Render
RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

# 2. CSRF & CORS Base Configuration
# Base list via environment variable or complete defaults (Local + Render)
CSRF_TRUSTED_ORIGINS = config(
    'CSRF_TRUSTED_ORIGINS', 
    default='http://localhost:8000,http://127.0.0.1:8000,https://*.onrender.com'
).split(',')

# Explicit addition of Render hostname if it exists
if RENDER_EXTERNAL_HOSTNAME:
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_EXTERNAL_HOSTNAME}')

# 3. Debug mode: Dynamic ports
if DEBUG:
    # In development, add dynamic local ports (e.g., VS Code ports)
    for port in range(64800, 65000):
        CSRF_TRUSTED_ORIGINS.append(f'http://127.0.0.1:{port}')
        CSRF_TRUSTED_ORIGINS.append(f'http://localhost:{port}')

# 4. Apply to CORS settings
CORS_ALLOWED_ORIGINS = CSRF_TRUSTED_ORIGINS
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_ORIGINS = config('CORS_ALLOW_ALL_ORIGINS', default=DEBUG, cast=bool)

# 5. Production Security (HTTPS, HSTS, Cookies)
import sys
# SECURE_SSL=False is only for running the production image over plain HTTP on
# your own machine (docker compose). Render and any public host keep the default.
SECURE_SSL = config('SECURE_SSL', default=True, cast=bool)
if not DEBUG and SECURE_SSL and 'test' not in sys.argv:
    # SSL / HTTPS
    SECURE_SSL_REDIRECT = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    
    # HSTS (HTTP Strict Transport Security)
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    
    # Cookies
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    
    # XSS & Content Type
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True

# Headers sent in every mode
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
X_FRAME_OPTIONS = 'DENY'
SESSION_COOKIE_HTTPONLY = True

# -----------------------------------------------------------------------------
# LOGGING CONFIGURATION
# -----------------------------------------------------------------------------
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': True,
        },
        'django.request': {
            'handlers': ['console'],
            'level': 'ERROR',
            'propagate': False,
        },
        'api': {  # Custom logger for our app
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}

# -----------------------------------------------------------------------------
# INSTALLED APPLICATIONS
# -----------------------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party tools
    'rest_framework',           # To create the API
    'rest_framework_simplejwt', # For secure authentication
    'corsheaders',              # To allow the Frontend to talk to us
    'django_filters',           # To filter results
    'drf_yasg',                 # For Swagger documentation
    'whitenoise',               # To manage static files

    # Our application
    'api',
    'web',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'web.middleware.OnboardingMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# -----------------------------------------------------------------------------
# DATABASE
# -----------------------------------------------------------------------------
# Rule: SQLite only locally (DEBUG=True AND not on Render).
# In production (DEBUG=False OR RENDER variable present), DATABASE_URL is
# MANDATORY and must point to a valid PostgreSQL database.
DATABASE_URL = os.environ.get('DATABASE_URL', '')
_IS_RENDER = bool(os.environ.get('RENDER'))  # Render sets this var automatically
_IS_PRODUCTION = (not DEBUG) or _IS_RENDER
_VALID_DB_SCHEMES = ('postgres://', 'postgresql://', 'sqlite://', 'mysql://')

if DATABASE_URL and DATABASE_URL.startswith(_VALID_DB_SCHEMES):
    # Support for Render (converts postgres:// to postgresql:// if needed)
    if DATABASE_URL.startswith('postgres://'):
        DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

    DATABASES = {
        'default': dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=600,
            conn_health_checks=True,
            # DB_SSL_REQUIRE=False only for the local docker compose database
            ssl_require=config('DB_SSL_REQUIRE', default=not DEBUG, cast=bool),
        )
    }
elif DATABASE_URL:
    # DATABASE_URL is set but malformed (e.g., 'https://...') -> explicit error
    raise ValueError(
        f"Invalid DATABASE_URL: scheme '{DATABASE_URL.split('://')[0] if '://' in DATABASE_URL else DATABASE_URL}'. "
        f"Expected: postgresql://, postgres://, sqlite:// or mysql://. "
        f"On Render, use the 'Connect' button to link the Internal Connection String of the PostgreSQL database."
    )
elif _IS_PRODUCTION and DATABASE_URL:
    # Production without valid DATABASE_URL -> we refuse to start
    raise ValueError(
        "Invalid DATABASE_URL in production. "
        "On Render: create a PostgreSQL database then add the environment "
        "variable DATABASE_URL (Internal Database URL) in the service settings. "
        "Or use the Blueprint (render.yaml) which links the DB automatically. "
        "To develop locally, set DEBUG=True in .env (SQLite will be used)."
    )
elif _IS_PRODUCTION:
    # Production without DATABASE_URL -> we use SQLite temporarily to avoid crash
    # Render will link DATABASE_URL via Blueprint, but settings.py may be loaded before
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
else:
    # Local development only (DEBUG=True and not on Render) -> SQLite
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# -----------------------------------------------------------------------------
# PASSWORDS & SECURITY
# -----------------------------------------------------------------------------
AUTHENTICATION_BACKENDS = [
    'api.backends.EmailOrUsernameModelBackend',
    'django.contrib.auth.backends.ModelBackend',
]

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

from django.utils.translation import gettext_lazy as _

LANGUAGES = [
    ('en', _('English')),
    ('fr', _('Français')),
]

LOCALE_PATHS = [
    BASE_DIR / 'locale',
]


# -----------------------------------------------------------------------------
# STATIC FILES & MEDIA
# -----------------------------------------------------------------------------
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'web' / 'static',
]
# WhiteNoise Storage - Simplified for production
# Django 5.1+ configures storage through STORAGES (STATICFILES_STORAGE was removed).
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}
if not DEBUG:
    WHITENOISE_USE_FINDERS = True

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
AUTH_USER_MODEL = 'api.User'

# -----------------------------------------------------------------------------
# CACHE CONFIGURATION (Performance Optimization)
# -----------------------------------------------------------------------------
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'fitwell-cache',
        'OPTIONS': {
            'MAX_ENTRIES': 1000
        }
    },
    # Counters that every gunicorn worker must share (rate limits, login lockout).
    # Production: a database table created by `manage.py createcachetable`.
    'shared': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'fitwell-shared',
    } if DEBUG else {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'fitwell_shared_cache',
    },
}

# Cache timeout settings (in seconds)
CACHE_MIDDLEWARE_SECONDS = 300  # 5 minutes
CACHE_MIDDLEWARE_KEY_PREFIX = 'fitwell'

# -----------------------------------------------------------------------------
# REDIRECTIONS & URLs
# -----------------------------------------------------------------------------
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'home'
LOGOUT_REDIRECT_URL = 'home'

# -----------------------------------------------------------------------------
# CONFIGURATION REST FRAMEWORK (API)
# -----------------------------------------------------------------------------
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ),
    'DEFAULT_PAGINATION_CLASS': 'api.pagination.StandardResultsSetPagination',
    'PAGE_SIZE': 10,
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ),
    # Rate limits. 'auth' covers login, 'register' account creation and
    # 'token_refresh' refresh calls (see api/views). Counters live in the cache.
    'DEFAULT_THROTTLE_CLASSES': (
        'api.throttling.SharedAnonRateThrottle',
        'api.throttling.SharedUserRateThrottle',
    ),
    'DEFAULT_THROTTLE_RATES': {
        'anon': config('THROTTLE_ANON', default='120/min'),
        'user': config('THROTTLE_USER', default='600/min'),
        'auth': config('THROTTLE_AUTH', default='5/min'),
        'register': config('THROTTLE_REGISTER', default='10/hour'),
        'token_refresh': config('THROTTLE_TOKEN_REFRESH', default='30/min'),
    },
}
if 'test' in sys.argv:
    # The suite logs in and registers many times; the throttling tests set
    # their own low rates (api/test_security.py).
    REST_FRAMEWORK['DEFAULT_THROTTLE_RATES'] = {k: '10000/min' for k in REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']}

# Web login form: lock an IP + email pair after this many failures, for this long.
LOGIN_MAX_FAILURES = config('LOGIN_MAX_FAILURES', default=5, cast=int)
LOGIN_LOCKOUT_SECONDS = config('LOGIN_LOCKOUT_SECONDS', default=900, cast=int)
# Per-account limit, whatever the client IP (X-Forwarded-For can be forged): see web/login_guard.py.
LOGIN_MAX_FAILURES_PER_ACCOUNT = config('LOGIN_MAX_FAILURES_PER_ACCOUNT', default=20, cast=int)

# -----------------------------------------------------------------------------
# CONFIGURATION JWT (Tokens)
# -----------------------------------------------------------------------------
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60), # Token lasts 1h
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),    # Refresh lasts 24h
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# -----------------------------------------------------------------------------
# EMAIL CONFIGURATION
# -----------------------------------------------------------------------------
if DEBUG:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
else:
    # In production, use a real service (SendGrid, Mailgun, etc.)
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
    EMAIL_HOST = config('EMAIL_HOST', default='smtp.sendgrid.net')
    EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
    EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
    EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
    EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
    DEFAULT_FROM_EMAIL = 'FitWell <noreply@fitwell.local>'


