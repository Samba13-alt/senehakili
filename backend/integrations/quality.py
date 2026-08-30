"""
SƐ̀NƐHAKILI — Data Quality Engine
Validates incoming sensor measurements against physical bounds and temporal slope anomalies.
Tags every measurement with a quality status:
- VALID      : Reading is within expected agronomic ranges.
- SUSPICIOUS : Reading exhibits abnormal jump or high variation without environmental trigger.
- INVALID    : Reading violates physical bounds (e.g., negative moisture, 150°C temp).
- ESTIMATED  : Interpolated or calculated value.
"""

# Use string constants to avoid circular import issues at Django startup
QUALITY_VALID = 'VALID'
QUALITY_SUSPICIOUS = 'SUSPICIOUS'
QUALITY_INVALID = 'INVALID'
QUALITY_MISSING = 'MISSING'
QUALITY_ESTIMATED = 'ESTIMATED'


class DataQualityEngine:

    # Physical bounds for African/Malian agricultural environments
    BOUNDS = {
        'soil_moisture_pct': (0.0, 100.0),
        'air_temperature_c': (-10.0, 65.0),
        'air_humidity_pct': (0.0, 100.0),
        'battery_pct': (0.0, 100.0),
        'battery_voltage': (2.5, 4.8),
    }

    @classmethod
    def evaluate_quality(cls, metric_name: str, value: float, last_value: float = None) -> str:
        """
        Evaluates physical validity and temporal consistency of a single metric.
        """
        if value is None:
            return QUALITY_MISSING

        # 1. Out-of-bounds check (Physical Invalidity)
        if metric_name in cls.BOUNDS:
            min_val, max_val = cls.BOUNDS[metric_name]
            if value < min_val or value > max_val:
                return QUALITY_INVALID

        # 2. Slope / Spike check (Suspicious Jump)
        if last_value is not None:
            diff = abs(value - last_value)
            if metric_name == 'soil_moisture_pct' and diff > 35.0:
                return QUALITY_SUSPICIOUS
            elif metric_name == 'air_temperature_c' and diff > 20.0:
                return QUALITY_SUSPICIOUS

        return QUALITY_VALID
