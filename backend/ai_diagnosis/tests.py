import io
from PIL import Image
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

from ai_diagnosis.ml_engine import PlantVisionEngine
from ai_diagnosis.disease_db import MALI_CROP_DISEASE_DB
from ai_diagnosis.models import ChatMessage
from ai_diagnosis.assistant_engine import HakiliAssistantEngine

User = get_user_model()


class VisionAiDiagnosisTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+22370000080', password='Password123!')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def _create_sample_image(self):
        file = io.BytesIO()
        img = Image.new('RGB', (300, 300), color=(80, 150, 40))
        img.save(file, 'jpeg')
        file.seek(0)
        file.name = 'sample_leaf.jpg'
        return file

    def test_vision_engine_direct_analysis(self):
        sample_img = self._create_sample_image()
        result = PlantVisionEngine.analyze_leaf_image(sample_img, 'Maïs')

        self.assertEqual(result['crop_type'], 'maize')
        self.assertIn(result['severity_level'], ['FAIBLE', 'MODÉRÉ', 'SÉVÈRE'])
        self.assertGreater(result['confidence_score'], 0.70)
        self.assertGreaterEqual(result['affected_area_pct'], 5.0)
        self.assertTrue(len(result['detected_disease']) > 0)
        self.assertTrue(len(result['treatment_recommendation']) > 0)

    def test_diagnose_api_with_image(self):
        sample_img = self._create_sample_image()
        res = self.client.post('/api/ai/diagnose/', {'crop_type': 'Maïs', 'image': sample_img}, format='multipart')

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn('detected_disease', res.data)
        self.assertIn('confidence_score', res.data)
        self.assertIn('affected_area_pct', res.data)
        self.assertIn('severity_level', res.data)
        self.assertIn('treatment_recommendation', res.data)

    def test_all_mali_crops_supported(self):
        crops = ['Maïs', 'Riz', 'Coton', 'Tomate']
        for crop in crops:
            res = self.client.post('/api/ai/diagnose/', {'crop_type': crop}, format='json')
            self.assertEqual(res.status_code, status.HTTP_200_OK, f"Failed for crop {crop}")
            self.assertIn('detected_disease', res.data)

    def test_diagnosis_history(self):
        self.client.post('/api/ai/diagnose/', {'crop_type': 'Riz'}, format='json')
        res = self.client.get('/api/ai/history/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        items = res.data.get('results', res.data)
        self.assertGreater(len(items), 0)
        self.assertIn('affected_area_pct', items[0])

    def test_unauthenticated_diagnose_blocked(self):
        unauth_client = APIClient()
        res = unauth_client.post('/api/ai/diagnose/', {'crop_type': 'Maïs'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class HakiliAssistantChatTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+22370000088', password='Password123!')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_french_irrigation_prompt(self):
        res = self.client.post('/api/ai/chat/', {
            'prompt': 'Combien de temps dois-je irriguer ?',
            'language': 'fr'
        }, format='json')

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['sender'], 'assistant')
        self.assertIn('irrigation', res.data['message'].lower())

    def test_bambara_fertilizer_prompt(self):
        res = self.client.post('/api/ai/chat/', {
            'prompt': 'NPK ni Urée di-cogo',
            'language': 'bm'
        }, format='json')

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn('Bamanankan', res.data['message'])

    def test_chat_history_and_clear(self):
        self.client.post('/api/ai/chat/', {'prompt': 'Question 1', 'language': 'fr'}, format='json')
        self.client.post('/api/ai/chat/', {'prompt': 'Question 2', 'language': 'fr'}, format='json')

        res_hist = self.client.get('/api/ai/chat/history/')
        self.assertEqual(res_hist.status_code, status.HTTP_200_OK)
        items = res_hist.data.get('results', res_hist.data)
        self.assertEqual(len(items), 4)  # 2 user questions + 2 assistant responses

        res_clear = self.client.post('/api/ai/chat/clear/')
        self.assertEqual(res_clear.status_code, status.HTTP_200_OK)
        self.assertEqual(ChatMessage.objects.filter(user=self.user).count(), 0)
