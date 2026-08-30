import logging
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.throttling import AnonRateThrottle

from .models import IoTDevice, TelemetryData, DeviceStatus
from .serializers import IoTDeviceSerializer, TelemetryDataSerializer, TelemetryPushSerializer
from integrations.quality import DataQualityEngine
from alerts.engine import SmartAlertEngine

logger = logging.getLogger('senehakili.integrations')

SOIL_MOISTURE_LOW_THRESHOLD = 20.0
SOIL_MOISTURE_HIGH_THRESHOLD = 40.0


class IoTDeviceThrottle(AnonRateThrottle):
    """IoT devices: max 120 readings/minute (1 per 0.5s) per IP — prevents telemetry flooding."""
    rate = '120/minute'


class TelemetryPushView(APIView):
    """
    POST /api/iot/telemetry/
    Hardware-Agnostic Endpoint — authenticated by device_token or device_uid.
    Rate limited: max 120 requests/minute per IP.
    """
    permission_classes = [AllowAny]
    throttle_classes = [IoTDeviceThrottle]

    def post(self, request):
        serializer = TelemetryPushSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning(f"IoT invalid payload from IP {self._get_client_ip(request)}: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        device_token = data.get('device_token')
        device_uid = data.get('device_uid')

        device = None
        if device_token:
            device = IoTDevice.objects.filter(device_token=device_token, is_active=True).first()
        elif device_uid:
            device = IoTDevice.objects.filter(device_uid=device_uid, is_active=True).first()

        if not device:
            return Response({'error': 'Boîtier non trouvé ou jeton d\'authentification invalide.'}, status=status.HTTP_401_UNAUTHORIZED)

        # Determine relay command based on soil moisture
        relay_command = TelemetryData.RelayCommand.IDLE
        soil_pct = data.get('soil_moisture_pct')
        if soil_pct is not None:
            if soil_pct < SOIL_MOISTURE_LOW_THRESHOLD:
                relay_command = TelemetryData.RelayCommand.OPEN
            elif soil_pct > SOIL_MOISTURE_HIGH_THRESHOLD:
                relay_command = TelemetryData.RelayCommand.CLOSE

        # Evaluate Data Quality
        quality = DataQualityEngine.evaluate_quality('soil_moisture_pct', soil_pct)

        # Save telemetry reading
        reading = TelemetryData.objects.create(
            device=device,
            soil_moisture_pct=soil_pct,
            air_temperature_c=data.get('air_temperature_c'),
            air_humidity_pct=data.get('air_humidity_pct'),
            battery_voltage=data.get('battery_voltage'),
            relay_command=relay_command,
            quality_status=quality,
            raw_value=soil_pct,
            raw_unit="%",
            normalized_value=soil_pct,
            normalized_unit="%",
            source_protocol=device.protocol,
        )

        # Update status and last_seen timestamp on device
        device.status = DeviceStatus.ONLINE
        device.last_seen = timezone.now()
        device.save(update_fields=['status', 'last_seen'])

        # Trigger Smart Alert Engine evaluation
        SmartAlertEngine.evaluate_field_telemetry(device, reading)

        # Audit log (non-sensitive)
        logger.info(
            f"Telemetry received | Device: {device.name} | "
            f"Protocol: {device.protocol} | Quality: {quality} | "
            f"Soil: {soil_pct}% | Relay: {relay_command}"
        )

        return Response({
            'status': 'ok',
            'reading_id': reading.id,
            'quality_status': quality,
            'relay_command': relay_command,
            'soil_moisture_pct': soil_pct,
            'message': (
                "Ouvrir l'électrovanne : sol trop sec." if relay_command == TelemetryData.RelayCommand.OPEN
                else ("Fermer l'électrovanne : sol suffisamment humide." if relay_command == TelemetryData.RelayCommand.CLOSE
                      else 'Aucune action requise.')
            )
        }, status=status.HTTP_200_OK)

    @staticmethod
    def _get_client_ip(request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', 'unknown')


class IoTDeviceListView(generics.ListCreateAPIView):
    """
    GET  /api/iot/devices/   → List all IoT devices for the user's fields
    POST /api/iot/devices/   → Register a new hardware device (ESP32, LoRaWAN, MQTT)
    """
    serializer_class = IoTDeviceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return IoTDevice.objects.filter(
            field__farm__owner=self.request.user
        ).select_related('field', 'manufacturer').prefetch_related('telemetry').order_by('-id')


class TelemetryHistoryView(generics.ListAPIView):
    """
    GET /api/iot/devices/<device_id>/readings/
    Returns the last 50 readings for a given device.
    """
    serializer_class = TelemetryDataSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        device_id = self.kwargs['device_id']
        return TelemetryData.objects.filter(
            device_id=device_id,
            device__field__farm__owner=self.request.user,
        ).order_by('-timestamp')[:50]
