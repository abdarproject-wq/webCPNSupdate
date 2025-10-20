# File: config/urls.py (GANTI DENGAN KODE INI)

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('landingpage.urls', namespace='landingpage')),
    path('dashboard/', include('core.urls', namespace='core')),
    path('tryouts/', include('tryouts.urls', namespace='tryouts')),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('materials/', include('materials.urls', namespace='materials')),
    path('practice/', include('practice.urls', namespace='practice')),

    # Baris yang menyebabkan error ('bank-soal/') sudah dihapus dari sini.
]

# Ini untuk menyajikan file media (seperti materi) saat development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)