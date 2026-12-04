
import os
from .settings import *

# Production settings are separate from local development.
DEBUG = False

SECRET_KEY = os.environ["DJANGO_PRODUCTION_SECRET_KEY"]

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS", ""
    ).split(",")
    if host.strip()
]

if not ALLOWED_HOSTS:
    raise RuntimeError(
        "Set DJANGO_ALLOWED_HOSTS to the real deployment domain."
    )

# Enable only on a properly configured HTTPS deployment.
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Start with a short HSTS period after HTTPS is verified.
SECURE_HSTS_SECONDS = 3600
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

# Production email requires a real SMTP provider.
smtp_host = os.environ.get("DJANGO_SMTP_HOST")

if not smtp_host:
    raise RuntimeError(
        "Configure DJANGO_SMTP_HOST before deployment."
    )

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "OPTIONS": {
            "host": smtp_host,
            "port": int(os.environ.get("DJANGO_SMTP_PORT", "587")),
            "username": os.environ.get("DJANGO_SMTP_USER", ""),
            "password": os.environ.get("DJANGO_SMTP_PASSWORD", ""),
            "use_tls": True,
            "timeout": 10,
        },
    },
}
