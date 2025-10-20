# Di accounts/models.py (VERSI REKOMENDASI)

from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """
    Model User Kustom.
    Mewarisi semua fungsionalitas User bawaan Django (username, email, password, dll.)
    dan menambahkan field kustom di sini.
    """
    # Hapus pass jika Anda ingin menambahkan field lain seperti nomor telepon, dll.
    # Di masa depan, cukup tambahkan field baru di sini.
    # Contoh: phone_number = models.CharField(max_length=20, blank=True)
    pass

class UserProfile(models.Model):
    """
    Menyimpan data agregat yang lebih berat dan terpisah dari data otentikasi.
    Ini adalah penggunaan yang baik untuk OneToOneField.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name='profile')
    
    # JSONField sangat fleksibel untuk menyimpan data terstruktur.
    # Contoh: {'weaknesses': ['Aljabar', 'Soal Cerita'], 'strengths': ['Nasionalisme']}
    progress_summary = models.JSONField(default=dict, blank=True)
    
    last_analyzed = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.user.username