# File: tryouts/services.py (GANTI DENGAN KODE INI)

from django.db.models import Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import Attempt, AttemptAnswer, Option, Question, Tryout
from accounts.models import UserProfile # <-- TAMBAHKAN IMPORT INI
from collections import defaultdict # <-- TAMBAHKAN IMPORT INI

def create_or_get_active_attempt(user, tryout_pk: int) -> Attempt:
    to = get_object_or_404(
        Tryout.objects.prefetch_related('questions'),
        pk=tryout_pk
    )
    attempt, created = Attempt.objects.get_or_create(
        user=user,
        tryout=to,
        is_finished=False,
    )

    if created:
        answers_to_create = [
            AttemptAnswer(attempt=attempt, question=q)
            for q in to.questions.all()
        ]
        if answers_to_create:
            AttemptAnswer.objects.bulk_create(answers_to_create)
    
    return attempt

def process_answer(attempt: Attempt, question: Question, option_id: int):
    if not option_id:
        return

    opt = get_object_or_404(Option, pk=option_id, question=question)
    ans, _ = AttemptAnswer.objects.get_or_create(attempt=attempt, question=question)
    
    ans.selected = opt
    if question.is_tkp:
        ans.is_correct = True
        ans.score_awarded = opt.value
    else:
        ans.is_correct = opt.is_correct
        ans.score_awarded = 5 if opt.is_correct else 0
    ans.save()

def finalize_attempt(attempt: Attempt) -> Attempt:
    total_score = attempt.answers.aggregate(total=Sum('score_awarded'))['total'] or 0
    
    attempt.score = total_score
    attempt.is_finished = True
    attempt.completed_at = timezone.now()
    attempt.save()
    return attempt

def get_result_details(attempt: Attempt) -> dict:
    PASSING = {'TWK': 65, 'TIU': 80, 'TKP': 166}
    cats = ['TWK', 'TIU', 'TKP']
    
    stats = {
        c: {
            'score': 0, 'total': 0, 'correct': 0, 'wrong': 0, 'blank': 0,
            'passing_score': PASSING.get(c, 0)
        } for c in cats
    }
    
    for ans in attempt.answers.select_related('question').all():
        cat = ans.question.category
        if cat in stats:
            s = stats[cat]
            s['score'] += ans.score_awarded
            s['total'] += 1
            if ans.question.is_tkp:
                if ans.selected_id is None:
                    s['blank'] += 1
            else:
                if ans.selected_id is None:
                    s['blank'] += 1
                elif ans.is_correct:
                    s['correct'] += 1
                else:
                    s['wrong'] += 1

    pass_status = all(stats[c]['score'] >= PASSING.get(c, 0) for c in PASSING)

    review_data = []
    correct_options = {
        opt.question_id: opt 
        for opt in Option.objects.filter(question__tryout=attempt.tryout, is_correct=True)
    }
    
    for ans in attempt.answers.select_related('question', 'selected'):
        review_data.append({
            'answer': ans,
            'correct_opt': correct_options.get(ans.question_id) if not ans.question.is_tkp else None,
        })
    
    return {
        'stats': stats,
        'pass_status': pass_status,
        'review_data': review_data,
    }


# === TAMBAHKAN FUNGSI BARU DI BAWAH INI ===
def analyze_and_update_profile(attempt: Attempt):
    """
    Menganalisis kompetensi dari attempt yang sudah selesai dan 
    memperbarui UserProfile dengan daftar kelemahan.
    """
    # 1. Dapatkan atau buat profil untuk pengguna
    user_profile, _ = UserProfile.objects.get_or_create(user=attempt.user)

    # 2. Hitung jawaban benar dan salah per kompetensi
    competency_scores = defaultdict(lambda: {'correct': 0, 'wrong': 0})

    answers = attempt.answers.filter(
        question__is_tkp=False # Analisis hanya untuk TWK & TIU
    ).prefetch_related('question__competencies')

    for ans in answers:
        if ans.selected: # Hanya analisis soal yang dijawab
            for competency in ans.question.competencies.all():
                if ans.is_correct:
                    competency_scores[competency.name]['correct'] += 1
                else:
                    competency_scores[competency.name]['wrong'] += 1

    # 3. Identifikasi kelemahan
    # Kelemahan adalah kompetensi di mana jawaban salah lebih banyak dari jawaban benar
    weaknesses = [
        name for name, scores in competency_scores.items()
        if scores['wrong'] > scores['correct']
    ]

    # 4. Simpan hasilnya ke UserProfile
    user_profile.progress_summary = {'weaknesses': weaknesses}
    user_profile.last_analyzed = timezone.now()
    user_profile.save()