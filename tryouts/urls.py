# File: tryouts/urls.py (GANTI DENGAN KODE INI)

from django.urls import path
from . import views

app_name = 'tryouts'

urlpatterns = [
    path('', views.TryoutListView.as_view(), name='list'),
    path('start/<int:pk>/', views.start_tryout, name='start'),
    path('attempt/<int:attempt_id>/<int:idx>/', views.question_view, name='question'),
    path('attempt/<int:attempt_id>/finish/', views.finish_attempt, name='finish'),
    path('result/<int:attempt_id>/', views.attempt_detail, name='detail'),
    
    # === TAMBAHKAN URL BARU INI ===
    path('leaderboard/<int:tryout_id>/', views.leaderboard_view, name='leaderboard'),
]