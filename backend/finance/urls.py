from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import ExpenseViewSet, IncomeViewSet, FinanceSummaryView

router = DefaultRouter()
router.register(r'expenses', ExpenseViewSet, basename='expense')
router.register(r'incomes', IncomeViewSet, basename='income')

urlpatterns = [
    path('summary/', FinanceSummaryView.as_view(), name='finance_summary'),
] + router.urls
