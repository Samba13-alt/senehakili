from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from farms.models import Farm, Field
from iot.models import IoTDevice, TelemetryData

User = get_user_model()


class IoTTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+22370000090', password='Password123!')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.farm = Farm.objects.create(owner=self.user, name='Ferme IoT', region='Ségou')
        self.field = Field.objects.create(farm=self.farm, name='Parcelle Capteur A', area_ha=1.5)
        self.device = IoTDevice.objects.create(
            field=self.field,
            name='ESP32-A01',
            sensor_type=IoTDevice.SensorType.MULTI,
        )

    def test_list_iot_devices(self):
        res = self.client.get('/api/iot/devices/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data['results']), 1)

    def test_telemetry_push_dry_soil_triggers_open(self):
        """Soil moisture < 20% should trigger relay OPEN (irrigation ON)."""
        payload = {
            'device_token': str(self.device.device_token),
            'soil_moisture_pct': 12.5,
            'air_temperature_c': 36.0,
            'air_humidity_pct': 28.0,
        }
        res = self.client.post('/api/iot/telemetry/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['relay_command'], TelemetryData.RelayCommand.OPEN)

    def test_telemetry_push_wet_soil_triggers_close(self):
        """Soil moisture > 40% should trigger relay CLOSE (irrigation OFF)."""
        payload = {
            'device_token': str(self.device.device_token),
            'soil_moisture_pct': 48.0,
            'air_temperature_c': 28.0,
        }
        res = self.client.post('/api/iot/telemetry/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['relay_command'], TelemetryData.RelayCommand.CLOSE)

    def test_invalid_device_token_rejected(self):
        payload = {
            'device_token': '00000000-0000-0000-0000-000000000000',
            'soil_moisture_pct': 20.0,
        }
        res = self.client.post('/api/iot/telemetry/', payload, format='json')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_telemetry_history(self):
        TelemetryData.objects.create(device=self.device, soil_moisture_pct=25.0)
        TelemetryData.objects.create(device=self.device, soil_moisture_pct=30.0)
        res = self.client.get(f'/api/iot/devices/{self.device.id}/readings/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data['results']), 2)
