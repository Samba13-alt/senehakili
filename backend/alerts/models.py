from django.db import models
from django.conf import settings
from farms.models import Farm


class Alert(models.Model):
    class AlertType(models.TextChoices):
        MOISTURE_LOW = 'moisture_low', 'Humidité faible'
        RAIN_HEAVY = 'rain_heavy', 'Fortes pluies prévues'
        BATTERY_LOW = 'battery_low', 'Batterie capteur faible'
        DISEASE_WARNING = 'disease_warning', 'Alerte maladie'
        DISEASE_RISK = 'disease_risk', 'Risque Pathologie IA'
        SYSTEM = 'system', 'Information Système'

    class Severity(models.TextChoices):
        INFO = 'info', 'Information'
        WARNING = 'warning', 'Avertissement'
        DANGER = 'danger', 'Danger / Urgent'

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='alerts', verbose_name="Ferme")
    alert_type = models.CharField(max_length=30, choices=AlertType.choices, default=AlertType.MOISTURE_LOW)
    title = models.CharField(max_length=200, verbose_name="Titre d'alerte")
    message = models.TextField(verbose_name="Message explicatif")
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.WARNING)
    is_read = models.BooleanField(default=False, verbose_name="Lue")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_severity_display()}] {self.title} - {self.farm.name}"


class DevicePushToken(models.Model):
    class Platform(models.TextChoices):
        ANDROID = 'android', 'Android Mobile'
        IOS = 'ios', 'iOS Mobile'
        WEB = 'web', 'Navigateur Web'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='push_tokens')
    token = models.CharField(max_length=255, unique=True, verbose_name="Jeton de notification FCM/Web")
    platform = models.CharField(max_length=20, choices=Platform.choices, default=Platform.WEB)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user} - {self.get_platform_display()} ({'Actif' if self.is_active else 'Inactif'})"
