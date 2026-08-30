from rest_framework import serializers
from .models import Crop, CropCycle

class CropSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crop
        fields = '__all__'

class CropCycleSerializer(serializers.ModelSerializer):
    crop_name = serializers.ReadOnlyField(source='crop.name')
    field_name = serializers.ReadOnlyField(source='field.name')
    farm_name = serializers.ReadOnlyField(source='field.farm.name')

    class Meta:
        model = CropCycle
        fields = (
            'id', 'field', 'field_name', 'farm_name', 'crop', 'crop_name',
            'sowing_date', 'expected_harvest_date', 'actual_harvest_date',
            'status', 'notes', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')
