# File: bank_soal/models.py

from django.db import models
from django.conf import settings
from core.models import BaseQuestion, BaseOption, BaseModel
from tryouts.models import CompetencyTag

class BankSoalQuestion(BaseQuestion):
    competency = models.ForeignKey(
        CompetencyTag, 
        on_delete=models.CASCADE, 
        related_name='bank_soal_questions'
    )
    source = models.CharField(max_length=200, blank=True, help_text="Opsional: Nama file atau sumber soal ini diupload.")

    def __str__(self):
        return f"[{self.competency.name}] {self.text[:60]}..."

class BankSoalOption(BaseOption):
    question = models.ForeignKey(
        BankSoalQuestion, 
        on_delete=models.CASCADE, 
        related_name='options'
    )

class UserQuestionHistory(BaseModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    question = models.ForeignKey(BankSoalQuestion, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ('user', 'question')

    def __str__(self):
        return f"{self.user.username} has seen Q{self.question.id}"

# === TAMBAHKAN PROXY MODEL DI BAWAH INI ===
class BankSoalTWK(BankSoalQuestion):
    class Meta:
        proxy = True
        verbose_name = "Upload Soal TWK (Bank Soal)"
        verbose_name_plural = "Upload Soal TWK (Bank Soal)"

class BankSoalTIU(BankSoalQuestion):
    class Meta:
        proxy = True
        verbose_name = "Upload Soal TIU (Bank Soal)"
        verbose_name_plural = "Upload Soal TIU (Bank Soal)"

class BankSoalTKP(BankSoalQuestion):
    class Meta:
        proxy = True
        verbose_name = "Upload Soal TKP (Bank Soal)"
        verbose_name_plural = "Upload Soal TKP (Bank Soal)"