# File: tryouts/models.py

from django.db import models
from core.models import BaseTest, BaseQuestion, BaseOption, BaseAttempt, BaseAttemptAnswer, BaseModel
from materials.models import Category

class CompetencyTag(BaseModel):
    CATEGORY_CHOICES = [('TWK', 'TWK'), ('TIU', 'TIU'), ('TKP', 'TKP')]
    
    name = models.CharField(max_length=100, unique=True, help_text="Nama kompetensi, cth: Aljabar")
    category = models.CharField(max_length=5, choices=CATEGORY_CHOICES, help_text="Kategori utama dari kompetensi ini")

    # === TAMBAHKAN FIELD BARU DI BAWAH INI ===
    parent = models.ForeignKey(
        'self', 
        null=True, 
        blank=True, 
        on_delete=models.CASCADE, 
        related_name='children',
        help_text="Induk dari topik ini. Biarkan kosong jika ini adalah topik utama."
    )
    # ========================================

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} -> {self.name}"
        return self.name

class Tryout(BaseTest):
    pass

class Question(BaseQuestion):
    tryout = models.ForeignKey(Tryout, on_delete=models.CASCADE, related_name='questions')
    category = models.CharField(max_length=3, choices=Category.choices, default='TWK')
    is_tkp = models.BooleanField(default=False)
    competencies = models.ManyToManyField(
        CompetencyTag, 
        related_name='questions',
        blank=True,
        help_text="Pilih semua kompetensi yang diuji oleh soal ini."
    )
    def __str__(self):
        return f"Q{self.id} - {self.tryout.title}"

class Option(BaseOption):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')

class Attempt(BaseAttempt):
    tryout = models.ForeignKey(Tryout, on_delete=models.CASCADE)
    def __str__(self):
        return f"Attempt by {self.user.username} on {self.tryout.title}"

class AttemptAnswer(BaseAttemptAnswer):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected = models.ForeignKey(Option, on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self):
        return f"Answer to Q{self.question_id} in Attempt {self.attempt_id}"