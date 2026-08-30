"""
SƐ̀NƐHAKILI — Unit Normalization Engine
Converts disparate physical measurement units from global IoT hardware into standard units:
- Temperature: °F, K -> °C
- Soil Moisture / Pressure: kPa, bar, tension -> %
- Water Volume: Liters, Gallons, mm -> m³ / m³/ha
"""


class UnitNormalizer:

    @staticmethod
    def normalize_temperature(value: float, unit: str) -> tuple[float, str]:
        """Normalize temperature to Celsius (°C)."""
        unit_clean = unit.strip().upper()
        if unit_clean in ['°F', 'F', 'FAHRENHEIT']:
            return round((value - 32.0) * 5.0 / 9.0, 1), '°C'
        elif unit_clean in ['K', 'KELVIN']:
            return round(value - 273.15, 1), '°C'
        return round(value, 1), '°C'

    @staticmethod
    def normalize_soil_moisture(value: float, unit: str) -> tuple[float, str]:
        """Normalize soil moisture to volumetric percentage (%)."""
        unit_clean = unit.strip().upper()
        if unit_clean in ['KPA', 'KILOPASCAL']:
            # Convert matric potential kPa to approx % (0 kPa = saturated ~50%, 100 kPa = dry ~10%)
            pct = max(0.0, min(100.0, 50.0 - (value * 0.4)))
            return round(pct, 1), '%'
        elif unit_clean in ['BAR', 'BARS']:
            pct = max(0.0, min(100.0, 50.0 - (value * 40.0)))
            return round(pct, 1), '%'
        elif unit_clean in ['RAW_ADC', 'ANALOG']:
            # Convert 12-bit ADC raw (1400 wet -> 3200 dry)
            pct = max(0.0, min(100.0, (3200.0 - value) / (3200.0 - 1400.0) * 100.0))
            return round(pct, 1), '%'
        return round(value, 1), '%'

    @staticmethod
    def normalize_water_volume(value: float, unit: str) -> tuple[float, str]:
        """Normalize water volume to m³ (Cubic Meters)."""
        unit_clean = unit.strip().upper()
        if unit_clean in ['L', 'LITERS', 'LITRES']:
            return round(value / 1000.0, 2), 'm³'
        elif unit_clean in ['GAL', 'GALLONS']:
            return round(value * 0.00378541, 2), 'm³'
        elif unit_clean in ['MM', 'MM_RAIN']:
            # 1 mm rain = 10 m³ per hectare
            return round(value * 10.0, 2), 'm³/ha'
        return round(value, 2), 'm³'
