from rest_framework import serializers
from .models import IoTDevice, TelemetryData, Manufacturer


class ManufacturerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = ['id', 'name', 'website', 'country']


class TelemetryDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = TelemetryData
        fields = [
            'id', 'soil_moisture_pct', 'air_temperature_c',
            'air_humidity_pct', 'relay_command', 'battery_voltage',
            'quality_status', 'raw_value', 'raw_unit',
            'normalized_value', 'normalized_unit', 'source_protocol',
            'timestamp',
        ]
        read_only_fields = ['id', 'timestamp', 'relay_command']


class TelemetryPushSerializer(serializers.Serializer):
    """Used by hardware devices when posting sensor readings."""
    device_token = serializers.UUIDField(required=False)
    device_uid = serializers.CharField(required=False)
    soil_moisture_pct = serializers.FloatField(required=False, allow_null=True)
    air_temperature_c = serializers.FloatField(required=False, allow_null=True)
    air_humidity_pct = serializers.FloatField(required=False, allow_null=True)
    battery_voltage = serializers.FloatField(required=False, allow_null=True)


class IoTDeviceSerializer(serializers.ModelSerializer):
    latest_reading = serializers.SerializerMethodField()
    field_name = serializers.CharField(source='field.name', read_only=True)
    manufacturer_name = serializers.CharField(source='manufacturer.name', read_only=True, default="Générique")

    class Meta:
        model = IoTDevice
        fields = [
            'id', 'device_token', 'device_uid', 'name', 'field', 'field_name',
            'manufacturer', 'manufacturer_name', 'sensor_type', 'protocol',
            'status', 'battery_pct', 'firmware_version',
            'location_description', 'is_active', 'last_seen', 'latest_reading',
        ]
        read_only_fields = ['id', 'device_token', 'is_active', 'last_seen']

    def get_latest_reading(self, obj):
        latest = obj.telemetry.first()
        if latest:
            return TelemetryDataSerializer(latest).data
        return None
