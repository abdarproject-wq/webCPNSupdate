# File: practice/services.py (PASTIKAN ISI FILE INI BENAR)

from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Sum
from .models import PracticeSet, PracticeAttempt, PracticeOption, PracticeAttemptAnswer, PracticeQuestion

def create_or_get_active_attempt(user, set_id: int) -> PracticeAttempt:
    """
    Mencari attempt yang sedang aktif untuk sebuah practice set, 
    atau membuat yang baru jika tidak ada.
    """
    practice_set = get_object_or_404(PracticeSet, pk=set_id)
    
    # Cari attempt yang belum selesai
    attempt, created = PracticeAttempt.objects.get_or_create(
        user=user,
        practice_set=practice_set,
        is_finished=False,
    )
    
    # Jika attempt baru dibuat dan ada soal, pastikan setiap soal punya baris jawaban
    if created and practice_set.questions.exists():
        answers_to_create = [
            PracticeAttemptAnswer(attempt=attempt, question=q)
            for q in practice_set.questions.all()
        ]
        PracticeAttemptAnswer.objects.bulk_create(answers_to_create)

    return attempt

def process_answer(attempt: PracticeAttempt, question: PracticeQuestion, selected_option_id: int):
    """
    Memproses dan menyimpan jawaban yang dipilih oleh pengguna.
    """
    # Dapatkan atau buat baris jawaban untuk soal ini
    answer, _ = PracticeAttemptAnswer.objects.get_or_create(
        attempt=attempt, 
        question=question
    )

    if selected_option_id:
        selected_option = get_object_or_404(PracticeOption, pk=selected_option_id, question=question)
        answer.selected_option = selected_option

        # Kalkulasi skor berdasarkan kategori set
        if attempt.practice_set.category == 'TKP':
            answer.score_awarded = selected_option.value
            answer.is_correct = (selected_option.value == 5) # Anggap skor 5 benar
        else:
            answer.score_awarded = 5 if selected_option.is_correct else 0
            answer.is_correct = selected_option.is_correct
        
        answer.save()
    
    return answer

def finalize_attempt(attempt: PracticeAttempt) -> PracticeAttempt:
    """
    Menghitung total skor dan menandai attempt sebagai selesai.
    """
    total_score = attempt.answers.aggregate(total=Sum('score_awarded'))['total'] or 0
    
    attempt.score = total_score
    attempt.is_finished = True
    attempt.completed_at = timezone.now()
    attempt.save()
    
    return attempt