# File: materials/urls.py (GANTI DENGAN KODE INI)

from django.urls import path
from . import views

app_name = 'materials'

urlpatterns = [
    path('', views.MaterialHomeView.as_view(), name='materials_home'),
    path('<slug:slug>/', views.MaterialListView.as_view(), name='materials_topic'),
    
    # === TAMBAHKAN URL BARU INI UNTUK AJAX ===
    path('toggle-progress/<int:material_id>/', views.toggle_material_progress, name='toggle_progress'),
]