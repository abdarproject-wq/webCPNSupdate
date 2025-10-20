# File: latihan_custom/admin.py (GANTI DENGAN KODE FINAL INI)

from django.contrib import admin, messages
from django import forms
import csv
import io

from .models import BankSoalQuestion, BankSoalOption, BankSoalTWK, BankSoalTIU, BankSoalTKP
from tryouts.models import CompetencyTag

try:
    import openpyxl
except ImportError:
    openpyxl = None

# Form kustom yang akan kita gunakan di halaman 'add'
class BankSoalUploadForm(forms.Form):
    competency = forms.ModelChoiceField(
        queryset=CompetencyTag.objects.none(),
        label="Topik/Sub-Topik Spesifik",
        required=True
    )
    upload_file = forms.FileField(label="File Soal (CSV/XLSX)")

# Admin dasar yang akan diwarisi
class BaseBankSoalAdmin(admin.ModelAdmin):
    # Kita tidak ingin menampilkan daftar soal di halaman upload ini
    def get_queryset(self, request):
        return super().get_queryset(request).none()

    # Gunakan template kustom hanya untuk halaman 'add'
    add_form_template = 'admin/latihan_custom_upload_form.html'
    
    # Kategori akan ditentukan oleh kelas turunan (TWK/TIU/TKP)
    category_code = None

    # Override halaman 'add' untuk menggunakan form kustom kita
    def add_view(self, request, form_url="", extra_context=None):
        extra_context = extra_context or {}
        
        form = BankSoalUploadForm()
        # Filter dropdown 'competency' agar hanya menampilkan topik yang relevan
        form.fields['competency'].queryset = CompetencyTag.objects.filter(category=self.category_code).order_by('parent__name', 'name')
        
        if request.method == 'POST':
            form = BankSoalUploadForm(request.POST, request.FILES)
            # Re-populate queryset agar validasi berjalan benar
            form.fields['competency'].queryset = CompetencyTag.objects.filter(category=self.category_code)
            
            if form.is_valid():
                try:
                    self._process_upload(request, form)
                except Exception as e:
                    messages.error(request, f"Terjadi error: {e}")
                return redirect(request.get_full_path())

        extra_context['form'] = form
        extra_context['title'] = f"Upload Soal {self.category_code} ke Bank Soal"
        return super().add_view(request, form_url, extra_context=extra_context)

    def _process_upload(self, request, form):
        competency = form.cleaned_data['competency']
        upload_file = form.cleaned_data['upload_file']
        
        filename = upload_file.name.lower()
        is_tkp = (competency.category == 'TKP')
        rows = []
        def normalize_headers(header_row): return [str(h).strip().lower() for h in header_row]
        if filename.endswith('.csv'):
            decoded_file = upload_file.read().decode('utf-8')
            io_string = io.StringIO(decoded_file)
            reader = csv.reader(io_string)
            headers = normalize_headers(next(reader))
            for row in reader: rows.append(dict(zip(headers, row)))
        elif filename.endswith('.xlsx'):
            if not openpyxl: raise ImportError("Library 'openpyxl' belum ter-install.")
            workbook = openpyxl.load_workbook(upload_file)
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
            q = BankSoalQuestion(
                competency=competency, text=question_text,
                explanation=row_data.get('explanation', ''), source=upload_file.name
            )
            options_data = []
            correct_letter = str(row_data.get('correct', '')).strip().upper()
            for letter in ['a', 'b', 'c', 'd', 'e']:
                option_text = row_data.get(letter)
                if not option_text: continue
                option = {'text': option_text}
                if is_tkp:
                    option['value'] = int(row_data.get(f'score_{letter}', 0))
                    option['is_correct'] = False
                else:
                    option['is_correct'] = (letter.upper() == correct_letter)
                    option['value'] = 0
                options_data.append(option)
            q._options_to_add = options_data
            questions_to_create.append(q)

        created_questions = BankSoalQuestion.objects.bulk_create(questions_to_create)
        options_to_create = []
        for q in created_questions:
            for opt_data in q._options_to_add:
                options_to_create.append(BankSoalOption(question=q, **opt_data))
        BankSoalOption.objects.bulk_create(options_to_create)
        messages.success(request, f"{len(created_questions)} soal berhasil di-import ke topik '{competency.name}'.")

# Daftarkan setiap proxy model
@admin.register(BankSoalTWK)
class BankSoalTWKAdmin(BaseBankSoalAdmin):
    category_code = 'TWK'

@admin.register(BankSoalTIU)
class BankSoalTIUAdmin(BaseBankSoalAdmin):
    category_code = 'TIU'

@admin.register(BankSoalTKP)
class BankSoalTKPAdmin(BaseBankSoalAdmin):
    category_code = 'TKP'

# Admin untuk melihat SEMUA soal (opsional)
class BankSoalOptionInline(admin.TabularInline):
    model = BankSoalOption
    extra = 1

@admin.register(BankSoalQuestion)
class BankSoalQuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'competency', 'source')
    list_filter = ('competency__category', 'competency')
    search_fields = ('text',)
    inlines = [BankSoalOptionInline]