/*
 * SƐ̀NƐHAKILI — ESP32 Physical Microcontroller Firmware (Arduino C++)
 * Smart Farming Platform Mali 🇲🇱
 * 
 * Hardware Requirements:
 * 1. ESP32 Development Board
 * 2. Capacitive Soil Moisture Sensor v1.2 (Connected to Pin 34 ADC)
 * 3. DHT22 Air Temperature/Humidity Sensor (Connected to Pin 4)
 * 4. 5V Relay Module for Solenoid Valve / Water Pump (Connected to Pin 26)
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <DHT.h>

// Wi-Fi Credentials
const char* WIFI_SSID     = "VOTRE_NOM_WIFI";
const char* WIFI_PASSWORD = "VOTRE_MOT_DE_PASSE";

// SƐ̀NƐHAKILI Django Server Telemetry Endpoint
const char* SERVER_URL    = "http://192.168.1.100:8000/api/iot/telemetry/";

// Device Identification Token (Obtained from SƐ̀NƐHAKILI Platform)
const char* DEVICE_TOKEN  = "11111111-2222-3333-4444-555555555555";

// Pin Assignments
#define SOIL_PIN  34
#define DHT_PIN   4
#define RELAY_PIN 26
#define DHT_TYPE  DHT22

DHT dht(DHT_PIN, DHT_TYPE);

void setup() {
  Serial.begin(115200);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW); // Relay OFF by default

  dht.begin();
  
  // Connect to Wi-Fi
  Serial.print("Connexion au Wi-Fi ");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\n✅ Wi-Fi Connecté ! IP : " + WiFi.localIP().toString());
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    // 1. Read Capacitive Moisture Sensor
    int rawMoisture = analogRead(SOIL_PIN);
    // Calibration values (Dry ~ 3200, Wet ~ 1400)
    float soilMoisturePct = map(rawMoisture, 3200, 1400, 0, 100);
    soilMoisturePct = constrain(soilMoisturePct, 0.0, 100.0);

    // 2. Read DHT22 Microclimate
    float airTemp = dht.readTemperature();
    float airHum  = dht.readHumidity();

    if (isnan(airTemp) || isnan(airHum)) {
      airTemp = 32.0; airHum = 40.0;
    }

    // 3. Prepare JSON Payload
    StaticJsonDocument<256> doc;
    doc["device_token"]      = DEVICE_TOKEN;
    doc["soil_moisture_pct"] = soilMoisturePct;
    doc["air_temperature_c"] = airTemp;
    doc["air_humidity_pct"]  = airHum;

    String jsonString;
    serializeJson(doc, jsonString);

    // 4. Send HTTP POST to Backend
    HTTPClient http;
    http.begin(SERVER_URL);
    http.addHeader("Content-Type", "application/json");

    int httpCode = http.POST(jsonString);
    if (httpCode > 0) {
      String response = http.getString();
      Serial.println("📡 Relevé envoyé : " + jsonString);
      Serial.println("⚙️ Réponse Serveur : " + response);

      // Parse Relay Command from Server
      StaticJsonDocument<512> respDoc;
      deserializeJson(respDoc, response);
      const char* relayCmd = respDoc["relay_command"];

      if (strcmp(relayCmd, "OPEN") == 0) {
        digitalWrite(RELAY_PIN, HIGH); // Turn ON Water Pump / Relay
        Serial.println("💧 Actionnement : RELAIS OUVERT (ARROSAGE ACTIF)");
      } else if (strcmp(relayCmd, "CLOSE") == 0) {
        digitalWrite(RELAY_PIN, LOW);  // Turn OFF Water Pump / Relay
        Serial.println("✅ Actionnement : RELAIS FERMÉ (ARROSAGE ARRÊTÉ)");
      }
    } else {
      Serial.println("❌ Erreur HTTP : " + String(httpCode));
    }
    http.end();
  }

  // Send telemetry every 10 seconds
  delay(10000);
}
