# File: practice/models.py (GANTI DENGAN KODE INI)

from django.db import models
from core.models import BaseTest, BaseQuestion, BaseOption, BaseAttempt, BaseAttemptAnswer
# Import CompetencyTag dari aplikasi tryouts
from tryouts.models import CompetencyTag

class PracticeSet(BaseTest):
    CATEGORY_CHOICES = [
        ('TWK', 'Tes Wawasan Kebangsaan'),
        ('TIU', 'Tes Intelegensi Umum'),
        ('TKP', 'Tes Karakteristik Pribadi'),
    ]
    category = models.CharField(max_length=3, choices=CATEGORY_CHOICES)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Semua Set Latihan"
        verbose_name_plural = "Semua Set Latihan"

# Proxy models tidak berubah
class PracticeSetTWK(PracticeSet):
    class Meta:
        proxy = True
        verbose_name = "Upload Soal TWK"
        verbose_name_plural = "Upload Soal TWK"
class PracticeSetTIU(PracticeSet):
    class Meta:
        proxy = True
        verbose_name = "Upload Soal TIU"
        verbose_name_plural = "Upload Soal TIU"
class PracticeSetTKP(PracticeSet):
    class Meta:
        proxy = True
        verbose_name = "Upload Soal TKP"
        verbose_name_plural = "Upload Soal TKP"


class PracticeQuestion(BaseQuestion):
    set = models.ForeignKey(PracticeSet, on_delete=models.CASCADE, related_name='questions')
    
    # === TAMBAHAN FIELD BARU ADA DI SINI ===
    competencies = models.ManyToManyField(
        CompetencyTag, 
        related_name='practice_questions',
        blank=True,
        help_text="Pilih semua kompetensi yang diuji oleh soal ini."
    )
    # ====================================

class PracticeOption(BaseOption):
    question = models.ForeignKey(PracticeQuestion, on_delete=models.CASCADE, related_name='options')

class PracticeAttempt(BaseAttempt):
    practice_set = models.ForeignKey(PracticeSet, on_delete=models.CASCADE)
    def __str__(self):
        return f"Attempt by {self.user.username} on {self.practice_set.title}"

class PracticeAttemptAnswer(BaseAttemptAnswer):
    attempt = models.ForeignKey(PracticeAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(PracticeQuestion, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(PracticeOption, on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self):
        return f"Answer to Q{self.question_id} in Attempt {self.attempt_id}"