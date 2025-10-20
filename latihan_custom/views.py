# File: bank_soal/views.py (GANTI DENGAN KODE INI)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
import csv
import io

from .models import BankSoalQuestion, BankSoalOption
from tryouts.models import CompetencyTag
from materials.models import Category # <-- Import Category

try:
    import openpyxl
except ImportError:
    openpyxl = None

def is_staff(user):
    return user.is_staff

@user_passes_test(is_staff)
def upload_soal_view(request):
    competencies = CompetencyTag.objects.all().order_by('category', 'name')
    # Ambil daftar kategori dari model Category
    categories = Category.choices

    if request.method == 'POST':
        competency_id = request.POST.get('competency_id')
        upload_file = request.FILES.get('upload_file')

        if not competency_id or not upload_file:
            messages.error(request, "Harap pilih topik dan file.")
            return redirect('bank_soal:upload_soal')
        
        competency = get_object_or_404(CompetencyTag, id=competency_id)
        
        try:
            filename = upload_file.name.lower()
            is_tkp = (competency.category == 'TKP')
            rows = []

            def normalize_headers(header_row):
                return [str(h).strip().lower() for h in header_row]

            if filename.endswith('.csv'):
                decoded_file = upload_file.read().decode('utf-8')
                io_string = io.StringIO(decoded_file)
                reader = csv.reader(io_string)
                headers = normalize_headers(next(reader))
                for row in reader:
                    rows.append(dict(zip(headers, row)))

            elif filename.endswith('.xlsx'):
                if not openpyxl:
                    raise ImportError("Library 'openpyxl' belum ter-install.")
                workbook = openpyxl.load_workbook(upload_file)
                sheet = workbook.active
                raw_rows = sheet.iter_rows(values_only=True)
                headers = normalize_headers(next(raw_rows))
                for row in raw_rows:
                    if not any(row): continue
                    rows.append({headers[i]: (row[i] if i < len(row) else None) for i in range(len(headers))})
            else:
                raise ValueError("Format file tidak didukung. Gunakan .csv atau .xlsx.")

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
                        score_key = f'score_{letter}'
                        option['value'] = int(row_data.get(score_key, 0))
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

        except Exception as e:
            messages.error(request, f"Terjadi error: {e}. Pastikan format file dan header sudah benar.")
        
        return redirect('bank_soal:upload_soal')

    context = {
        'competencies': competencies,
        'categories': categories, # <-- Kirim daftar kategori ke template
    }
    return render(request, 'bank_soal/upload_form.html', context)