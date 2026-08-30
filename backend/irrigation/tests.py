from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from farms.models import Farm, Field
from crops.models import Crop, CropCycle
import datetime

User = get_user_model()

class IrrigationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+22370000050', password='Password123!')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        
        self.farm = Farm.objects.create(owner=self.user, name="Ferme Irrig", region="Ségou")
        self.field = Field.objects.create(farm=self.farm, name="Parcelle Irrig 1", soil_type=Field.SoilType.SANDY)
        self.crop = Crop.objects.create(name="Riz Irrig", water_need_mm_per_day=8.0)
        CropCycle.objects.create(field=self.field, crop=self.crop, sowing_date=datetime.date.today())

    def test_recommendation_endpoint(self):
        res = self.client.get(f'/api/irrigation/recommendation/?field_id={self.field.id}&moisture=18.5')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn('status_code', res.data)
        self.assertIn('recommendation_title', res.data)
