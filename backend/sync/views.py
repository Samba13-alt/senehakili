import datetime
from rest_framework import views, permissions, status
from rest_framework.response import Response
from finance.models import Expense, Income
from finance.serializers import ExpenseSerializer, IncomeSerializer
from farms.models import Farm, Field
from farms.serializers import FarmSerializer, FieldSerializer
from crops.models import CropCycle
from crops.serializers import CropCycleSerializer

class SyncPushView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        """
        Accepts offline queue batch items from mobile app.
        Structure:
        {
          "expenses": [{ "sync_id": "...", "crop_cycle": 1, "category": "seeds", "amount_fcfa": 15000, "date": "2026-08-25" }],
          "incomes": [{ "sync_id": "...", "crop_cycle": 1, "total_amount_fcfa": 50000, "date": "2026-08-28" }]
        }
        """
        data = request.data
        processed_expenses = 0
        processed_incomes = 0

        # Expenses sync
        expenses_payload = data.get('expenses', [])
        for item in expenses_payload:
            sync_id = item.get('sync_id')
            if not sync_id:
                continue
            crop_cycle_id = item.get('crop_cycle')
            try:
                cycle = CropCycle.objects.get(id=crop_cycle_id, field__farm__owner=request.user)
                Expense.objects.update_or_create(
                    sync_id=sync_id,
                    defaults={
                        'crop_cycle': cycle,
                        'category': item.get('category', Expense.Category.OTHER),
                        'description': item.get('description', ''),
                        'amount_fcfa': item.get('amount_fcfa', 0.0),
                        'date': item.get('date', datetime.date.today())
                    }
                )
                processed_expenses += 1
            except CropCycle.DoesNotExist:
                continue

        # Incomes sync
        incomes_payload = data.get('incomes', [])
        for item in incomes_payload:
            sync_id = item.get('sync_id')
            if not sync_id:
                continue
            crop_cycle_id = item.get('crop_cycle')
            try:
                cycle = CropCycle.objects.get(id=crop_cycle_id, field__farm__owner=request.user)
                Income.objects.update_or_create(
                    sync_id=sync_id,
                    defaults={
                        'crop_cycle': cycle,
                        'buyer_name': item.get('buyer_name', ''),
                        'quantity_kg': item.get('quantity_kg', 0.0),
                        'unit_price_fcfa': item.get('unit_price_fcfa', 0.0),
                        'total_amount_fcfa': item.get('total_amount_fcfa', 0.0),
                        'date': item.get('date', datetime.date.today())
                    }
                )
                processed_incomes += 1
            except CropCycle.DoesNotExist:
                continue

        return Response({
            'status': 'success',
            'synced_at': datetime.datetime.now().isoformat(),
            'processed': {
                'expenses': processed_expenses,
                'incomes': processed_incomes
            }
        })


class SyncPullView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        """
        Pull all server data owned by user.
        """
        farms = Farm.objects.filter(owner=request.user)
        fields = Field.objects.filter(farm__owner=request.user)
        cycles = CropCycle.objects.filter(field__farm__owner=request.user)
        expenses = Expense.objects.filter(crop_cycle__field__farm__owner=request.user)
        incomes = Income.objects.filter(crop_cycle__field__farm__owner=request.user)

        return Response({
            'synced_at': datetime.datetime.now().isoformat(),
            'farms': FarmSerializer(farms, many=True).data,
            'fields': FieldSerializer(fields, many=True).data,
            'crop_cycles': CropCycleSerializer(cycles, many=True).data,
            'expenses': ExpenseSerializer(expenses, many=True).data,
            'incomes': IncomeSerializer(incomes, many=True).data,
        })
