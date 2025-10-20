# File: practice/admin.py (GANTI DENGAN KODE INI)

from django.contrib import admin, messages
from django import forms
import csv
import io

try:
    import openpyxl
except ImportError:
    openpyxl = None
from .models import (
    PracticeSet, PracticeQuestion, PracticeOption,
    PracticeSetTWK, PracticeSetTIU, PracticeSetTKP
)

# Form kustom untuk upload
class PracticeSetUploadForm(forms.ModelForm):
    upload_file = forms.FileField(
        required=False,
        label="Upload File Soal (CSV/XLSX)",
        help_text="Header TWK/TIU: question,A,B,C,D,E,correct,explanation | Header TKP: question,A,B,C,D,E,score_a,score_b,score_c,score_d,score_e,explanation"
    )
    class Meta:
        model = PracticeSet
        fields = ('title', 'duration_minutes', 'upload_file')

# Admin dasar untuk semua kategori Practice Set
class BasePracticeSetAdmin(admin.ModelAdmin):
    form = PracticeSetUploadForm
    list_display = ('title', 'duration_minutes', 'question_count', 'created_at')
    search_fields = ('title',)
    category_code = None

    @admin.display(description="Jumlah Soal")
    def question_count(self, obj):
        return obj.questions.count()

    def save_model(self, request, obj, form, change):
        obj.category = self.category_code
        super().save_model(request, obj, form, change)
        
        file = form.cleaned_data.get("upload_file")
        if not file:
            return

        try:
            filename = file.name.lower()
            is_tkp = (self.category_code == 'TKP')
            rows = []
            def normalize_headers(header_row): return [str(h).strip().lower() for h in header_row]
            if filename.endswith('.csv'):
                decoded_file = file.read().decode('utf-8')
                io_string = io.StringIO(decoded_file)
                reader = csv.reader(io_string)
                headers = normalize_headers(next(reader))
                for row in reader: rows.append(dict(zip(headers, row)))
            elif filename.endswith('.xlsx'):
                if not openpyxl: raise ImportError("Library 'openpyxl' belum ter-install.")
                workbook = openpyxl.load_workbook(file)
                sheet = workbook.active
                raw_rows = sheet.iter_rows(values_only=True)
                headers = normalize_headers(next(raw_rows))
                for row in raw_rows:
                    if not any(row): continue
                    rows.append({headers[i]: (row[i] if i < len(row) else None) for i in range(len(headers))})
            else: raise ValueError("Format file tidak didukung.")
            questions_to_create = []
            for row_data in rows:
                question_text = row_data.get('question')
                if not question_text: continue
                q = PracticeQuestion(set=obj, text=question_text, explanation=row_data.get('explanation', ''))
                questions_to_create.append(q)
                options_for_this_q = []
                correct_letter = str(row_data.get('correct', '')).strip().upper()
                for letter in ['a', 'b', 'c', 'd', 'e']:
                    option_text = row_data.get(letter)
                    if not option_text: continue
                    option_data = {'text': option_text}
                    if is_tkp:
                        score_key = f'score_{letter}'
                        option_data['value'] = int(row_data.get(score_key, 0))
                        option_data['is_correct'] = False
                    else:
                        option_data['is_correct'] = (letter.upper() == correct_letter)
                        option_data['value'] = 0
                    options_for_this_q.append(option_data)
                q._options_to_add = options_for_this_q
            created_questions = PracticeQuestion.objects.bulk_create(questions_to_create)
            options_to_create = []
            for q in created_questions:
                for opt_data in q._options_to_add:
                    options_to_create.append(PracticeOption(question=q, **opt_data))
            PracticeOption.objects.bulk_create(options_to_create)
            messages.success(request, f"{len(created_questions)} soal berhasil di-import dari file {file.name}.")
        except Exception as e:
            messages.error(request, f"Terjadi error saat import file: {e}. Pastikan format file dan header sudah benar.")

# === DAFTARKAN KEMBALI MENU-MENU INI ===
@admin.register(PracticeSetTWK)
class PracticeSetTWKAdmin(BasePracticeSetAdmin):
    category_code = 'TWK'

@admin.register(PracticeSetTIU)
class PracticeSetTIUAdmin(BasePracticeSetAdmin):
    category_code = 'TIU'

@admin.register(PracticeSetTKP)
class PracticeSetTKPAdmin(BasePracticeSetAdmin):
    category_code = 'TKP'
# =======================================

class PracticeOptionInline(admin.TabularInline):
    model = PracticeOption
    extra = 1

@admin.register(PracticeQuestion)
class PracticeQuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'set', 'created_at')
    list_filter = ('set__category', 'set', 'competencies')
    search_fields = ('text', 'explanation')
    inlines = [PracticeOptionInline]
    filter_horizontal = ('competencies',)