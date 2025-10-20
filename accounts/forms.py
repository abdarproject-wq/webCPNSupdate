# accounts/forms.py (INI ADALAH ISI FILE BARU ANDA)

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User # Impor model User kustom Anda

class CustomUserCreationForm(UserCreationForm):
    """
    Form kustom yang mewarisi semua fungsionalitas UserCreationForm,
    tetapi menggunakan model User kustom kita.
    """
    class Meta(UserCreationForm.Meta):
        # Memberitahu form untuk menggunakan model accounts.User
        model = User
        # Tentukan field yang ingin ditampilkan di form registrasi
        fields = ('username', 'email')