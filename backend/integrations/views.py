"""
SƐ̀NƐHAKILI — Universal Data Ingestion API View
POST /api/v1/integrations/ingest/

Accepts sensor data from any hardware protocol (LoRaWAN, MQTT, Webhooks, custom manufacturers)
and routes them through the SƐ̀NƐHAKILI normalization + quality pipeline.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.utils import timezone

from iot.models import IoTDevice, TelemetryData, DeviceStatus
from alerts.engine import SmartAlertEngine


PROTOCOL_ADAPTER_MAP = {
    'lorawan': 'integrations.lorawan_adapter.LoRaWANAdapter',
    'mqtt':    'integrations.mqtt_adapter.MQTTAdapter',
    'webhook': 'integrations.webhook_adapter.WebhookAdapter',
    'http':    None,  # Native ESP32 HTTP handled by /api/iot/telemetry/
}


class UniversalIngestView(APIView):
    """
    POST /api/v1/integrations/ingest/
    Accepts any hardware vendor payload and converts it via protocol-specific adapter.

    Request Body:
    {
        "protocol": "lorawan",       # lorawan | mqtt | webhook
        "device_uid": "LORA-DEV-01",
        "payload": { ...raw vendor JSON... }
    }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        protocol = str(request.data.get('protocol', 'webhook')).lower()
        device_uid = request.data.get('device_uid', '')
        raw_payload = request.data.get('payload', request.data)

        # Resolve correct adapter
        adapter = self._get_adapter(protocol)
        if adapter is None and protocol not in ['http']:
            return Response(
                {'error': f'Protocol "{protocol}" not supported. Use: lorawan, mqtt, webhook, http.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Parse & normalize via adapter
        norm = adapter.parse_payload(raw_payload)
        if not norm.device_uid and device_uid:
            norm.device_uid = device_uid

        # Lookup device by device_uid across all manufacturers
        device = IoTDevice.objects.filter(device_uid=norm.device_uid, is_active=True).first()
        if not device:
            return Response(
                {'error': f'No active device found with device_uid="{norm.device_uid}". Register device first.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Determine relay logic
        relay = TelemetryData.RelayCommand.IDLE
        if norm.soil_moisture_pct is not None:
            if norm.soil_moisture_pct < 20.0:
                relay = TelemetryData.RelayCommand.OPEN
            elif norm.soil_moisture_pct > 40.0:
                relay = TelemetryData.RelayCommand.CLOSE

        reading = TelemetryData.objects.create(
            device=device,
            soil_moisture_pct=norm.soil_moisture_pct,
            air_temperature_c=norm.air_temperature_c,
            air_humidity_pct=norm.air_humidity_pct,
            battery_voltage=norm.battery_pct,
            relay_command=relay,
            quality_status=norm.quality_status,
            raw_value=norm.raw_value,
            raw_unit=norm.raw_unit,
            normalized_value=norm.normalized_value,
            normalized_unit=norm.normalized_unit,
            source_protocol=protocol.upper(),
        )

        device.status = DeviceStatus.ONLINE
        device.last_seen = timezone.now()
        device.save(update_fields=['status', 'last_seen'])

        SmartAlertEngine.evaluate_field_telemetry(device, reading)

        return Response({
            'status': 'ok',
            'protocol': protocol.upper(),
            'device_uid': norm.device_uid,
            'device_name': device.name,
            'reading_id': reading.id,
            'quality_status': norm.quality_status,
            'relay_command': relay,
            'normalized': {
                'soil_moisture_pct': norm.soil_moisture_pct,
                'air_temperature_c': norm.air_temperature_c,
                'air_humidity_pct': norm.air_humidity_pct,
                'battery_pct': norm.battery_pct,
            }
        }, status=status.HTTP_200_OK)

    def _get_adapter(self, protocol: str):
        import importlib
        map_ = {
            'lorawan': ('integrations.lorawan_adapter', 'LoRaWANAdapter'),
            'mqtt':    ('integrations.mqtt_adapter', 'MQTTAdapter'),
            'webhook': ('integrations.webhook_adapter', 'WebhookAdapter'),
        }
        if protocol not in map_:
            return None
        module_path, class_name = map_[protocol]
        module = importlib.import_module(module_path)
        return getattr(module, class_name)()
