# 🏗️ SƐ̀NƐHAKILI — ARCHITECTURE CIBLE HARDWARE-AGNOSTIC

**Version :** 2.0 (Plateforme Smart Farming Universelle)  
**Objectif :** Transformer SƐ̀NƐHAKILI en un **cerveau numérique d'exploitation**, indépendant de tout fabricant de matériel IoT, capable d'ingérer, normaliser, valider et analyser les données provenant de n'importe quel capteur, station météo ou système d'irrigation.

---

## 1. Diagramme Global de l'Architecture Cible

```text
                                  SƐ̀NƐHAKILI PLATFORM
                                           │
                     ┌─────────────────────┴─────────────────────┐
                     │                                           │
          DATA INTEGRATION LAYER                               USERS
 (MQTT / LoRaWAN / HTTP / Modbus / Webhooks)                     │
                     │                                           │
                     ▼                                           │
          PROTOCOL ADAPTERS & CONNECTORS                         │
                     │                                           │
                     ▼                                           │
          DATA QUALITY & VALIDATION                              │
       (VALID / SUSPICIOUS / INVALID)                            │
                     │                                           │
                     ▼                                           │
          UNIT NORMALIZATION ENGINE                              │
              (°F→°C, kPa→%, mm→m³)                              │
                     │                                           │
                     ▼                                           │
          SƐ̀NƐHAKILI UNIFIED DATA MODEL                          │
                     │                                           │
          ┌──────────┼──────────────────────┐                    │
          ▼          ▼                      ▼                    │
     RULE ENGINE   AI/ML           ANALYTICS ENGINE              │
          │          │                      │                    │
          └──────────┼──────────────────────┘                    │
                     ▼                                           │
              DECISION ENGINE                                    │
                     │                                           │
          ┌──────────┼──────────────────────┐                    │
          ▼          ▼                      ▼                    │
       ALERTS    RECOMMENDATIONS     ACTIONS / COMMANDS          │
          │          │                      │                    │
          └──────────┼──────────────────────┘                    │
                     ▼                                           │
              ┌──────┴──────────────────────┐                    │
              ▼                             ▼                    ▼
       Flutter App (Mobile)           Web Platform         REST / Webhooks
              │                             │
              └──────────────┬──────────────┘
                             ▼
                        AGRICULTEUR
```

---

## 2. Piliers de l'Architecture Cible

### 1. Data Integration Layer (Couche d'Ingestion Multi-Protocole)
Création d'un module d'ingestion extensible basé sur le **Pattern Adapter** :

```text
backend/integrations/
  ├── base.py                 # Interface abstraite BaseConnector
  ├── esp32_http.py           # Connecteur HTTP ESP32 existant
  ├── mqtt_connector.py       # Connecteur MQTT (Topics: senehakili/...)
  ├── lorawan_connector.py    # Connecteur LoRaWAN (ChirpStack / TTN)
  ├── webhook_connector.py    # Connecteur Webhook générique pour API tierces
  ├── csv_importer.py         # Importateur de relevés CSV
  └── manufacturer_adapters/  # Adaptateurs spécifiques par fabricant
      ├── manufacturer_a.py
      └── manufacturer_b.py
```

### 2. Format de Données Unifié SƐ̀NƐHAKILI (Unified Payload Standard)
Chaque donnée brute, quel que soit le protocole ou le fabricant source, est convertie en une structure logique universelle :

```json
{
  "device_uid": "SEN-DEV-9842",
  "farm_id": 1,
  "field_id": 3,
  "sensor_type": "SOIL_MOISTURE",
  "raw_value": 86.0,
  "raw_unit": "°F",
  "normalized_value": 30.0,
  "normalized_unit": "°C",
  "quality_status": "VALID",
  "timestamp": "2026-08-30T01:25:00Z",
  "source_protocol": "LoRaWAN",
  "metadata": {
    "battery_pct": 85,
    "signal_rssi": -92
  }
}
```

