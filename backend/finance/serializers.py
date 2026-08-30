from rest_framework import serializers
from .models import Expense, Income

class ExpenseSerializer(serializers.ModelSerializer):
    crop_name = serializers.ReadOnlyField(source='crop_cycle.crop.name')
    field_name = serializers.ReadOnlyField(source='crop_cycle.field.name')
    category_display = serializers.ReadOnlyField(source='get_category_display')

    class Meta:
        model = Expense
        fields = ('id', 'crop_cycle', 'crop_name', 'field_name', 'category', 'category_display', 'description', 'amount_fcfa', 'date', 'sync_id', 'created_at')
        read_only_fields = ('id', 'created_at')

class IncomeSerializer(serializers.ModelSerializer):
    crop_name = serializers.ReadOnlyField(source='crop_cycle.crop.name')
    field_name = serializers.ReadOnlyField(source='crop_cycle.field.name')

    class Meta:
        model = Income
        fields = ('id', 'crop_cycle', 'crop_name', 'field_name', 'buyer_name', 'quantity_kg', 'unit_price_fcfa', 'total_amount_fcfa', 'date', 'sync_id', 'created_at')
        read_only_fields = ('id', 'created_at')
