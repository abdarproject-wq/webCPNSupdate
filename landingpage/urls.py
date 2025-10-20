# File: landingpage/urls.py

from django.urls import path
from .views import landing_page_view

app_name = 'landingpage'

urlpatterns = [
    # Path '' (kosong) akan menjadi halaman utama website (www.domain.com/)
    path('', landing_page_view, name='index'),
]