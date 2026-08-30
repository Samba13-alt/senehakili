from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from farms.models import Farm, Field

User = get_user_model()

class FarmsTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(phone_number='+22370000010', password='Password123!')
        self.user2 = User.objects.create_user(phone_number='+22370000020', password='Password123!')
        
        self.client1 = APIClient()
        self.client1.force_authenticate(user=self.user1)

        self.client2 = APIClient()
        self.client2.force_authenticate(user=self.user2)

    def test_create_farm_and_field(self):
        farm_res = self.client1.post('/api/farms/farms/', {
            'name': 'Ferme Koutiala 1',
            'region': 'Sikasso',
            'circle': 'Koutiala',
            'area_ha': 5.0
        })
        self.assertEqual(farm_res.status_code, status.HTTP_201_CREATED)
        farm_id = farm_res.data['id']

        field_res = self.client1.post('/api/farms/fields/', {
            'farm': farm_id,
            'name': 'Parcelle Maïs A',
            'area_ha': 2.5,
            'soil_type': Field.SoilType.LOAMY
        })
        self.assertEqual(field_res.status_code, status.HTTP_201_CREATED)

    def test_user_cannot_access_other_user_farms(self):
        farm = Farm.objects.create(owner=self.user1, name="Ferme User 1", region="Ségou")
        
        # User 2 tries to list farms
        res = self.client2.get('/api/farms/farms/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data['results']), 0)
