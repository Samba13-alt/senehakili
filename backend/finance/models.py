from django.db import models
from crops.models import CropCycle

class Expense(models.Model):
    class Category(models.TextChoices):
        SEEDS = 'seeds', 'Semences'
        FERTILIZER_NPK = 'fertilizer_npk', 'Engrais NPK'
        FERTILIZER_UREA = 'fertilizer_urea', 'Engrais Urée'
        LABOR = 'labor', 'Main-d\'œuvre'
        FUEL = 'fuel', 'Carburant pompe / Motopompe'
        PESTICIDE = 'pesticide', 'Produit phytosanitaire'
        TRANSPORT = 'transport', 'Transport / Logistique'
        EQUIPMENT = 'equipment', 'Outillage / Matériel'
        OTHER = 'other', 'Autre dépense'

    crop_cycle = models.ForeignKey(CropCycle, on_delete=models.CASCADE, related_name='expenses', verbose_name="Campagne agricole")
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.SEEDS, verbose_name="Catégorie")
    description = models.CharField(max_length=255, blank=True, null=True, verbose_name="Description")
    amount_fcfa = models.FloatField(verbose_name="Montant (FCFA)")
    date = models.DateField(verbose_name="Date de la dépense")
    sync_id = models.CharField(max_length=64, unique=True, blank=True, null=True, verbose_name="UUID Synchro Offline")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.get_category_display()} - {self.amount_fcfa:,} FCFA ({self.date})"


class Income(models.Model):
    crop_cycle = models.ForeignKey(CropCycle, on_delete=models.CASCADE, related_name='incomes', verbose_name="Campagne agricole")
    buyer_name = models.CharField(max_length=150, blank=True, null=True, verbose_name="Nom de l'acheteur")
    quantity_kg = models.FloatField(default=0.0, verbose_name="Quantité vendue (kg)")
    unit_price_fcfa = models.FloatField(default=0.0, verbose_name="Prix unitaire (FCFA / kg)")
    total_amount_fcfa = models.FloatField(verbose_name="Montant total (FCFA)")
    date = models.DateField(verbose_name="Date de vente")
    sync_id = models.CharField(max_length=64, unique=True, blank=True, null=True, verbose_name="UUID Synchro Offline")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def save(self, *args, **kwargs):
        if not self.total_amount_fcfa and self.quantity_kg and self.unit_price_fcfa:
            self.total_amount_fcfa = self.quantity_kg * self.unit_price_fcfa
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Vente {self.crop_cycle.crop.name} - {self.total_amount_fcfa:,} FCFA ({self.date})"
