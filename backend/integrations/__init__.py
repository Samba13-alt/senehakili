"""
SƐ̀NƐHAKILI Data Integration Layer
Exposes hardware-agnostic adapters for LoRaWAN, MQTT, Webhooks, and HTTP devices.
Lazy imports only — Django app registry must be ready before importing models.
"""

from .base import BaseConnector, NormalizedReading
from .normalizer import UnitNormalizer
from .quality import DataQualityEngine

__all__ = [
    'BaseConnector',
    'NormalizedReading',
    'UnitNormalizer',
    'DataQualityEngine',
]
