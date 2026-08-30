#!/usr/bin/env python3
"""
SƐ̀NƐHAKILI — ESP32 Real-Time Telemetry Simulator
Simulates a physical ESP32 box streaming live soil moisture and microclimate data
to the Django API endpoint every 5 seconds.
"""

import time
import random
import requests

API_URL = 'http://127.0.0.1:8000/api/iot/telemetry/'

# Demo ESP32 Device Token (pre-created or dynamic)
DEVICE_TOKEN = '11111111-2222-3333-4444-555555555555'

def run_simulation():
    print("=" * 65)
    print("📡 SƐ̀NƐHAKILI — SIMULATEUR ESP32 TEMPS RÉEL (Sikasso, Mali)")
    print(f"Jeton du Boîtier ESP32 : {DEVICE_TOKEN}")
    print(f"Endpoint HTTP POST : {API_URL}")
    print("=" * 65)
    print("Départ de la transmission de données toutes les 5 secondes... (Ctrl+C pour arrêter)\n")

    soil_moisture = 15.0  # Start dry to trigger initial relay OPEN
    temperature = 33.5
    humidity = 38.0

    step = 0
    while True:
        step += 1

        # Simulate moisture change (if relay OPEN, moisture increases; otherwise drops)
        soil_moisture += random.uniform(-1.5, 3.5) if step > 2 else -1.0
        soil_moisture = max(8.0, min(55.0, soil_moisture))

        temperature = round(32.0 + random.uniform(-1.0, 2.5), 1)
        humidity = round(35.0 + random.uniform(-2.0, 4.0), 1)

        payload = {
            "device_token": DEVICE_TOKEN,
            "soil_moisture_pct": round(soil_moisture, 1),
            "air_temperature_c": temperature,
            "air_humidity_pct": humidity
        }

        try:
            response = requests.post(API_URL, json=payload, timeout=5)
            if response.status_code == 200:
                data = response.json()
                cmd = data.get('relay_command', 'IDLE')
                cmd_badge = "🔴 RELAIS FERMÉ (CLOSE)"
                if cmd == "OPEN":
                    cmd_badge = "💧 RELAIS OUVERT -> ARROSAGE ACTIF (OPEN)"
                elif cmd == "IDLE":
                    cmd_badge = "⚪ MAINTIEN (IDLE)"

                print(f"[{time.strftime('%H:%M:%S')}] 📡 Envoi ESP32 #{step} | Sol: {soil_moisture:.1f}% | Air: {temperature}°C ({humidity}%) ➔ Reponse Serveur: {cmd_badge}")
            else:
                print(f"[{time.strftime('%H:%M:%S')}] ⚠️ Erreur HTTP {response.status_code}: {response.text}")
        except Exception as e:
            print(f"[{time.strftime('%H:%M:%S')}] ❌ Erreur de connexion au serveur Django: {e}")

        time.sleep(5)

if __name__ == '__main__':
    run_simulation()
