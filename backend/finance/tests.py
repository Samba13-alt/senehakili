from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from farms.models import Farm, Field
from crops.models import Crop, CropCycle
from finance.models import Expense, Income
import datetime

User = get_user_model()

class FinanceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+22370000060', password='Password123!')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.farm = Farm.objects.create(owner=self.user, name="Ferme Finance", region="Koutiala", area_ha=10.0)
        self.field = Field.objects.create(farm=self.farm, name="Parcelle 1", area_ha=5.0)
        self.crop = Crop.objects.create(name="Coton", water_need_mm_per_day=6.0)
        self.cycle = CropCycle.objects.create(field=self.field, crop=self.crop, sowing_date=datetime.date.today())

    def test_expense_and_income_and_summary(self):
        # Create Expense
        exp_res = self.client.post('/api/finance/expenses/', {
            'crop_cycle': self.cycle.id,
            'category': Expense.Category.FERTILIZER_NPK,
            'amount_fcfa': 120000,
            'date': str(datetime.date.today())
        })
        self.assertEqual(exp_res.status_code, status.HTTP_201_CREATED)

        # Create Income
        inc_res = self.client.post('/api/finance/incomes/', {
            'crop_cycle': self.cycle.id,
            'buyer_name': 'CMDT',
            'quantity_kg': 1000,
            'unit_price_fcfa': 300,
            'total_amount_fcfa': 300000,
            'date': str(datetime.date.today())
        })
        self.assertEqual(inc_res.status_code, status.HTTP_201_CREATED)

        # Check Summary
        sum_res = self.client.get('/api/finance/summary/')
        self.assertEqual(sum_res.status_code, status.HTTP_200_OK)
        self.assertEqual(sum_res.data['total_expenses_fcfa'], 120000.0)
        self.assertEqual(sum_res.data['total_incomes_fcfa'], 300000.0)
        self.assertEqual(sum_res.data['net_profit_fcfa'], 180000.0)
