# landingpage/models.py (VERSI FINAL)

from django.db import models
from core.models import BaseModel # <-- Import BaseModel

class SiteContent(BaseModel): # <-- Terapkan BaseModel
    """
    Model 'Key-Value' untuk menyimpan potongan teks di seluruh landing page.
    """
    key = models.CharField(max_length=100, unique=True, help_text="Pengenal unik untuk konten, jangan diubah setelah dibuat.")
    content = models.TextField(help_text="Isi konten yang akan ditampilkan. Bisa berupa teks biasa atau HTML.")
    
    class Meta:
        verbose_name = "Konten Situs"
        verbose_name_plural = "Konten Situs"

    def __str__(self):
        return self.key

class FAQ(BaseModel): # <-- Terapkan BaseModel
    """
    Model untuk menyimpan pasangan Pertanyaan dan Jawaban (FAQ).
    """
    question = models.CharField(max_length=255, help_text="Tulis pertanyaan di sini.")
    answer = models.TextField(help_text="Tulis jawaban dari pertanyaan di atas.")
    order = models.PositiveIntegerField(default=0, help_text="Urutan tampil (angka lebih kecil tampil dulu).")

    class Meta:
        verbose_name = "FAQ"
        verbose_name_plural = "Daftar FAQ"
        ordering = ['order']

    def __str__(self):
        return self.question

class Package(BaseModel): # <-- Terapkan BaseModel
    """
    Model untuk menampilkan paket yang ditawarkan di landing page.
    """
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=0)
    features = models.TextField(help_text="Tulis fitur-fitur paket, pisahkan dengan baris baru (Enter).")
    is_featured = models.BooleanField(default=False, help_text="Centang jika ini adalah paket unggulan/terlaris.")

    class Meta:
        verbose_name = "Paket Belajar"
        verbose_name_plural = "Daftar Paket Belajar"

    def __str__(self):
        return self.name

    def get_features_as_list(self):
        return self.features.strip().split('\n')

class Testimonial(BaseModel): # <-- Terapkan BaseModel
    """
    Model untuk menyimpan testimoni dari pengguna.
    """
    quote = models.TextField(help_text="Isi testimoni atau kutipan.")
    author = models.CharField(max_length=100, help_text="Nama pemberi testimoni.")
    role = models.CharField(max_length=100, help_text="Peran/jabatan, cth: 'Lulusan CPNS 2024'.")

    class Meta:
        verbose_name = "Testimoni"
        verbose_name_plural = "Daftar Testimoni"

    def __str__(self):
        return f'"{self.quote[:30]}..." - {self.author}'