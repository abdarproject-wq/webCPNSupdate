# File: core/models.py (GANTI DENGAN KODE INI)

from django.db import models
from django.conf import settings

# BaseModel Anda tetap sama, ini sudah benar
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Dibuat pada")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Diperbarui pada")

    class Meta:
        abstract = True

# === TAMBAHKAN MODEL-MODEL ABSTRAK DI BAWAH INI ===

class BaseTest(BaseModel):
    """ Model dasar untuk Tryout atau PracticeSet """
    title = models.CharField(max_length=200)
    duration_minutes = models.PositiveIntegerField(default=100)

    class Meta:
        abstract = True

    def __str__(self):
        return self.title

class BaseQuestion(BaseModel):
    """ Model dasar untuk Question atau PracticeQuestion """
    text = models.TextField(verbose_name="Teks Pertanyaan")
    explanation = models.TextField(verbose_name="Pembahasan Jawaban", blank=True)

    class Meta:
        abstract = True

    def __str__(self):
        return f"{self.text[:50]}..."

class BaseOption(BaseModel):
    """ Model dasar untuk Option atau PracticeOption """
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)
    value = models.PositiveSmallIntegerField(default=0, help_text="Skor untuk jawaban ini (khusus TKP)")

    class Meta:
        abstract = True

    def __str__(self):
        return self.text

class BaseAttempt(BaseModel):
    """ Model dasar untuk Attempt atau PracticeAttempt """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    completed_at = models.DateTimeField(null=True, blank=True)
    is_finished = models.BooleanField(default=False)
    score = models.FloatField(default=0)

    class Meta:
        abstract = True

    def __str__(self):
        return f"Attempt by {self.user.username}"

class BaseAttemptAnswer(BaseModel):
    """ Model dasar untuk AttemptAnswer atau PracticeAttemptAnswer """
    is_correct = models.BooleanField(default=False)
    score_awarded = models.FloatField(default=0)

    class Meta:
        abstract = True