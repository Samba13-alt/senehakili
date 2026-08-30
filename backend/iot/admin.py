from django.contrib import admin
from .models import IoTDevice, TelemetryData


@admin.register(IoTDevice)
class IoTDeviceAdmin(admin.ModelAdmin):
    list_display = ['name', 'field', 'sensor_type', 'is_active', 'last_seen']
    list_filter = ['sensor_type', 'is_active']
    readonly_fields = ['device_token', 'created_at', 'last_seen']


@admin.register(TelemetryData)
class TelemetryDataAdmin(admin.ModelAdmin):
    list_display = ['device', 'soil_moisture_pct', 'air_temperature_c', 'air_humidity_pct', 'relay_command', 'timestamp']
    list_filter = ['relay_command', 'timestamp']
    readonly_fields = ['timestamp']
