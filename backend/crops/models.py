from django.db import models
from farms.models import Field

class Crop(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nom de la culture")
    variety = models.CharField(max_length=100, blank=True, null=True, verbose_name="Variété (ex: Koba 101, Gambiaka)")
    water_need_mm_per_day = models.FloatField(default=5.0, verbose_name="Besoin moyen en eau (mm/jour)")
    growth_duration_days = models.IntegerField(default=90, verbose_name="Durée de croissance (jours)")
    category = models.CharField(max_length=50, default="Céréale", verbose_name="Catégorie")
    description = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.variety or 'Standard'})"


class CropCycle(models.Model):
    class Status(models.TextChoices):
        PLANNED = 'planned', 'Planifiée'
        ACTIVE = 'active', 'En cours'
        HARVESTED = 'harvested', 'Récoltée'
        FAILED = 'failed', 'Perdue / Échouée'

    field = models.ForeignKey(Field, on_delete=models.CASCADE, related_name='crop_cycles', verbose_name="Parcelle")
    crop = models.ForeignKey(Crop, on_delete=models.PROTECT, related_name='cycles', verbose_name="Culture")
    sowing_date = models.DateField(verbose_name="Date de semis")
    expected_harvest_date = models.DateField(blank=True, null=True, verbose_name="Date de récolte prévue")
    actual_harvest_date = models.DateField(blank=True, null=True, verbose_name="Date de récolte réelle")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-sowing_date']

    def __str__(self):
        return f"{self.crop.name} - {self.field.name} ({self.get_status_display()})"
