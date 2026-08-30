import datetime
from farms.models import Field
from crops.models import CropCycle
from weather.services import WeatherService

class IrrigationRecommendationEngine:
    @classmethod
    def calculate_recommendation(cls, field: Field, manual_moisture_percentage: float = None):
        farm = field.farm
        
        # Get active crop cycle for this field
        active_cycle = CropCycle.objects.filter(field=field, status=CropCycle.Status.ACTIVE).first()
        crop_name = active_cycle.crop.name if active_cycle else "Culture indéterminée"
        daily_water_need_mm = active_cycle.crop.water_need_mm_per_day if active_cycle else 5.0

        # Adjust water retention factor by soil type
        soil_retention_factors = {
            Field.SoilType.SANDY: 0.7,      # Draine vite
            Field.SoilType.CLAY: 1.3,       # Retient beaucoup d'eau
            Field.SoilType.LOAMY: 1.0,      # Equilibré
            Field.SoilType.HYDRO_MORPHE: 1.4, # Bas-fond très humide
            Field.SoilType.GRAVELLY: 0.6    # Draine très vite
        }
        retention = soil_retention_factors.get(field.soil_type, 1.0)

        # Get forecast for farm
        weather_records = WeatherService.fetch_and_cache_forecast(farm)
        next_3_days_rain = 0.0
        today_temp = 32.0

        if weather_records:
            records_list = list(weather_records)[:3]
            next_3_days_rain = sum(r.rainfall_mm for r in records_list)
            if len(records_list) > 0:
                today_temp = records_list[0].temperature

        # Calculation logic
        effective_need_mm = (daily_water_need_mm * 2.0) / retention

        status_code = "UNKNOWN"
        recommendation_title = "Données insuffisantes"
        recommendation_text = ""
        urgency = "LOW"

        if next_3_days_rain >= effective_need_mm:
            status_code = "NO_IRRIGATION_NEEDED"
            recommendation_title = "🌧️ Pluie prévue — Irrigation non recommandée"
            recommendation_text = f"Des précipitations de {next_3_days_rain:.1f} mm sont prévues dans les 3 prochains jours. L'apport naturel en eau est suffisant pour le sol de type '{field.get_soil_type_display()}'."
            urgency = "NONE"
        elif manual_moisture_percentage is not None and manual_moisture_percentage < 25.0:
            status_code = "IRRIGATION_RECOMMENDED"
            recommendation_title = "⚠️ Humidité du sol faible — Irrigation recommandée"
            recommendation_text = f"L'humidité mesurée est de {manual_moisture_percentage:.1f}%. Avec des prévisions de pluie faibles ({next_3_days_rain:.1f} mm), une irrigation est fortement conseillée pour la culture de {crop_name}."
            urgency = "HIGH"
        elif next_3_days_rain < 3.0:
            status_code = "IRRIGATION_RECOMMENDED"
            recommendation_title = "💧 Sol sec & Pluie faible — Envisager l'irrigation"
            recommendation_text = f"Faible prévision de pluie ({next_3_days_rain:.1f} mm). Température estimée à {today_temp:.1f}°C. Au vu des besoins de la culture de {crop_name}, prévoyez une irrigation adaptée."
            urgency = "MEDIUM"
        else:
            status_code = "MONITOR"
            recommendation_title = "🌦️ Surveillance conseillée"
            recommendation_text = f"Pluie légère prévue ({next_3_days_rain:.1f} mm). Vérifiez l'humidité du sol avant d'irriguer."
            urgency = "LOW"

        return {
            'field': {
                'id': field.id,
                'name': field.name,
                'area_ha': field.area_ha,
                'soil_type': field.get_soil_type_display(),
            },
            'crop': crop_name,
            'status_code': status_code,
            'recommendation_title': recommendation_title,
            'recommendation_text': recommendation_text,
            'urgency': urgency,
            'metrics': {
                'forecast_rain_3days_mm': round(next_3_days_rain, 1),
                'daily_water_need_mm': daily_water_need_mm,
                'today_temperature_c': today_temp,
                'measured_moisture_pct': manual_moisture_percentage
            },
            'disclaimer': "Les conseils d'irrigation sont indicatifs et bases sur les modèles météo et agronomiques. Adapter selon l'observation terrain."
        }
