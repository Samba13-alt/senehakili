from rest_framework import viewsets, views, permissions, exceptions
from rest_framework.response import Response
from django.db.models import Sum
from .models import Expense, Income
from .serializers import ExpenseSerializer, IncomeSerializer
from farms.models import Farm, Field

class ExpenseViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Expense.objects.filter(crop_cycle__field__farm__owner=self.request.user)

    def perform_create(self, serializer):
        crop_cycle = serializer.validated_data['crop_cycle']
        if crop_cycle.field.farm.owner != self.request.user:
            raise exceptions.PermissionDenied("Acces refuse.")
        serializer.save()


class IncomeViewSet(viewsets.ModelViewSet):
    serializer_class = IncomeSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Income.objects.filter(crop_cycle__field__farm__owner=self.request.user)

    def perform_create(self, serializer):
        crop_cycle = serializer.validated_data['crop_cycle']
        if crop_cycle.field.farm.owner != self.request.user:
            raise exceptions.PermissionDenied("Acces refuse.")
        serializer.save()


class FinanceSummaryView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        user_farms = Farm.objects.filter(owner=request.user)
        total_area_ha = sum(f.area_ha for f in user_farms) or 1.0

        expenses = Expense.objects.filter(crop_cycle__field__farm__owner=request.user)
        incomes = Income.objects.filter(crop_cycle__field__farm__owner=request.user)

        total_expenses = expenses.aggregate(total=Sum('amount_fcfa'))['total'] or 0.0
        total_incomes = incomes.aggregate(total=Sum('total_amount_fcfa'))['total'] or 0.0
        net_profit = total_incomes - total_expenses

        cost_per_ha = total_expenses / total_area_ha

        # Category breakdown
        category_breakdown = {}
        for cat_choice in Expense.Category.choices:
            code, label = cat_choice
            cat_sum = expenses.filter(category=code).aggregate(total=Sum('amount_fcfa'))['total'] or 0.0
            if cat_sum > 0:
                category_breakdown[label] = cat_sum

        return Response({
            'currency': 'FCFA',
            'total_farms': user_farms.count(),
            'total_area_ha': total_area_ha,
            'total_expenses_fcfa': round(total_expenses, 2),
            'total_incomes_fcfa': round(total_incomes, 2),
            'net_profit_fcfa': round(net_profit, 2),
            'cost_per_hectare_fcfa': round(cost_per_ha, 2),
            'expense_categories_breakdown': category_breakdown
        })
