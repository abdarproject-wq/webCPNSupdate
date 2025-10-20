# File: tryouts/views.py (GANTI DENGAN KODE INI)

from typing import List
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView
from django.views.decorators.cache import never_cache
from django.db.models import F # <-- Hanya F yang dibutuhkan dari sini

from . import services
from .models import Tryout, Attempt, Question

class TryoutListView(ListView):
    model = Tryout
    template_name = 'tryouts/list.html'
    context_object_name = 'tryouts'
    def get_queryset(self):
        return Tryout.objects.all().order_by('-id')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['my_attempts'] = (
                Attempt.objects
                .filter(user=self.request.user)
                .select_related('tryout')
                .order_by('-created_at')
            )
        return context

@login_required
def start_tryout(request, pk):
    attempt = services.create_or_get_active_attempt(user=request.user, tryout_pk=pk)
    if attempt.tryout.questions.count() == 0:
        return redirect('tryouts:list')
    return redirect('tryouts:question', attempt_id=attempt.id, idx=1)

@never_cache
@login_required
def question_view(request, attempt_id, idx: int):
    attempt = get_object_or_404(
        Attempt.objects.select_related('tryout'),
        pk=attempt_id, user=request.user
    )
    
    if attempt.is_finished:
        return redirect('tryouts:detail', attempt_id=attempt.id)
    
    qs: List[Question] = list(attempt.tryout.questions.prefetch_related('options').order_by('id'))
    total = len(qs)
    if total == 0:
        return redirect('tryouts:list')

    idx = max(1, min(int(idx), total))
    q = qs[idx - 1]

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        services.process_answer(
            attempt=attempt, 
            question=q, 
            option_id=request.POST.get('option')
        )
        
        next_idx = idx + 1 if 'next' in request.POST else idx - 1
        if 1 <= next_idx <= total:
            next_q = qs[next_idx - 1]
            current_answer = attempt.answers.filter(question=next_q).first()
            
            return JsonResponse({
                'idx': next_idx,
                'total': total,
                'question_text': next_q.text,
                'options': list(next_q.options.values('id', 'text')),
                'current_answer_id': current_answer.selected_id if current_answer else None,
            })
        return JsonResponse({'error': 'Invalid index'}, status=400)

    if request.method == 'POST':
        services.process_answer(
            attempt=attempt, 
            question=q, 
            option_id=request.POST.get('option')
        )
        
        if 'next' in request.POST and idx < total:
            return redirect('tryouts:question', attempt_id=attempt.id, idx=idx + 1)
        if 'prev' in request.POST and idx > 1:
            return redirect('tryouts:question', attempt_id=attempt.id, idx=idx - 1)
        if 'finish' in request.POST:
            return redirect('tryouts:finish', attempt_id=attempt.id)

    current_answer = attempt.answers.filter(question=q).first()

    return render(request, 'tryouts/question.html', {
        'attempt': attempt,
        'q': q,
        'idx': idx,
        'total': total,
        'current_answer': current_answer,
    })

@login_required
def finish_attempt(request, attempt_id):
    attempt = get_object_or_404(Attempt, pk=attempt_id, user=request.user)
    services.finalize_attempt(attempt)
    services.analyze_and_update_profile(attempt)
    return redirect('tryouts:detail', attempt_id=attempt.id)

@login_required
def attempt_detail(request, attempt_id):
    attempt = get_object_or_404(
        Attempt.objects.select_related('tryout', 'user').prefetch_related(
            'answers__question__options', 
            'answers__selected'
        ),
        pk=attempt_id, user=request.user
    )
    result_context = services.get_result_details(attempt)
    return render(request, 'tryouts/result_detail.html', {
        'attempt': attempt,
        **result_context,
    })

@login_required
def leaderboard_view(request, tryout_id):
    tryout = get_object_or_404(Tryout, pk=tryout_id)

    # === PERBAIKAN ADA DI BAGIAN .annotate() DI BAWAH INI ===
    # Kita hanya perlu menghitung selisih waktu, tanpa TruncSecond
    attempts = Attempt.objects.filter(
        tryout=tryout,
        is_finished=True
    ).annotate(
        duration=F('completed_at') - F('created_at') # <-- Cukup seperti ini
    ).order_by(
        '-score',
        'duration'
    ).select_related('user')[:100]

    context = {
        'tryout': tryout,
        'leaderboard': attempts,
    }
    return render(request, 'tryouts/leaderboard.html', context)