from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from farms.models import Farm, Field
from crops.models import Crop, CropCycle
import datetime

User = get_user_model()

class CropsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+22370000030', password='Password123!')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.farm = Farm.objects.create(owner=self.user, name="Ferme Test", region="Sikasso")
        self.field = Field.objects.create(farm=self.farm, name="Parcelle 1", area_ha=2.0)
        self.crop = Crop.objects.create(name="Maïs Test", water_need_mm_per_day=5.0)

    def test_create_crop_cycle(self):
        res = self.client.post('/api/crops/crop-cycles/', {
            'field': self.field.id,
            'crop': self.crop.id,
            'sowing_date': str(datetime.date.today()),
            'status': CropCycle.Status.ACTIVE
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['crop_name'], 'Maïs Test')
