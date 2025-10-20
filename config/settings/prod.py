from .base import *

DEBUG = False

# Pastikan set dari .env saat deploy:
# DJANGO_ALLOWED_HOSTS=namadomain.com
# DJANGO_CSRF_TRUSTED=https://namadomain.com
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED")

# Keamanan
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Email produksi (opsional – set dj config di .env)
# EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
