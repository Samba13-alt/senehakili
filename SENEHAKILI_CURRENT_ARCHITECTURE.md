# 📄 SƐ̀NƐHAKILI — AUDIT DE L'ARCHITECTURE ACTUELLE

**Date de l'audit :** 30 août 2026  
**Auteur :** Antigravity AI (Pairs Programming SƐ̀NƐHAKILI)  
**Périmètre :** Backend Django, Application Mobile Flutter, Portail Web Responsive, Base de données & Infrastructure Docker.

---

## 1. Vue d'Ensemble du Système Existant

SƐ̀NƐHAKILI est actuellement structuré en une architecture modulaire composée de 3 blocs majeurs :

```text
┌────────────────────────────────────────────────────────────────────────┐
│                        FRONTEND / CLIENTS                              │
│                                                                        │
│   📱 App Mobile Flutter             🌐 Portail Web Responsive          │
│   (Android & iOS, SQLite Offline)   (HTML5, Vanilla CSS, JS App)       │
└───────────────────┬───────────────────────────────┬────────────────────┘
                    │                               │
                    │      REST API / HTTP JSON     │
                    ▼                               ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        BACKEND DJANGO REST                             │
│                                                                        │
│  ├── accounts       (JWT Auth, Numéro Mali +223, Rôles)               │
│  ├── farms          (Fermes & Parcelles multi-tenant)                  │
│  ├── crops          (Catalogue 10 cultures + cycles de pousse)         │
│  ├── weather        (Service prévisions météo Open-Meteo)              │
│  ├── irrigation     (Moteur de recommandation en eau m³/ha)            │
│  ├── ai_diagnosis   (Moteur d'expertise & diagnostic IA maladies)       │
│  ├── iot            (Gestion de boîtiers ESP32 & Télémétrie HTTP)      │
│  ├── finance        (Comptabilité agricole en FCFA)                    │
│  ├── sync           (File d'attente de synchro Offline-First)           │
│  └── alerts         (Moteur d'alertes basique)                         │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                       BASE DE DONNÉES & INFRA                          │
│                                                                        │
│   🗄️ PostgreSQL 16 (Docker) / SQLite Local                             │
│   🔴 Redis (Cache & Tasks Queue)                                       │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Inventaire des Modules & Fonctionnalités Existantes

### A. Backend (Django 5.0 + Django REST Framework)
- **`accounts`** : Authentification personnalisée basée sur le numéro de téléphone malien (`+223...`), tokens JWT (SimpleJWT), rôles `FARMER`, `AGRONOMIST`, `ADMIN`.
- **`farms`** : Modèles `Farm` (Ferme) et `Field` (Parcelle). Support des géolocalisations (Latitude / Longitude) et calcul de superficie (ha).
- **`crops`** : Catalogue pré-chargé de 10 cultures majeures du Mali (*Maïs, Riz, Coton, Tomate, Arachide, Sorgho, Mil, Oignon, Niébé, Mangue*) et suivi des cycles `CropCycle`.
- **`weather`** : Intégration de l'API Open-Meteo pour les 5 principales régions du Mali (*Sikasso, Ségou, Koulikoro, Mopti, Kayes*).
- **`irrigation`** : Engine `IrrigationRecommendationEngine` calculant les besoins en eau ($m^3/ha$) selon l'humidité du sol, la météo et le stade de croissance de la plante.
- **`ai_diagnosis`** : API `POST /api/ai/diagnose/` proposant un moteur expert avec scores de confiance et traitements préconisés pour les pathologies végétales. Support de stockage d'images (`Pillow` / `MEDIA_ROOT`).
- **`iot`** :
  - Endpoint HTTP `POST /api/iot/telemetry/` permettant la réception de mesures ESP32 via un jeton unique (`device_token` UUID).
  - Décision d'asservissement en temps réel du relais d'irrigation (`OPEN` si humidité < 20%, `CLOSE` si > 40%).
- **`finance`** : Modèle `Transaction` avec devises en **FCFA**, ventilation par postes de dépenses (engrais, semences, main d'œuvre, carburant) et bilans de marge nette.
- **`sync`** : Endpoint de synchronisation bidirectionnelle (`/api/sync/push/`, `/api/sync/pull/`) garantissant la résilience offline.

### B. Application Mobile (Flutter 3.x / Dart)
- Architecture `Provider` pour la gestion d'état (`AuthProvider`, `FarmProvider`, `SyncProvider`).
- Persistance locale via SQLite (`OfflineDatabase`) pour la prise en charge complète hors-ligne dans les zones rurales isolées.
- Écrans développés : `SplashScreen`, `LoginScreen`, `RegisterScreen`, `HomeScreen`, `FarmsScreen`, `SmartIrrigationScreen`, `AiDiagnosisScreen`, `IotSensorsScreen`, `WeatherScreen`, `FinanceScreen`, `SyncScreen`.

### C. Portail Web (`web/`)
- Interface responsive (Desktop, Tablette, Mobile) basée sur un Design System Sahélien (Vert Émeraude `#1B4D3E`, Or `#D4A373`, Terracotta `#C85A32`).
- Graphiques financiers en FCFA, simulateur de capteur d'humidité du sol en direct, scanner IA de feuilles et prévisions météo.

