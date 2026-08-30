"""
SƐ̀NƐHAKILI — Data Integration Layer Base Interfaces
Provides hardware-agnostic abstractions and normalized payload data structures.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from abc import ABC, abstractmethod


@dataclass
class NormalizedReading:
    """Standardized representation of any sensor reading across all hardware providers."""
    device_uid: str
    sensor_type: str
    raw_value: float
    raw_unit: str
    normalized_value: float
    normalized_unit: str
    quality_status: str  # VALID, SUSPICIOUS, INVALID, MISSING, ESTIMATED
    battery_pct: Optional[float] = None
    air_temperature_c: Optional[float] = None
    air_humidity_pct: Optional[float] = None
    soil_moisture_pct: Optional[float] = None
    source_protocol: str = "HTTP"
    raw_payload: Optional[Dict[str, Any]] = None


class BaseConnector(ABC):
    """Abstract base class for all manufacturer adapters and protocol connectors."""

    def __init__(self, connector_name: str, protocol: str):
        self.connector_name = connector_name
        self.protocol = protocol

    @abstractmethod
    def parse_payload(self, raw_data: Dict[str, Any]) -> NormalizedReading:
        """Parses vendor-specific raw payload into a SƐ̀NƐHAKILI NormalizedReading object."""
        pass

    @abstractmethod
    def validate_reading(self, reading: NormalizedReading) -> str:
        """Validates the normalized reading and returns quality status (VALID, SUSPICIOUS, INVALID)."""
        pass
