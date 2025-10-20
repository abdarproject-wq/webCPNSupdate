# Di dalam tryouts/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from .models import Tryout, Attempt, Question, AttemptAnswer
from .services import finalize_attempt

class TryoutServicesTest(TestCase):

    def setUp(self):
        # setUp berjalan sebelum setiap tes.
        # Kita siapkan data dummy di sini.
        self.user = User.objects.create_user('testuser', 'test@example.com', 'password')
        self.tryout = Tryout.objects.create(title='Tryout Uji Coba')
        self.question1 = Question.objects.create(tryout=self.tryout, category='TIU', is_tkp=False, text='1+1?')
        self.question2 = Question.objects.create(tryout=self.tryout, category='TWK', is_tkp=False, text='Siapa presiden pertama?')
        
        self.attempt = Attempt.objects.create(user=self.user, tryout=self.tryout)
        
        # Buat jawaban dummy
        # Anggap user menjawab soal pertama dengan benar (skor 5)
        AttemptAnswer.objects.create(attempt=self.attempt, question=self.question1, score_awarded=5)
        # Anggap user menjawab soal kedua dengan salah (skor 0)
        AttemptAnswer.objects.create(attempt=self.attempt, question=self.question2, score_awarded=0)

    def test_finalize_attempt_calculates_correct_score(self):
        """
        Tes ini akan memeriksa apakah fungsi finalize_attempt
        menghitung total skor dengan benar.
        """
        # Panggil fungsi yang ingin kita uji pada data dummy yang sudah disiapkan
        finalized_attempt = finalize_attempt(self.attempt)
        
        # Periksa hasilnya (Assertion)
        # 1. Harusnya total skor adalah 5 (dari 5 + 0)
        self.assertEqual(finalized_attempt.score, 5)
        
        # 2. Harusnya status attempt menjadi sudah selesai
        self.assertTrue(finalized_attempt.is_finished)
        
        # 3. Harusnya waktu selesai sudah tercatat (tidak kosong)
        self.assertIsNotNone(finalized_attempt.completed_at)