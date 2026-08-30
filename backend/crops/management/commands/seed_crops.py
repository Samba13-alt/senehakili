from django.core.management.base import BaseCommand
from crops.models import Crop

DEFAULT_CROPS = [
    {"name": "Maïs", "variety": "Koba 101", "water_need_mm_per_day": 5.5, "growth_duration_days": 90, "category": "Céréale"},
    {"name": "Riz", "variety": "Gambiaka", "water_need_mm_per_day": 8.0, "growth_duration_days": 120, "category": "Céréale"},
    {"name": "Mil", "variety": "Souna", "water_need_mm_per_day": 3.5, "growth_duration_days": 85, "category": "Céréale"},
    {"name": "Sorgho", "variety": "CSM 388", "water_need_mm_per_day": 4.0, "growth_duration_days": 100, "category": "Céréale"},
    {"name": "Coton", "variety": "N'Kourala", "water_need_mm_per_day": 6.0, "growth_duration_days": 150, "category": "Rente"},
    {"name": "Arachide", "variety": "Fleur 11", "water_need_mm_per_day": 4.5, "growth_duration_days": 90, "category": "Légumineuse"},
    {"name": "Oignon", "variety": "Violet de Galmi", "water_need_mm_per_day": 6.5, "growth_duration_days": 110, "category": "Maraîchage"},
    {"name": "Tomate", "variety": "Roma", "water_need_mm_per_day": 6.0, "growth_duration_days": 80, "category": "Maraîchage"},
    {"name": "Pomme de terre", "variety": "Spunta", "water_need_mm_per_day": 5.0, "growth_duration_days": 90, "category": "Tubercule"},
    {"name": "Mangue", "variety": "Amélie / Kent", "water_need_mm_per_day": 7.0, "growth_duration_days": 365, "category": "Arboriculture"},
]

class Command(BaseCommand):
    help = "Initialise le catalogue des cultures du Mali"

    def handle(self, *args, **options):
        count = 0
        for crop_data in DEFAULT_CROPS:
            crop, created = Crop.objects.get_or_create(
                name=crop_data["name"],
                defaults=crop_data
            )
            if created:
                count += 1
        self.stdout.write(self.style.SUCCESS(f"Catalogue des cultures initialisé : {count} nouvelles cultures créées."))
