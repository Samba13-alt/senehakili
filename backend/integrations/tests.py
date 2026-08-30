"""
SƐ̀NƐHAKILI — Integration Tests for Data Integration Layer
Tests the normalization engine, quality engine, and all protocol adapters.
"""

from django.test import TestCase
from integrations.normalizer import UnitNormalizer
from integrations.quality import DataQualityEngine, QUALITY_VALID, QUALITY_SUSPICIOUS, QUALITY_INVALID, QUALITY_MISSING
from integrations.lorawan_adapter import LoRaWANAdapter
from integrations.mqtt_adapter import MQTTAdapter
from integrations.webhook_adapter import WebhookAdapter


class TestUnitNormalizer(TestCase):

    def test_fahrenheit_to_celsius(self):
        result, unit = UnitNormalizer.normalize_temperature(86.0, '°F')
        self.assertAlmostEqual(result, 30.0, places=1)
        self.assertEqual(unit, '°C')

    def test_kelvin_to_celsius(self):
        result, unit = UnitNormalizer.normalize_temperature(303.15, 'K')
        self.assertAlmostEqual(result, 30.0, places=1)
        self.assertEqual(unit, '°C')

    def test_celsius_passthrough(self):
        result, unit = UnitNormalizer.normalize_temperature(35.0, '°C')
        self.assertEqual(result, 35.0)
        self.assertEqual(unit, '°C')

    def test_kpa_to_pct(self):
        result, unit = UnitNormalizer.normalize_soil_moisture(50.0, 'kPa')
        self.assertEqual(unit, '%')
        self.assertGreaterEqual(result, 0.0)
        self.assertLessEqual(result, 100.0)

    def test_liters_to_m3(self):
        result, unit = UnitNormalizer.normalize_water_volume(1000.0, 'L')
        self.assertAlmostEqual(result, 1.0, places=2)
        self.assertEqual(unit, 'm³')


class TestDataQualityEngine(TestCase):

    def test_valid_soil_moisture(self):
        q = DataQualityEngine.evaluate_quality('soil_moisture_pct', 35.0)
        self.assertEqual(q, QUALITY_VALID)

    def test_invalid_negative_moisture(self):
        q = DataQualityEngine.evaluate_quality('soil_moisture_pct', -10.0)
        self.assertEqual(q, QUALITY_INVALID)

    def test_invalid_over_100_moisture(self):
        q = DataQualityEngine.evaluate_quality('soil_moisture_pct', 110.0)
        self.assertEqual(q, QUALITY_INVALID)

    def test_suspicious_rapid_spike(self):
        q = DataQualityEngine.evaluate_quality('soil_moisture_pct', 90.0, last_value=20.0)
        self.assertEqual(q, QUALITY_SUSPICIOUS)

    def test_valid_temperature(self):
        q = DataQualityEngine.evaluate_quality('air_temperature_c', 32.0)
        self.assertEqual(q, QUALITY_VALID)

    def test_invalid_extreme_temperature(self):
        q = DataQualityEngine.evaluate_quality('air_temperature_c', 180.0)
        self.assertEqual(q, QUALITY_INVALID)

    def test_none_returns_missing(self):
        q = DataQualityEngine.evaluate_quality('soil_moisture_pct', None)
        self.assertEqual(q, QUALITY_MISSING)


class TestLoRaWANAdapter(TestCase):

    def test_parse_ttn_payload_fahrenheit(self):
        adapter = LoRaWANAdapter()
        raw = {
            "end_device_ids": {"device_id": "LORA-TEST-001"},
            "uplink_message": {
                "decoded_payload": {
                    "soil_moisture": 22.0,
                    "temp": 86.0,
                    "temp_unit": "°F",
                    "battery": 90
                }
            }
        }
        norm = adapter.parse_payload(raw)
        self.assertEqual(norm.device_uid, "LORA-TEST-001")
        self.assertEqual(norm.source_protocol, "LORAWAN")
        self.assertAlmostEqual(norm.air_temperature_c, 30.0, places=1)  # 86°F → 30°C
        self.assertEqual(norm.soil_moisture_pct, 22.0)
        self.assertEqual(norm.quality_status, QUALITY_VALID)


class TestMQTTAdapter(TestCase):

    def test_parse_mqtt_payload(self):
        adapter = MQTTAdapter()
        raw = {
            "device_uid": "MQTT-SENS-002",
            "moisture": 38.0,
            "temperature": 34.0,
            "battery": 88
        }
        norm = adapter.parse_payload(raw)
        self.assertEqual(norm.device_uid, "MQTT-SENS-002")
        self.assertEqual(norm.source_protocol, "MQTT")
        self.assertEqual(norm.soil_moisture_pct, 38.0)
        self.assertEqual(norm.quality_status, QUALITY_VALID)


class TestWebhookAdapter(TestCase):

    def test_parse_generic_webhook_payload(self):
        adapter = WebhookAdapter()
        raw = {
            "station_id": "AGRI-STATION-007",
            "vwc": 28.0,
            "temp_c": 32.5,
            "humidity": 44,
            "battery": 95
        }
        norm = adapter.parse_payload(raw)
        self.assertEqual(norm.device_uid, "AGRI-STATION-007")
        self.assertEqual(norm.source_protocol, "WEBHOOK")
        self.assertEqual(norm.soil_moisture_pct, 28.0)
        self.assertEqual(norm.quality_status, QUALITY_VALID)
