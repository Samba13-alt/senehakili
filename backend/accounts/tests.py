from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()

class AccountsTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.register_url = '/api/auth/register/'
        self.login_url = '/api/auth/login/'
        self.me_url = '/api/auth/me/'

    def test_register_user(self):
        payload = {
            'phone_number': '+22370000000',
            'password': 'Password123!',
            'first_name': 'Amadou',
            'last_name': 'Diallo',
            'region': 'Sikasso'
        }
        response = self.client.post(self.register_url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertEqual(response.data['user']['phone_number'], '+22370000000')

    def test_login_user(self):
        User.objects.create_user(phone_number='+22370000001', password='Password123!')
        response = self.client.post(self.login_url, {'phone_number': '+22370000001', 'password': 'Password123!'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
