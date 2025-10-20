# File: materials/models.py (GANTI DENGAN KODE INI)

from django.db import models
import os
from django.core.exceptions import ValidationError
from django.conf import settings # <-- Pastikan settings diimpor

from core.models import BaseModel

class Category(models.TextChoices):
    TWK = 'TWK', 'Tes Wawasan Kebangsaan'
    TIU = 'TIU', 'Tes Intelegensia Umum'
    TKP = 'TKP', 'Tes Karakteristik Pribadi'

class MaterialTopic(BaseModel):
    category = models.CharField(max_length=3, choices=Category.choices)
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    
    def __str__(self): 
        return f"{self.category} - {self.name}"

def validate_material_file(f):
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in ('.pdf', '.doc', '.docx'):
        raise ValidationError('File harus PDF/DOC/DOCX.')

class Material(BaseModel):
    topic = models.ForeignKey(MaterialTopic, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    file = models.FileField(upload_to='materials/%Y/%m/', blank=True, null=True,
                            validators=[validate_material_file])
    
    def __str__(self): 
        return self.title
        
    @property
    def is_pdf(self): 
        return bool(self.file and self.file.name.lower().endswith('.pdf'))
    
    @property
    def is_doc(self): 
        return bool(self.file and self.file.name.lower().endswith(('.doc', '.docx')))

# === TAMBAHKAN MODEL BARU DI BAWAH INI ===
class UserMaterialProgress(BaseModel):
    """
    Model untuk melacak materi mana yang sudah diselesaikan oleh pengguna.
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)

    class Meta:
        # Memastikan setiap pengguna hanya punya satu entri per materi
        unique_together = ('user', 'material')

    def __str__(self):
        status = "Selesai" if self.is_completed else "Belum"
        return f"{self.user.username} - {self.material.title} ({status})"
# ==========================================

# Proxy models tidak berubah
class MaterialTWK(Material):
    class Meta:
        proxy = True
        verbose_name = 'Materi TWK'
        verbose_name_plural = 'TWK'

class MaterialTIU(Material):
    class Meta:
        proxy = True
        verbose_name = 'Materi TIU'
        verbose_name_plural = 'TIU'

class MaterialTKP(Material):
    class Meta:
        proxy = True
        verbose_name = 'Materi TKP'
        verbose_name_plural = 'TKP'