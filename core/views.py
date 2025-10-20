# File: core/views.py (GANTI DENGAN KODE INI)

from django.shortcuts import render
from django.views.generic import TemplateView
from materials.models import Material, UserMaterialProgress
from practice.models import PracticeQuestion
from tryouts.models import Tryout, Attempt

class HomeView(TemplateView):
    template_name = 'core/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user

        if not user.is_authenticated:
            return ctx

        total_materials = Material.objects.count()
        completed_materials_count = UserMaterialProgress.objects.filter(
            user=user, is_completed=True
        ).count()

        if total_materials > 0:
            material_progress = int((completed_materials_count / total_materials) * 100)
        else:
            material_progress = 0
        
        ctx['material_progress'] = material_progress

        ctx['recent_attempts'] = Attempt.objects.filter(
            user=user, is_finished=True
        ).order_by('-completed_at')[:3]

        try:
            summary = user.profile.progress_summary
            ctx['weaknesses'] = summary.get('weaknesses', [])
        except AttributeError:
            ctx['weaknesses'] = []
            
        return ctx

# === FUNGSI INI DIPERBARUI AGAR LEBIH FOKUS ===
def paket_belajar_view(request):
    konteks = {
        'judul_halaman': 'Pilih Mode Latihan Soal',
        'daftar_latihan': [
            {
                'nama': 'Latihan per Topik (Kustom)',
                'deskripsi': 'Pilih sendiri topik spesifik untuk mengasah kemampuan Anda secara terfokus.',
                'url_name': 'practice:custom_setup',
                'is_featured': True
            },
            {
                'nama': 'Latihan Terstruktur: TWK',
                'deskripsi': 'Kerjakan paket-paket soal terstruktur untuk Tes Wawasan Kebangsaan.',
                'url_name': 'practice:list_twk',
                'is_featured': False
            },
            {
                'nama': 'Latihan Terstruktur: TIU',
                'deskripsi': 'Asah kemampuan numerik dan logika Anda dengan paket soal terstruktur.',
                'url_name': 'practice:list_tiu',
                'is_featured': False
            },
            {
                'nama': 'Latihan Terstruktur: TKP',
                'deskripsi': 'Latih cara menjawab soal-soal Tes Karakteristik Pribadi yang kompleks.',
                'url_name': 'practice:list_tkp',
                'is_featured': False
            },
        ]
    }
    return render(request, 'core/paket_belajar.html', konteks)
# ===============================================

class PaketSKDView(TemplateView):
    template_name = 'core/paket_skd.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['materials'] = Material.objects.all()
        context['practice_questions'] = PracticeQuestion.objects.all()
        context['tryouts'] = Tryout.objects.all()
        return context