from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

from farms.models import Farm
from iot.models import IoTDevice, TelemetryData, DataQuality, Field
from alerts.models import Alert, DevicePushToken
from alerts.engine import SmartAlertEngine
from alerts.push_service import PushNotificationService

User = get_user_model()


class AlertsPushNotificationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+22370000099', password='Password123!')
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.farm = Farm.objects.create(name='Ferme Test Koulikoro', owner=self.user, region='Koulikoro')
        self.field = Field.objects.create(farm=self.farm, name='Parcelle Coton', area_ha=2.0)
        self.device = IoTDevice.objects.create(
            device_uid='test-device-id-999',
            name='Sonde Sol Test',
            field=self.field,
            protocol='HTTP'
        )

    def test_register_device_push_token(self):
        res = self.client.post('/api/alerts/register-device/', {
            'token': 'fcm-token-test-123456789',
            'platform': 'android'
        }, format='json')

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertTrue(DevicePushToken.objects.filter(user=self.user, token='fcm-token-test-123456789').exists())

    def test_unread_count_endpoint(self):
        Alert.objects.create(farm=self.farm, title='Alerte 1', message='Message 1', is_read=False)
        Alert.objects.create(farm=self.farm, title='Alerte 2', message='Message 2', is_read=True)

        res = self.client.get('/api/alerts/unread-count/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['unread_count'], 1)

    def test_push_service_simulation(self):
        DevicePushToken.objects.create(user=self.user, token='token-sim-1', platform='web')
        dispatched_count = PushNotificationService.send_push_to_user(
            user=self.user,
            title='Test Push',
            message='Ceci est un test de notification push.'
        )
        self.assertEqual(dispatched_count, 1)

    def test_smart_alert_engine_triggers_push(self):
        DevicePushToken.objects.create(user=self.user, token='token-sim-2', platform='android')

        reading = TelemetryData.objects.create(
            device=self.device,
            soil_moisture_pct=12.0,  # Low moisture < 20%
            quality_status=DataQuality.VALID
        )

        SmartAlertEngine.evaluate_field_telemetry(self.device, reading)

        # Check alert was created
        alert = Alert.objects.filter(farm=self.farm, alert_type=Alert.AlertType.MOISTURE_LOW).first()
        self.assertIsNotNone(alert)
        self.assertIn('Sol sec', alert.title)
