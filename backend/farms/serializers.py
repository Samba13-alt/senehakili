from rest_framework import serializers
from .models import Farm, Field

class FieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = Field
        fields = ('id', 'farm', 'name', 'area_ha', 'soil_type', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

class FarmSerializer(serializers.ModelSerializer):
    fields = FieldSerializer(many=True, read_only=True)
    fields_count = serializers.IntegerField(source='fields.count', read_only=True)

    class Meta:
        model = Farm
        fields = (
            'id', 'owner', 'name', 'region', 'circle', 'commune', 'village',
            'latitude', 'longitude', 'area_ha', 'farm_type', 'irrigation_type',
            'fields', 'fields_count', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'owner', 'created_at', 'updated_at')
