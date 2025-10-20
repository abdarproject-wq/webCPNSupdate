# File: practice/urls.py (GANTI DENGAN KODE INI)

from django.urls import path
from . import views

app_name = 'practice'

urlpatterns = [
    # === TAMBAHKAN PATH INI DI ATAS ===
    path('latihan-kustom/', views.custom_practice_setup_view, name='custom_setup'),
    # =================================

    path('twk/', views.practice_set_list_view, {'category': 'TWK'}, name='list_twk'),
    path('tiu/', views.practice_set_list_view, {'category': 'TIU'}, name='list_tiu'),
    path('tkp/', views.practice_set_list_view, {'category': 'TKP'}, name='list_tkp'),
    path('start/<int:set_id>/', views.start_practice_set, name='start_set'),
    path('attempt/<int:attempt_id>/question/<int:idx>/', views.practice_question_view, name='question'),
    path('attempt/<int:attempt_id>/result/', views.practice_result_view, name='result'),
]