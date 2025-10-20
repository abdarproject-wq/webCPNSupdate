# File: practice/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.contrib import messages
from .models import PracticeSet, PracticeAttempt, PracticeQuestion, PracticeOption
from . import services
from tryouts.models import CompetencyTag
# === PERBAIKI IMPORT DI BAWAH INI ===
from latihan_custom.models import BankSoalQuestion, UserQuestionHistory

@login_required
def practice_set_list_view(request, category: str):
    practice_sets = PracticeSet.objects.filter(category=category)
    category_full_names = { 
        'TWK': 'Tes Wawasan Kebangsaan', 
        'TIU': 'Tes Intelegensi Umum', 
        'TKP': 'Tes Karakteristik Pribadi' 
    }
    context = { 
        'practice_sets': practice_sets, 
        'category_name': category_full_names.get(category, 'Latihan Soal') 
    }
    return render(request, 'practice/set_list.html', context)

@login_required
def start_practice_set(request, set_id: int):
    attempt = services.create_or_get_active_attempt(user=request.user, set_id=set_id)
    if not attempt.practice_set.questions.exists():
        category_lower = attempt.practice_set.category.lower()
        return redirect(f'practice:list_{category_lower}')
    return redirect('practice:question', attempt_id=attempt.id, idx=1)

@never_cache
@login_required
def practice_question_view(request, attempt_id: int, idx: int):
    attempt = get_object_or_404(PracticeAttempt, pk=attempt_id, user=request.user)
    if attempt.is_finished:
        return redirect('practice:result', attempt_id=attempt.id)
    practice_set = attempt.practice_set
    questions = list(practice_set.questions.order_by('id'))
    total_questions = len(questions)
    if total_questions == 0: 
        return redirect('practice:list_' + practice_set.category.lower())
    idx = max(1, min(idx, total_questions))
    question = questions[idx - 1]
    if request.method == 'POST':
        services.process_answer(
            attempt=attempt, 
            question=question, 
            selected_option_id=request.POST.get('option')
        )
        if 'next' in request.POST and idx < total_questions:
            return redirect('practice:question', attempt_id=attempt.id, idx=idx + 1)
        if 'prev' in request.POST and idx > 1:
            return redirect('practice:question', attempt_id=attempt.id, idx=idx - 1)
        if 'finish' in request.POST:
            services.finalize_attempt(attempt)
            return redirect('practice:result', attempt_id=attempt.id)
    current_answer = attempt.answers.filter(question=question).first()
    context = { 
        'attempt': attempt, 
        'set': practice_set, 
        'question': question, 
        'idx': idx, 
        'total': total_questions, 
        'current_answer': current_answer 
    }
    return render(request, 'practice/question.html', context)

@login_required
def practice_result_view(request, attempt_id: int):
    attempt = get_object_or_404(
        PracticeAttempt.objects.prefetch_related(
            'answers__question__options', 
            'answers__selected_option'
        ), 
        pk=attempt_id, user=request.user
    )
    if "(Kustom)" in attempt.practice_set.title:
        attempt.practice_set.delete()
    all_answers = list(attempt.answers.order_by('question__id'))
    total = all_answers.count() if all_answers else 0
    answered_answers = [a for a in all_answers if a.selected_option is not None]
    answered = len(answered_answers)
    is_tkp = (attempt.practice_set.category == 'TKP')
    if is_tkp:
        correct = len([a for a in answered_answers if a.score_awarded == 5])
        incorrect = 0
    else:
        correct = len([a for a in answered_answers if a.is_correct])
        incorrect = answered - correct
    blank = total - answered
    total_duration_seconds = 0
    if attempt.completed_at and attempt.created_at:
        total_duration_seconds = (attempt.completed_at - attempt.created_at).total_seconds()
    total_duration_minutes = int(total_duration_seconds // 60)
    remaining_seconds = int(total_duration_seconds % 60)
    answer_statuses = []
    all_questions = list(attempt.practice_set.questions.order_by('id'))
    answers_dict = {ans.question_id: ans for ans in all_answers}
    for q in all_questions:
        ans = answers_dict.get(q.id)
        status = 'blank'
        if ans and ans.selected_option:
            if is_tkp:
                if ans.score_awarded == 5: status = 'correct'
                elif ans.score_awarded == 1: status = 'incorrect'
                else: status = 'answered'
            else:
                status = 'correct' if ans.is_correct else 'incorrect'
        answer_statuses.append(status)
    context = {
        'attempt': attempt, 
        'is_tkp': is_tkp, 
        'all_answers': all_answers,
        'stats': { 
            'total': total, 'answered': answered, 'correct': correct, 
            'incorrect': incorrect, 'blank': blank,
            'duration_minutes': total_duration_minutes, 
            'duration_seconds': remaining_seconds, 
        },
        'answer_statuses': answer_statuses,
    }
    return render(request, 'practice/result.html', context)

@login_required
def custom_practice_setup_view(request):
    competency_ids = BankSoalQuestion.objects.values_list('competency', flat=True).distinct()
    competencies = CompetencyTag.objects.filter(id__in=competency_ids)
    if request.method == 'POST':
        competency_id = request.POST.get('competency_id')
        num_questions = int(request.POST.get('num_questions', 10))
        if not competency_id:
            return redirect('practice:custom_setup')
        competency = get_object_or_404(CompetencyTag, id=competency_id)
        seen_question_ids = UserQuestionHistory.objects.filter(user=request.user).values_list('question_id', flat=True)
        bank_questions = BankSoalQuestion.objects.filter(
            competency=competency
        ).exclude(
            id__in=seen_question_ids
        ).order_by('?')[:num_questions]
        if not bank_questions.exists():
            messages.info(request, f"Selamat! Anda telah mengerjakan semua soal untuk topik '{competency.name}'.")
            return redirect('practice:custom_setup')
        temp_set = PracticeSet.objects.create(
            title=f"Latihan Kustom: {competency.name}",
            category=competency.category,
            duration_minutes=num_questions * 2
        )
        questions_to_create = []
        history_to_create = []
        for bq in bank_questions.prefetch_related('options'):
            pq = PracticeQuestion(set=temp_set, text=bq.text, explanation=bq.explanation)
            pq._options_to_add = [
                PracticeOption(
                    question=pq,
                    text=opt.text, 
                    is_correct=opt.is_correct,
                    value=opt.value
                ) for opt in bq.options.all()
            ]
            questions_to_create.append(pq)
            history_to_create.append(UserQuestionHistory(user=request.user, question=bq))
        created_questions = PracticeQuestion.objects.bulk_create(questions_to_create)
        options_to_create = []
        for pq in PracticeQuestion.objects.filter(id__in=[q.id for q in created_questions]):
            original_q = next((q_orig for q_orig in questions_to_create if q_orig.text == pq.text), None)
            if original_q:
                for opt_data in original_q._options_to_add:
                    opt_data.question = pq
                    options_to_create.append(opt_data)
        PracticeOption.objects.bulk_create(options_to_create)
        UserQuestionHistory.objects.bulk_create(history_to_create, ignore_conflicts=True)
        return redirect('practice:start_set', set_id=temp_set.id)
    context = {'competencies': competencies}
    return render(request, 'practice/custom_setup.html', context)