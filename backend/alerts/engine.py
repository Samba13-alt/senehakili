"""
SƐ̀NƐHAKILI — Smart Alert Engine & Decision Support
Analyzes soil moisture, weather forecasts, battery levels, data quality, and device offline status.
Generates explainable, deterministic alerts for farmers and dispatches real-time push notifications.
"""

from django.utils import timezone
from datetime import timedelta
from alerts.models import Alert
from iot.models import IoTDevice, TelemetryData, DataQuality, DeviceStatus
from weather.models import WeatherData
from alerts.push_service import PushNotificationService


class SmartAlertEngine:

    @classmethod
    def _create_alert_and_push(cls, farm, alert_type, severity, title, message) -> Alert:
        """
        Creates an Alert instance in database and immediately dispatches a real-time Push Notification.
        """
        alert, created = Alert.objects.get_or_create(
            farm=farm,
            alert_type=alert_type,
            title=title,
            defaults={
                'severity': severity,
                'message': message,
            }
        )
        if created and farm.owner:
            PushNotificationService.send_push_to_user(
                user=farm.owner,
                title=title,
                message=message,
                alert_id=alert.id,
            )
        return alert

    @classmethod
    def evaluate_field_telemetry(cls, device: IoTDevice, reading: TelemetryData):
        """
        Evaluates a newly ingested reading for a specific device and triggers explainable alerts.
        """
        farm = device.field.farm

        # 1. Data Quality Alert (Invalid or Suspicious Readings)
        if reading.quality_status == DataQuality.INVALID:
            cls._create_alert_and_push(
                farm=farm,
                alert_type=Alert.AlertType.SYSTEM,
                severity=Alert.Severity.WARNING,
                title=f"⚠️ Valeur aberrante sur {device.name}",
                message=(
                    f"Le capteur '{device.name}' a envoyé une mesure physiquement impossible "
                    f"({reading.soil_moisture_pct}% d'humidité). Vérifiez le branchement de la sonde."
                )
            )
            return

        elif reading.quality_status == DataQuality.SUSPICIOUS:
            cls._create_alert_and_push(
                farm=farm,
                alert_type=Alert.AlertType.SYSTEM,
                severity=Alert.Severity.INFO,
                title=f"⚡ Variation anormale sur {device.name}",
                message=(
                    f"Une variation brusque d'humidité a été détectée sur {device.field.name}. "
                    f"Mesure enregistrée: {reading.soil_moisture_pct}%."
                )
            )

        # 2. Soil Moisture & Rain Forecast Decision
        if reading.soil_moisture_pct is not None and reading.soil_moisture_pct < 20.0:
            today = timezone.now().date()
            forecast = WeatherData.objects.filter(farm=farm, forecast_date=today).first()
            rain_prob = 10.0
            if forecast and forecast.rainfall_mm > 5.0:
                rain_prob = 80.0

            if rain_prob < 30.0:
                cls._create_alert_and_push(
                    farm=farm,
                    alert_type=Alert.AlertType.MOISTURE_LOW,
                    severity=Alert.Severity.WARNING,
                    title=f"💧 Sol sec sur {device.field.name} ({reading.soil_moisture_pct}%)",
                    message=(
                        f"Pourquoi cette alerte ?\n"
                        f"• Humidité du sol faible : {reading.soil_moisture_pct}%\n"
                        f"• Probabilité de pluie faible : {rain_prob}%\n"
                        f"➔ Recommandation : Déclenchez l'irrigation sur la parcelle {device.field.name}."
                    )
                )

        # 3. Low Battery Alert
        if reading.battery_voltage is not None and reading.battery_voltage < 3.2:
            cls._create_alert_and_push(
                farm=farm,
                alert_type=Alert.AlertType.BATTERY_LOW,
                severity=Alert.Severity.WARNING,
                title=f"🔋 Batterie faible sur {device.name}",
                message=f"Le boîtier '{device.name}' signale une tension de batterie critique ({reading.battery_voltage}V)."
            )

    @classmethod
    def check_offline_devices(cls):
        """
        Scans all IoT devices across all manufacturers and alerts if any device has not communicated for > 24 hours.
        """
        cutoff = timezone.now() - timedelta(hours=24)
        offline_devices = IoTDevice.objects.filter(is_active=True, last_seen__lt=cutoff)

        for dev in offline_devices:
            dev.status = DeviceStatus.OFFLINE
            dev.save(update_fields=['status'])

            cls._create_alert_and_push(
                farm=dev.field.farm,
                alert_type=Alert.AlertType.SYSTEM,
                severity=Alert.Severity.DANGER,
                title=f"🔴 Capteur inactif : {dev.name}",
                message=(
                    f"Le capteur '{dev.name}' ({dev.get_protocol_display()}) n'a émis aucun signal depuis le {dev.last_seen.strftime('%d/%m/%Y à %H:%M') if dev.last_seen else 'longtemps'}.\n"
                    f"Vérifiez l'alimentation solaire et la couverture réseau."
                )
            )

    @classmethod
    def create_disease_alert(cls, user, crop_type: str, disease_name: str, severity: str, affected_area_pct: float):
        """
        Triggers a Disease Alert for the farmer's farms when a high-severity infection is detected via Vision AI.
        """
        from farms.models import Farm
        user_farms = Farm.objects.filter(owner=user)
        for farm in user_farms:
            severity_enum = Alert.Severity.DANGER if severity in ['SÉVÈRE', 'CRITICAL'] else Alert.Severity.WARNING
            cls._create_alert_and_push(
                farm=farm,
                alert_type=Alert.AlertType.DISEASE_RISK,
                severity=severity_enum,
                title=f"☣️ Alerte Pathologie : {disease_name} ({crop_type.upper()})",
                message=(
                    f"Un diagnostic IA récent sur {crop_type} a révélé la présence de '{disease_name}' "
                    f"avec un niveau de sévérité {severity} ({affected_area_pct}% du feuillage atteint).\n"
                    f"Consultez l'onglet 'Diagnostic IA' pour appliquer immédiatement les traitements préconisés."
                )
            )