---

## 3. Modèles de Données Actuels dans la Base

| Application | Modèle | Champs Majeurs |
| :--- | :--- | :--- |
| **accounts** | `User` | `phone_number`, `first_name`, `last_name`, `region`, `role` |
| **farms** | `Farm` | `owner`, `name`, `region`, `created_at` |
| **farms** | `Field` | `farm`, `name`, `crop_type`, `area_ha`, `latitude`, `longitude` |
| **crops** | `Crop` | `name`, `category`, `optimal_soil_moisture_min/max`, `growth_duration_days` |
| **crops** | `CropCycle` | `field`, `crop`, `planting_date`, `status` |
| **iot** | `IoTDevice` | `device_token`, `field`, `name`, `sensor_type`, `location_description`, `is_active`, `last_seen` |
| **iot** | `TelemetryData` | `device`, `soil_moisture_pct`, `air_temperature_c`, `air_humidity_pct`, `relay_command`, `battery_voltage`, `timestamp` |
| **ai_diagnosis**| `PlantDiagnosis` | `user`, `field`, `crop_type`, `image`, `detected_disease`, `confidence_score`, `treatment_recommendation` |
| **finance** | `Transaction` | `user`, `farm`, `transaction_type`, `category`, `amount_fcfa`, `date` |
| **alerts** | `Alert` | `user`, `farm`, `alert_type`, `severity`, `title`, `message`, `is_read` |

---

## 4. Limitation Actuelle & Dette Technique Identifiée

1. **Couplage Matériel Étroit (Pas Hardware-Agnostic) :**
   - Le module `iot` actuel présuppose la présence de boîtiers ESP32 envoyant des requêtes HTTP POST structurées selon un format unique (`soil_moisture_pct`, `air_temperature_c`, `air_humidity_pct`).
   - Aucune couche d'adaptation pour d'autres fabricants (LoRaWAN, MQTT, Modbus, API tierces, stations météo autonomes).
2. **Absence de Validation & Qualité de Données (Data Quality) :**
   - Les valeurs aberrantes (ex: humidité négative `-5%` ou température `180°C` dues à un capteur défaillant) sont enregistrées directement sans filtre de qualité (`VALID`, `SUSPICIOUS`, `INVALID`).
3. **Absence de Normalisation des Unités :**
   - Le système n'accepte que les degrés Celsius (°C) et les pourcentages (%). Si une station météo ou sonde étrangère envoie des degrés Fahrenheit (°F) ou une tension brute, aucune couche de conversion n'existe.
4. **Gestion Simplifiée des Équipements (Device Status) :**
   - Les statuts de communication se limitent à `is_active` (booléen) sans gestion dynamique des états d'avertissement (`ONLINE`, `OFFLINE`, `WARNING`, `ERROR`, `MAINTENANCE`).
5. **Moteur d'Alertes non Couplé à un Rule Engine Souple :**
   - Les seuils d'irrigation sont codés en dur dans `views.py` (`SOIL_MOISTURE_LOW_THRESHOLD = 20.0`) au lieu d'utiliser un moteur de règles paramétrable par parcelle/culture.
