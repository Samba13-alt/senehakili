from django.db import models
from django.conf import settings

class Farm(models.Model):
    class FarmType(models.TextChoices):
        FAMILY = 'family', 'Exploitation Familiale'
        COMMERCIAL = 'commercial', 'Ferme Commerciale'
        COOPERATIVE = 'cooperative', 'Coopérative'

    class IrrigationType(models.TextChoices):
        RAIN_FED = 'rain_fed', 'Pluviale'
        MANUAL = 'manual', 'Manuel / Arrosoir'
        MOTOR_PUMP = 'motor_pump', 'Motopompe (Gasoil/Essence)'
        SOLAR_PUMP = 'solar_pump', 'Pompage Solaire'
        DRIP = 'drip', 'Goutte-à-goutte'
        GRAVITY = 'gravity', 'Gravitationnel / Canaux'

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='farms', verbose_name="Propriétaire")
    name = models.CharField(max_length=150, verbose_name="Nom de la ferme")
    region = models.CharField(max_length=100, verbose_name="Région")
    circle = models.CharField(max_length=100, blank=True, null=True, verbose_name="Cercle")
    commune = models.CharField(max_length=100, blank=True, null=True, verbose_name="Commune")
    village = models.CharField(max_length=100, blank=True, null=True, verbose_name="Village / Secteur")
    
    latitude = models.FloatField(blank=True, null=True, verbose_name="Latitude")
    longitude = models.FloatField(blank=True, null=True, verbose_name="Longitude")
    
    area_ha = models.FloatField(default=1.0, verbose_name="Superficie totale (Hectares)")
    farm_type = models.CharField(max_length=30, choices=FarmType.choices, default=FarmType.FAMILY)
    irrigation_type = models.CharField(max_length=30, choices=IrrigationType.choices, default=IrrigationType.RAIN_FED)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.region})"


class Field(models.Model):
    class SoilType(models.TextChoices):
        SANDY = 'sandy', 'Sableux (Sɛnɛbugu)'
        CLAY = 'clay', 'Argileux (Bɔgɔ)'
        LOAMY = 'loamy', 'Limoneux / Fertile'
        HYDRO_MORPHE = 'hydro_morphic', 'Hydro-morphe / Bas-fond'
        GRAVELLY = 'gravelly', 'Gravillonnaire'

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='fields', verbose_name="Ferme")
    name = models.CharField(max_length=100, verbose_name="Nom de la parcelle")
    area_ha = models.FloatField(default=0.5, verbose_name="Superficie parcelle (Hectares)")
    soil_type = models.CharField(max_length=30, choices=SoilType.choices, default=SoilType.LOAMY, verbose_name="Type de sol")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.farm.name} ({self.area_ha} ha)"
