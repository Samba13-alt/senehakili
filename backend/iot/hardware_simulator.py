#!/usr/bin/env python3
"""
SƐ̀NƐHAKILI — Hardware-Agnostic IoT Simulator
Simulates 4 distinct hardware providers and protocols:
1. ESP32 Custom Box (HTTP REST)
2. LoRaWAN Sensor Node (TTN / ChirpStack Adapter)
3. MQTT Smart Gateway (MQTT Adapter)
4. Weather Station Webhook (Generic Webhook Adapter)

Converts all raw vendor payloads into standardized SƐ̀NƐHAKILI NormalizedReadings.
"""

import os
import sys
import time
import random
import django

# Setup Django Environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from iot.models import IoTDevice, TelemetryData, Manufacturer, SensorProtocol, DeviceStatus
from integrations.lorawan_adapter import LoRaWANAdapter
from integrations.mqtt_adapter import MQTTAdapter
from integrations.webhook_adapter import WebhookAdapter
from alerts.engine import SmartAlertEngine


def run_hardware_agnostic_simulation():
    print("=" * 70)
    print("🌾 SƐ̀NƐHAKILI — HARDWARE-AGNOSTIC MULTI-PROTOCOL IOT SIMULATOR")
    print("Simulating 4 Hardware Providers (HTTP, LoRaWAN, MQTT, Webhook REST)")
    print("=" * 70 + "\n")

    # 1. Setup Manufacturers in DB
    esp32_mfg, _ = Manufacturer.objects.get_or_create(name="ESP32 OpenHardware", country="Mali")
    lora_mfg, _ = Manufacturer.objects.get_or_create(name="Dragino LoRaWAN", country="China")
    mqtt_mfg, _ = Manufacturer.objects.get_or_create(name="Milesight Smart IoT", country="Sweden")
    webhook_mfg, _ = Manufacturer.objects.get_or_create(name="AgriWeather Station", country="France")

    # Adapters
    lora_adapter = LoRaWANAdapter()
    mqtt_adapter = MQTTAdapter()
    webhook_adapter = WebhookAdapter()

    # Get sample field
    device_esp32 = IoTDevice.objects.first()
    if not device_esp32:
        print("❌ Aucune parcelle trouvée dans la base de données.")
        return

    field = device_esp32.field

    # Register/Get multi-provider devices
    dev_lora, _ = IoTDevice.objects.get_or_create(
        device_uid="LORA-DRAGINO-881",
        defaults={'field': field, 'name': 'Sonde LoRaWAN Dragino LSE01', 'manufacturer': lora_mfg, 'protocol': SensorProtocol.LORAWAN}
    )

    dev_mqtt, _ = IoTDevice.objects.get_or_create(
        device_uid="MQTT-MILESIGHT-992",
        defaults={'field': field, 'name': 'Passerelle MQTT Milesight EM500', 'manufacturer': mqtt_mfg, 'protocol': SensorProtocol.MQTT}
    )

    dev_webhook, _ = IoTDevice.objects.get_or_create(
        device_uid="WEBHOOK-AGRI-773",
        defaults={'field': field, 'name': 'Station Météo Webhook Agri', 'manufacturer': webhook_mfg, 'protocol': SensorProtocol.WEBHOOK}
    )

    print(f"✅ 4 Équipements de Fabricants Différents Prêts dans la Parcelle [{field.name}] :\n")
    print(f"  1. [HTTP]     {device_esp32.name} ({device_esp32.manufacturer})")
    print(f"  2. [LoRaWAN]  {dev_lora.name} ({dev_lora.manufacturer})")
    print(f"  3. [MQTT]     {dev_mqtt.name} ({dev_mqtt.manufacturer})")
    print(f"  4. [WEBHOOK]  {dev_webhook.name} ({dev_webhook.manufacturer})\n")

    # Simulation Cycles
    for step in range(1, 4):
        print(f"--- 🔄 CYCLE DE SIMULATION MULTI-PROTOCOLE #{step} ---")

        # Provider 1: LoRaWAN Payload (ChirpStack / TTN JSON)
        lora_raw = {
            "end_device_ids": {"device_id": "LORA-DRAGINO-881"},
            "uplink_message": {
                "decoded_payload": {
                    "soil_moisture": round(18.0 + random.uniform(-2, 3), 1),
                    "temp": round(87.8 + random.uniform(-2, 2), 1), # Fahrenheit!
                    "temp_unit": "°F",
                    "battery": 92
                }
            }
        }
        norm_lora = lora_adapter.parse_payload(lora_raw)
        save_and_print_reading(dev_lora, norm_lora)

        # Provider 2: MQTT Telemetry Payload
        mqtt_raw = {
            "device_uid": "MQTT-MILESIGHT-992",
            "moisture": round(34.5 + random.uniform(-3, 4), 1),
            "temperature": round(33.0 + random.uniform(-1, 2), 1),
            "temp_unit": "°C",
            "battery": 88
        }
        norm_mqtt = mqtt_adapter.parse_payload(mqtt_raw)
        save_and_print_reading(dev_mqtt, norm_mqtt)

        # Provider 3: Generic Webhook Tiers Payload
        webhook_raw = {
            "station_id": "WEBHOOK-AGRI-773",
            "vwc": round(28.0 + random.uniform(-2, 2), 1),
            "temp_c": round(32.5 + random.uniform(-1, 1), 1),
            "humidity": 44,
            "battery": 95
        }
        norm_webhook = webhook_adapter.parse_payload(webhook_raw)
        save_and_print_reading(dev_webhook, norm_webhook)

        time.sleep(2)

    print("\n✅ Simulation multi-protocole terminée avec succès !")
    print("Toutes les données brutes ont été normalisées, validées et converties au format universel SƐ̀NƐHAKILI.")


def save_and_print_reading(device: IoTDevice, norm):
    reading = TelemetryData.objects.create(
        device=device,
        soil_moisture_pct=norm.soil_moisture_pct,
        air_temperature_c=norm.air_temperature_c,
        air_humidity_pct=norm.air_humidity_pct,
        battery_voltage=norm.battery_pct,
        quality_status=norm.quality_status,
        raw_value=norm.raw_value,
        raw_unit=norm.raw_unit,
        normalized_value=norm.normalized_value,
        normalized_unit=norm.normalized_unit,
        source_protocol=norm.source_protocol,
    )

    device.status = DeviceStatus.ONLINE
    device.last_seen = django.utils.timezone.now()
    device.save(update_fields=['status', 'last_seen'])

    # Evaluate alerts
    SmartAlertEngine.evaluate_field_telemetry(device, reading)

    print(
        f"  📡 [{norm.source_protocol}] {device.name}\n"
        f"     • Brut : {norm.raw_value} {norm.raw_unit} ➔ Normalisé : {norm.normalized_value} {norm.normalized_unit}\n"
        f"     • Qualité : [{norm.quality_status}] | Air: {norm.air_temperature_c}°C | Batterie: {norm.battery_pct}%\n"
    )


if __name__ == '__main__':
    run_hardware_agnostic_simulation()
