from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from farms.models import Farm, Field
from crops.models import Crop, CropCycle
from finance.models import Expense
import datetime

User = get_user_model()

class SyncTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+22370000070', password='Password123!')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.farm = Farm.objects.create(owner=self.user, name="Ferme Sync", region="Bamako")
        self.field = Field.objects.create(farm=self.farm, name="Parcelle Sync 1")
        self.crop = Crop.objects.create(name="Maraîchage")
        self.cycle = CropCycle.objects.create(field=self.field, crop=self.crop, sowing_date=datetime.date.today())

    def test_sync_push_and_pull(self):
        # Push batch offline data
        push_payload = {
            'expenses': [
                {
                    'sync_id': 'uuid-offline-exp-12345',
                    'crop_cycle': self.cycle.id,
                    'category': Expense.Category.SEEDS,
                    'amount_fcfa': 15000,
                    'date': str(datetime.date.today())
                }
            ]
        }
        push_res = self.client.post('/api/sync/push/', push_payload, format='json')
        self.assertEqual(push_res.status_code, status.HTTP_200_OK)
        self.assertEqual(Expense.objects.filter(sync_id='uuid-offline-exp-12345').count(), 1)

        # Re-sending same sync_id should update/be idempotent
        push_res_again = self.client.post('/api/sync/push/', push_payload, format='json')
        self.assertEqual(push_res_again.status_code, status.HTTP_200_OK)
        self.assertEqual(Expense.objects.filter(sync_id='uuid-offline-exp-12345').count(), 1)

        # Pull
        pull_res = self.client.get('/api/sync/pull/')
        self.assertEqual(pull_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(pull_res.data['expenses']), 1)
