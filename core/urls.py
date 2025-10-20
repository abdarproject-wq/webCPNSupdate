# core/urls.py

from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.HomeView.as_view(), name='dashboard'),
    path('paket/', views.paket_belajar_view, name='paket'),

    # === TAMBAHKAN PATH INI ===
    # Memberi nama 'paket_skd' ke view PaketSKDView
    path('paket/skd/', views.PaketSKDView.as_view(), name='paket_skd'),
]