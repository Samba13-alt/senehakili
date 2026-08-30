from django.db import models
from farms.models import Farm

class WeatherData(models.Model):
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='weather_records', verbose_name="Ferme")
    temperature = models.FloatField(verbose_name="Température (°C)")
    humidity = models.FloatField(verbose_name="Humidité relative (%)")
    rainfall_mm = models.FloatField(default=0.0, verbose_name="Précipitations (mm)")
    wind_speed_kmh = models.FloatField(default=0.0, verbose_name="Vitesse vent (km/h)")
    weather_condition = models.CharField(max_length=100, default="Ensoleillé", verbose_name="Conditions météo")
    forecast_date = models.DateField(verbose_name="Date prévision")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-forecast_date', '-created_at']
        unique_together = ['farm', 'forecast_date']

    def __str__(self):
        return f"Météo {self.farm.name} ({self.forecast_date}): {self.temperature}°C, {self.rainfall_mm}mm pluie"
