"""
SƐ̀NƐHAKILI — Generic Webhook Adapter
Receives external data pushes from third-party manufacturers, weather stations, or smart irrigation hubs via REST API / Webhooks.
"""

from typing import Dict, Any
from .base import BaseConnector, NormalizedReading
from .normalizer import UnitNormalizer
from .quality import DataQualityEngine


class WebhookAdapter(BaseConnector):

    def __init__(self):
        super().__init__(connector_name="Generic Webhook Adapter", protocol="WEBHOOK")

    def parse_payload(self, raw_data: Dict[str, Any]) -> NormalizedReading:
        """
        Parses generic third-party webhook JSON payload.
        Flexibly extracts fields regardless of vendor naming conventions.
        """
        device_uid = (
            raw_data.get("device_id") or 
            raw_data.get("sensor_id") or 
            raw_data.get("device_uid") or 
            raw_data.get("station_id") or 
            "WEBHOOK-GENERIC-01"
        )

        raw_moisture = (
            raw_data.get("soil_moisture") or 
            raw_data.get("moisture_pct") or 
            raw_data.get("vwc") or 
            0.0
        )
        moisture_unit = raw_data.get("moisture_unit", "%")

        raw_temp = (
            raw_data.get("temperature") or 
            raw_data.get("temp_c") or 
            raw_data.get("temp_f") or 
            30.0
        )
        temp_unit = raw_data.get("temp_unit", "°C")

        norm_temp, _ = UnitNormalizer.normalize_temperature(float(raw_temp), temp_unit)
        norm_moisture, _ = UnitNormalizer.normalize_soil_moisture(float(raw_moisture), moisture_unit)

        reading = NormalizedReading(
            device_uid=str(device_uid),
            sensor_type="MULTI",
            raw_value=float(raw_moisture),
            raw_unit=moisture_unit,
            normalized_value=norm_moisture,
            normalized_unit="%",
            quality_status="VALID",
            battery_pct=float(raw_data.get("battery", 85.0)),
            air_temperature_c=norm_temp,
            air_humidity_pct=float(raw_data.get("humidity", 40.0)),
            soil_moisture_pct=norm_moisture,
            source_protocol="WEBHOOK",
            raw_payload=raw_data
        )

        reading.quality_status = self.validate_reading(reading)
        return reading

    def validate_reading(self, reading: NormalizedReading) -> str:
        return DataQualityEngine.evaluate_quality('soil_moisture_pct', reading.soil_moisture_pct)
