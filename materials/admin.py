# File: materials/admin.py (GANTI DENGAN KODE INI)

from django.contrib import admin
from .models import MaterialTopic, Material, MaterialTWK, MaterialTIU, MaterialTKP, UserMaterialProgress

@admin.register(MaterialTopic)
class MaterialTopicAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'slug', 'updated_at')
    list_filter = ('category',)
    search_fields = ('name', 'slug')
    readonly_fields = ('created_at', 'updated_at')

# Sembunyikan model-model yang tidak perlu diedit manual
try:
    admin.site.unregister(Material)
    admin.site.unregister(UserMaterialProgress) # <-- Tambahkan ini
except admin.sites.NotRegistered:
    pass

class BaseMaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'topic', 'file', 'updated_at')
    search_fields = ('title',)
    fields = ('title', 'topic', 'content', 'file')
    readonly_fields = ('created_at', 'updated_at')
    category_code = None

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(topic__category=self.category_code)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'topic':
            from .models import MaterialTopic
            kwargs['queryset'] = MaterialTopic.objects.filter(category=self.category_code)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

@admin.register(MaterialTWK)
class MaterialTWKAdmin(BaseMaterialAdmin):
    category_code = 'TWK'

@admin.register(MaterialTIU)
class MaterialTIUAdmin(BaseMaterialAdmin):
    category_code = 'TIU'

@admin.register(MaterialTKP)
class MaterialTKPAdmin(BaseMaterialAdmin):
    category_code = 'TKP'