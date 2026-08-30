"""
SƐ̀NƐHAKILI — MQTT Integration Adapter
Converts MQTT telemetry messages (Topic format: senehakili/{farm_id}/{field_id}/{device_id}/telemetry)
into normalized SƐ̀NƐHAKILI telemetry objects.
"""

from typing import Dict, Any
from .base import BaseConnector, NormalizedReading
from .normalizer import UnitNormalizer
from .quality import DataQualityEngine


class MQTTAdapter(BaseConnector):

    def __init__(self):
        super().__init__(connector_name="MQTT Telemetry Adapter", protocol="MQTT")

    def parse_payload(self, raw_data: Dict[str, Any]) -> NormalizedReading:
        """
        Parses MQTT telemetry JSON payload.
        Expected topic pattern: senehakili/farm_1/field_2/MQTT-DEV-01/telemetry
        """
        device_uid = raw_data.get("device_uid", raw_data.get("client_id", "MQTT-DEVICE-01"))
        
        raw_moisture = raw_data.get("moisture", raw_data.get("soil_moisture_pct", 0.0))
        moisture_unit = raw_data.get("moisture_unit", "%")
        
        raw_temp = raw_data.get("temperature", raw_data.get("air_temperature", 30.0))
        temp_unit = raw_data.get("temp_unit", "°C")

        raw_humidity = raw_data.get("humidity", raw_data.get("air_humidity_pct", 40.0))

        # Normalize units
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
            battery_pct=float(raw_data.get("battery", 90.0)),
            air_temperature_c=norm_temp,
            air_humidity_pct=float(raw_humidity),
            soil_moisture_pct=norm_moisture,
            source_protocol="MQTT",
            raw_payload=raw_data
        )

        reading.quality_status = self.validate_reading(reading)
        return reading

    def validate_reading(self, reading: NormalizedReading) -> str:
        return DataQualityEngine.evaluate_quality('soil_moisture_pct', reading.soil_moisture_pct)
