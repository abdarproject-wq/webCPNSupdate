# File: practice/tests.py (GANTI DENGAN KODE INI)

from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import PracticeSet, PracticeQuestion, PracticeOption, PracticeAttempt, PracticeAttemptAnswer
from . import services

User = get_user_model()

class PracticeServicesTest(TestCase):

    def setUp(self):
        """Menyiapkan data dummy sebelum setiap tes dijalankan."""
        self.user = User.objects.create_user('testuser', 'test@example.com', 'password')
        
        # Buat satu set latihan TIU
        self.practice_set = PracticeSet.objects.create(
            title='Latihan TIU Dasar', 
            category='TIU',
            duration_minutes=10
        )
        
        # Buat dua soal untuk set latihan tersebut
        self.question1 = PracticeQuestion.objects.create(set=self.practice_set, text='Berapa 2 + 2?')
        self.option1_correct = PracticeOption.objects.create(question=self.question1, text='4', is_correct=True)
        self.option1_wrong = PracticeOption.objects.create(question=self.question1, text='3', is_correct=False)
        
        self.question2 = PracticeQuestion.objects.create(set=self.practice_set, text='Berapa 5 - 1?')
        self.option2_correct = PracticeOption.objects.create(question=self.question2, text='4', is_correct=True)
        self.option2_wrong = PracticeOption.objects.create(question=self.question2, text='5', is_correct=False)

    def test_finalize_attempt_calculates_correct_score(self):
        """
        Memastikan fungsi finalize_attempt menghitung skor dengan benar.
        Skenario: Jawab 1 benar (skor 5) dan 1 salah (skor 0). Total harus 5.
        """
        # 1. Buat sesi pengerjaan (attempt)
        attempt = services.create_or_get_active_attempt(user=self.user, set_id=self.practice_set.id)

        # 2. Simulasikan pengguna menjawab soal
        services.process_answer(attempt, self.question1, self.option1_correct.id) # Jawab benar
        services.process_answer(attempt, self.question2, self.option2_wrong.id)   # Jawab salah

        # 3. Panggil fungsi yang akan diuji
        finalized_attempt = services.finalize_attempt(attempt)

        # 4. Lakukan Pengecekan (Assertion)
        self.assertEqual(finalized_attempt.score, 5) # Total skor harus 5
        self.assertTrue(finalized_attempt.is_finished)
        self.assertIsNotNone(finalized_attempt.completed_at)

    def test_finalize_tkp_attempt(self):
        """
        Memastikan skor untuk soal TKP dihitung berdasarkan `value` dari opsi.
        Skenario: Jawab soal TKP dengan skor 3 dan 5. Total harus 8.
        """
        # 1. Buat data dummy khusus untuk TKP
        tkp_set = PracticeSet.objects.create(title='Latihan TKP', category='TKP')
        q_tkp1 = PracticeQuestion.objects.create(set=tkp_set, text='Sikap Anda?')
        opt_tkp1 = PracticeOption.objects.create(question=q_tkp1, text='Pilihan A', value=3)
        
        q_tkp2 = PracticeQuestion.objects.create(set=tkp_set, text='Sikap Anda Lainnya?')
        opt_tkp2 = PracticeOption.objects.create(question=q_tkp2, text='Pilihan B', value=5)

        # 2. Buat attempt dan proses jawaban
        attempt = services.create_or_get_active_attempt(user=self.user, set_id=tkp_set.id)
        services.process_answer(attempt, q_tkp1, opt_tkp1.id)
        services.process_answer(attempt, q_tkp2, opt_tkp2.id)

        # 3. Panggil fungsi
        finalized_attempt = services.finalize_attempt(attempt)

        # 4. Pengecekan
        self.assertEqual(finalized_attempt.score, 8) # Total skor harus 3 + 5 = 8