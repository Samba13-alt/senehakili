from django.contrib import admin
from .models import PlantDiagnosis


@admin.register(PlantDiagnosis)
class PlantDiagnosisAdmin(admin.ModelAdmin):
    list_display = ['user', 'crop_type', 'detected_disease', 'confidence_score', 'created_at']
    list_filter = ['crop_type', 'created_at']
    search_fields = ['user__phone_number', 'detected_disease']
    readonly_fields = ['created_at']