### 3. Device Management & Statut Dynamique
Évolution du modèle de gestion d'équipements pour inclure tous les fabricants :

```text
DEVICE MODEL:
  - ID / UUID
  - Name (ex: "Sonde Capacitive Sol A")
  - Manufacturer (ex: "ChirpingSensors", "Dragino", "ESP32 Custom", "Milesight")
  - Model & Firmware Version
  - Protocol (HTTP, MQTT, LoRaWAN, Modbus, Webhook)
  - Connection Credentials / API Keys
  - Field & Farm Association
  - Status Enum: [ONLINE, OFFLINE, WARNING, ERROR, MAINTENANCE, UNKNOWN]
  - Battery Level (%) & Last Seen Timestamp
```

### 4. Engine de Qualité & Validation des Données (Data Quality Engine)
Filtrage et marquage automatique avant enregistrement :
- **Min/Max Range Check :** Ex: Humidité sol $[0\%, 100\%]$, Température $[-10^\circ C, 60^\circ C]$.
- **Marquage de Qualité :**
  - `VALID` : Mesure normale.
  - `SUSPICIOUS` : Pente de variation anormale (ex: de 20% à 95% en 1 seconde sans pluie).
  - `INVALID` : Valeur physique impossible (ex: $-40\%$ d'humidité).
  - `MISSING` : Signal manquant depuis > 24h.
  - `ESTIMATED` : Valeur calculée ou interpolée.

### 5. Smart Alert & Decision Engine (Règles Déterministes + AI)
Séparation claire des responsabilités :
- **Rule Engine (Règles métiers) :** Évalue les seuils configurés par culture et parcelle (ex: *Si humidité < threshold ET probabilité pluie < 30% ➔ Alerte besoin d'irrigation*).
- **Hakili AI Assistant (LLM & Machine Learning) :** Analyse globale des tendances, prédiction des besoins d'eau, détection précoce d'anomalies de rendement et conseils agronomes explicables.

### 6. Simulator Multi-Protocole (SƐ̀NƐHAKILI Hardware Simulator)
Un simulateur intégré capable d'émuler simultanément :
- Des boîtiers ESP32 HTTP.
- Des stations météo LoRaWAN.
- Des vannes d'irrigation MQTT.
- Des capteurs tiers via Webhooks REST.

---

## 3. Plan d'Évolution de la Base de Données

Les modèles existants (`User`, `Farm`, `Field`, `Crop`, `CropCycle`, `PlantDiagnosis`, `Transaction`, `SyncQueue`) sont **intégralement conservés**.

Les modèles du module `iot` seront étendus de façon rétrocompatible :

```python
# Nouveaux modèles / Extensions
class Manufacturer(models.Model):
    name = models.CharField(max_length=100)
    website = models.URLField(blank=True)

class DeviceStatus(models.TextChoices):
    ONLINE = 'ONLINE', 'En ligne'
    OFFLINE = 'OFFLINE', 'Hors ligne'
    WARNING = 'WARNING', 'Avertissement'
    ERROR = 'ERROR', 'Erreur'
    MAINTENANCE = 'MAINTENANCE', 'En maintenance'

class DataQuality(models.TextChoices):
    VALID = 'VALID', 'Valide'
    SUSPICIOUS = 'SUSPICIOUS', 'Suspect'
    INVALID = 'INVALID', 'Invalide'
    ESTIMATED = 'ESTIMATED', 'Estimé'
```

---

## 4. Impact & Stratégie de Migration Sans Régression

1. **Aucun impact sur l'existant :** L'API `POST /api/iot/telemetry/` actuelle continuera d'exister en tant que connecteur HTTP standard dans la nouvelle couche d'ingestion.
2. **Compatibilité Mobile/Web :** Les consommateurs (l'app Flutter et le site Web) continueront de lire les données via les endpoints REST existants sans aucune rupture.
3. **Déploiement progressif :** L'ajout des connecteurs LoRaWAN, MQTT et Webhooks se fait de manière modulaire sans toucher au cœur de l'application.
