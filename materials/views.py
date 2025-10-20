# File: materials/views.py (GANTI DENGAN KODE INI)

from django.http import JsonResponse
from django.views.generic import TemplateView, ListView
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import MaterialTopic, Material, UserMaterialProgress

class MaterialHomeView(TemplateView):
    template_name = 'materials/home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['twk'] = MaterialTopic.objects.filter(category='TWK')
        ctx['tiu'] = MaterialTopic.objects.filter(category='TIU')
        ctx['tkp'] = MaterialTopic.objects.filter(category='TKP')
        return ctx

class MaterialListView(ListView):
    template_name = 'materials/list.html'
    context_object_name = 'materials_with_status' # <-- Ganti nama context

    def get_queryset(self):
        self.topic = get_object_or_404(MaterialTopic, slug=self.kwargs['slug'])
        materials = Material.objects.filter(topic=self.topic)
        
        # Ambil status penyelesaian materi untuk user yang sedang login
        completed_materials = UserMaterialProgress.objects.filter(
            user=self.request.user, 
            material__in=materials,
            is_completed=True
        ).values_list('material_id', flat=True)

        # Gabungkan materi dengan statusnya
        materials_with_status = []
        for material in materials:
            materials_with_status.append({
                'material': material,
                'is_completed': material.id in completed_materials
            })
        return materials_with_status

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['topic'] = self.topic
        return ctx

# === TAMBAHKAN VIEW BARU INI ===
@require_POST
@login_required
def toggle_material_progress(request, material_id):
    material = get_object_or_404(Material, id=material_id)
    
    # Dapatkan atau buat objek progress
    progress, created = UserMaterialProgress.objects.get_or_create(
        user=request.user,
        material=material
    )
    
    # Balik statusnya (jika sudah selesai jadi belum, dan sebaliknya)
    progress.is_completed = not progress.is_completed
    progress.save()
    
    return JsonResponse({'is_completed': progress.is_completed})