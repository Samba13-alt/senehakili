from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from farms.models import Farm

User = get_user_model()

class WeatherTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+22370000040', password='Password123!')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        self.farm = Farm.objects.create(owner=self.user, name="Ferme Sikasso Météo", region="Sikasso")

    def test_get_forecast(self):
        res = self.client.get(f'/api/weather/forecast/?farm_id={self.farm.id}')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn('forecast', res.data)
