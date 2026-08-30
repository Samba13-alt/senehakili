import uuid
from django.db import models
from farms.models import Field


class Manufacturer(models.Model):
    """Represents a hardware manufacturer (e.g. ESP32 Custom, Dragino, ChirpingSensors, Milesight)."""
    name = models.CharField(max_length=100, unique=True)
    website = models.URLField(blank=True)
    country = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class SensorProtocol(models.TextChoices):
    HTTP = 'HTTP', 'HTTP / REST'
    MQTT = 'MQTT', 'MQTT Telemetry'
    LORAWAN = 'LORAWAN', 'LoRaWAN Network'
    MODBUS = 'MODBUS', 'Modbus RS485'
    WEBHOOK = 'WEBHOOK', 'Webhook Tiers'
    OTHER = 'OTHER', 'Autre protocole'


class DeviceStatus(models.TextChoices):
    ONLINE = 'ONLINE', 'En ligne'
    OFFLINE = 'OFFLINE', 'Hors ligne'
    WARNING = 'WARNING', 'Avertissement'
    ERROR = 'ERROR', 'Erreur'
    MAINTENANCE = 'MAINTENANCE', 'En maintenance'
    UNKNOWN = 'UNKNOWN', 'Inconnu'


class DataQuality(models.TextChoices):
    VALID = 'VALID', 'Valide'
    SUSPICIOUS = 'SUSPICIOUS', 'Suspect (Variation rapide)'
    INVALID = 'INVALID', 'Invalide (Hors plages)'
    MISSING = 'MISSING', 'Manquant'
    ESTIMATED = 'ESTIMATED', 'Estimé / Interpolé'


class IoTDevice(models.Model):
    """
    Represents any physical sensor box or actuator, hardware-agnostic.
    Supports ESP32, LoRaWAN node, MQTT gateway, weather stations, smart valves.
    """

    class SensorType(models.TextChoices):
        SOIL_MOISTURE = 'SOIL_MOISTURE', 'Humidité du Sol'
        AIR_TEMP_HUMIDITY = 'AIR_TEMP_HUMIDITY', 'Temp + Humidité Air (DHT22)'
        WEATHER_STATION = 'WEATHER_STATION', 'Station Météo Complexe'
        SMART_VALVE = 'SMART_VALVE', 'Électrovanne / Actionneur'
        MULTI = 'MULTI', 'Multi-capteur (Sol + Air)'

    device_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    device_uid = models.CharField(max_length=100, blank=True, help_text="ID Matériel Fabricant (ex: DevEUI LoRaWAN)")
    field = models.ForeignKey(Field, on_delete=models.CASCADE, related_name='iot_devices')
    name = models.CharField(max_length=100, default='Capteur Agricole')
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.SET_NULL, null=True, blank=True, related_name='devices')
    sensor_type = models.CharField(max_length=30, choices=SensorType.choices, default=SensorType.MULTI)
    protocol = models.CharField(max_length=20, choices=SensorProtocol.choices, default=SensorProtocol.HTTP)
    firmware_version = models.CharField(max_length=50, blank=True, default='1.0.0')
    location_description = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=DeviceStatus.choices, default=DeviceStatus.UNKNOWN)
    battery_pct = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    last_seen = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        mfg = self.manufacturer.name if self.manufacturer else "Générique"
        return f"{self.name} [{mfg} - {self.protocol}] — {self.field.name}"


class TelemetryData(models.Model):
    """
    Standardized, normalized telemetry reading pushed by any hardware source.
    Includes data quality flag and raw vs normalized unit metrics.
    """

    class RelayCommand(models.TextChoices):
        IDLE = 'IDLE', 'Aucune instruction'
        OPEN = 'OPEN', 'Ouvrir l\'électrovanne (Démarrer arrosage)'
        CLOSE = 'CLOSE', 'Fermer l\'électrovanne (Arrêter arrosage)'

    device = models.ForeignKey(IoTDevice, on_delete=models.CASCADE, related_name='telemetry')
    soil_moisture_pct = models.FloatField(null=True, blank=True)  # Volumetric %
    air_temperature_c = models.FloatField(null=True, blank=True)
    air_humidity_pct = models.FloatField(null=True, blank=True)
    relay_command = models.CharField(
        max_length=10, choices=RelayCommand.choices, default=RelayCommand.IDLE
    )
    battery_voltage = models.FloatField(null=True, blank=True)
    
    # Hardware-Agnostic Normalization & Data Quality fields
    quality_status = models.CharField(max_length=20, choices=DataQuality.choices, default=DataQuality.VALID)
    raw_value = models.FloatField(null=True, blank=True)
    raw_unit = models.CharField(max_length=20, blank=True)
    normalized_value = models.FloatField(null=True, blank=True)
    normalized_unit = models.CharField(max_length=20, blank=True)
    source_protocol = models.CharField(max_length=30, blank=True)
    
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return (
            f"{self.device.name} | Qualité: {self.quality_status} | Sol: {self.soil_moisture_pct}% "
            f"| Air: {self.air_temperature_c}°C | {self.timestamp}"
        )
