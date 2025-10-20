# File: tryouts/admin.py (GANTI DENGAN KODE INI)

from django.contrib import admin, messages
from django import forms
from django.urls import reverse
from django.utils.html import format_html
import csv
import io

from .models import CompetencyTag, Tryout, Question, Option, Attempt, AttemptAnswer

try:
    import openpyxl
except ImportError:
    openpyxl = None

# Model Attempt dan AttemptAnswer tidak diregister sehingga otomatis tersembunyi.

@admin.register(CompetencyTag)
class CompetencyTagAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)

class OptionInline(admin.TabularInline):
    model = Option
    extra = 1

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'tryout', 'category', 'text')
    list_filter = ('tryout', 'category', 'competencies')
    search_fields = ('text',)
    inlines = [OptionInline]
    filter_horizontal = ('competencies',)

class TryoutAddForm(forms.ModelForm):
    upload_twk = forms.FileField(required=False, label="Upload file TWK (CSV/XLSX)", help_text="Header: question, A, B, C, D, E, correct")
    upload_tiu = forms.FileField(required=False, label="Upload file TIU (CSV/XLSX)", help_text="Header: question, A, B, C, D, E, correct")
    upload_tkp = forms.FileField(required=False, label="Upload file TKP (CSV/XLSX)", help_text="Header: question, A, B, C, D, E, val_a/score_a, ...")

    class Meta:
        model = Tryout
        fields = ("title", "duration_minutes")

@admin.register(Tryout)
class TryoutAdmin(admin.ModelAdmin):
    form = TryoutAddForm
    list_display = ("title", "duration_minutes", "question_count", "delete_link")
    search_fields = ("title",)
    ordering = ("-id",)

    def has_change_permission(self, request, obj=None): return False

    @admin.display(description="Aksi")
    def delete_link(self, obj):
        url = reverse("admin:tryouts_tryout_delete", args=[obj.pk])
        return format_html('<a class="button" href="{}">Hapus</a>', url)

    @admin.display(description="Jumlah Soal")
    def question_count(self, obj):
        return obj.questions.count()

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        def read_rows(fileobj):
            name = (fileobj.name or "").lower()
            def _normalize_dict(d): return {str(k).strip().lower(): v for k, v in d.items()}
            if name.endswith(".csv"):
                data = io.TextIOWrapper(fileobj.file, encoding="utf-8")
                rows = list(csv.DictReader(data))
                return [_normalize_dict(r) for r in rows]
            elif name.endswith(".xlsx"):
                if not openpyxl: raise RuntimeError("openpyxl belum terpasang.")
                wb = openpyxl.load_workbook(fileobj)
                ws = wb.active
                rows = list(ws.iter_rows(values_only=True))
                headers = [str(h).strip().lower() for h in rows[0]]
                out = []
                for r in rows[1:]:
                    if not any(r): continue
                    out.append({headers[i]: (r[i] if i < len(r) else None) for i in range(len(headers))})
                return out
            else: raise RuntimeError("Format tidak didukung.")
        def import_block(fileobj, category_code):
            if not fileobj: return 0
            is_tkp = (category_code == "TKP")
            rows = read_rows(fileobj)
            created = 0
            for row in rows:
                q_text = str(row.get("question") or row.get("soal") or "").strip()
                if not q_text: continue
                q = Question.objects.create(tryout=obj, category=category_code, text=q_text, is_tkp=is_tkp)
                letters = ["a", "b", "c", "d", "e"]
                correct = str(row.get("correct") or row.get("kunci") or "").strip().upper()
                for L in letters:
                    opt_text = (row.get(L) or row.get(f"option_{L}") or row.get(f"pilihan_{L}"))
                    if opt_text is None: continue
                    opt_text = str(opt_text).strip()
                    if not opt_text: continue
                    if is_tkp:
                        raw_val = (row.get(f"val_{L}") or row.get(f"nilai_{L}") or row.get(f"score_{L}") or 0)
                        try: val = int(raw_val)
                        except Exception: val = 0
                        Option.objects.create(question=q, text=opt_text, value=val, is_correct=False)
                    else:
                        Option.objects.create(question=q, text=opt_text, is_correct=(correct == L.upper()), value=0)
                created += 1
            return created
        try:
            total = 0
            total += import_block(form.cleaned_data.get("upload_twk"), "TWK")
            total += import_block(form.cleaned_data.get("upload_tiu"), "TIU")
            total += import_block(form.cleaned_data.get("upload_tkp"), "TKP")
        except Exception as e:
            messages.error(request, f"Gagal import: {e}")
            return
        messages.success(request, f"Tryout '{obj.title}' dibuat. {total} soal berhasil ditambahkan.")