# config/settings/dev.py (SUDAH DIPERBAIKI)

from .base import *

DEBUG = True
# Jika perlu host/IP tambahan saat akses dari HP
# ALLOWED_HOSTS += ["192.168.1.23"]
# CSRF_TRUSTED_ORIGINS += ["http://192.168.1.23:8000"]

# Email ke console
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Blok INSTALLED_APPS yang menyebabkan duplikat sudah dihapus dari sini.
# File ini sekarang bersih dan hanya berisi pengaturan khusus development.