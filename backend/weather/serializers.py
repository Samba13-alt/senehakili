from rest_framework import serializers
from .models import WeatherData

class WeatherDataSerializer(serializers.ModelSerializer):
    farm_name = serializers.ReadOnlyField(source='farm.name')

    class Meta:
        model = WeatherData
        fields = ('id', 'farm', 'farm_name', 'temperature', 'humidity', 'rainfall_mm', 'wind_speed_kmh', 'weather_condition', 'forecast_date', 'created_at')
        read_only_fields = ('id', 'created_at')
