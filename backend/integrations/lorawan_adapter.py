"""
SƐ̀NƐHAKILI — LoRaWAN Integration Adapter
Converts incoming webhooks from The Things Network (TTN), ChirpStack, or Milesight LoRaWAN Gateways
into normalized SƐ̀NƐHAKILI telemetry objects.
"""

from typing import Dict, Any
from .base import BaseConnector, NormalizedReading
from .normalizer import UnitNormalizer
from .quality import DataQualityEngine


class LoRaWANAdapter(BaseConnector):

    def __init__(self):
        super().__init__(connector_name="LoRaWAN Adapter", protocol="LORAWAN")

    def parse_payload(self, raw_data: Dict[str, Any]) -> NormalizedReading:
        """
        Supports TTN v3 & ChirpStack Webhook JSON Formats:
        - TTN format: raw_data["end_device_ids"]["device_id"], raw_data["uplink_message"]["decoded_payload"]
        - ChirpStack format: raw_data["deviceInfo"]["devEui"], raw_data["object"]
        """
        device_uid = "LORAWAN-UNKNOWN"
        payload = {}

        # 1. Detect TTN v3 payload
        if "end_device_ids" in raw_data:
            device_uid = raw_data["end_device_ids"].get("device_id", "TTN-DEV")
            payload = raw_data.get("uplink_message", {}).get("decoded_payload", {})
        # 2. Detect ChirpStack payload
        elif "deviceInfo" in raw_data:
            device_uid = raw_data["deviceInfo"].get("devEui", "CHIRP-DEV")
            payload = raw_data.get("object", {})
        # 3. Direct JSON payload
        else:
            device_uid = raw_data.get("device_uid", raw_data.get("devEui", "LORA-DEV"))
            payload = raw_data.get("decoded_payload", raw_data)

        # Extract metrics
        raw_moisture = payload.get("soil_moisture", payload.get("soil_moisture_pct", payload.get("moisture", 0.0)))
        raw_temp = payload.get("temperature", payload.get("temp", payload.get("air_temperature_c", 30.0)))
        temp_unit = payload.get("temp_unit", "°C")
        battery = payload.get("battery", payload.get("battery_pct", 100.0))

        # Normalize units
        norm_temp, norm_temp_unit = UnitNormalizer.normalize_temperature(float(raw_temp), temp_unit)
        norm_moisture, norm_m_unit = UnitNormalizer.normalize_soil_moisture(float(raw_moisture), "%")

        reading = NormalizedReading(
            device_uid=str(device_uid),
            sensor_type="MULTI",
            raw_value=float(raw_moisture),
            raw_unit="%",
            normalized_value=norm_moisture,
            normalized_unit=norm_m_unit,
            quality_status="VALID",
            battery_pct=float(battery),
            air_temperature_c=norm_temp,
            soil_moisture_pct=norm_moisture,
            source_protocol="LORAWAN",
            raw_payload=raw_data
        )

        reading.quality_status = self.validate_reading(reading)
        return reading

    def validate_reading(self, reading: NormalizedReading) -> str:
        return DataQualityEngine.evaluate_quality('soil_moisture_pct', reading.soil_moisture_pct)
