import requests
import datetime
from .models import WeatherData
from farms.models import Farm

REGION_COORDINATES = {
    'bamako': (12.6392, -8.0029),
    'sikasso': (11.3176, -5.6665),
    'segou': (13.4317, -6.2157),
    'ségou': (13.4317, -6.2157),
    'mopti': (14.4843, -4.1829),
    'kayes': (14.4469, -11.4441),
    'koutiala': (12.3917, -5.4642),
    'gao': (16.2717, -0.0447),
    'tombouctou': (16.7735, -3.0074),
    'bougouni': (11.4167, -7.4833),
    'san': (13.3000, -4.9000),
}

class WeatherService:
    @staticmethod
    def get_coordinates_for_farm(farm: Farm):
        if farm.latitude and farm.longitude:
            return farm.latitude, farm.longitude
        
        region_key = (farm.region or '').strip().lower()
        if region_key in REGION_COORDINATES:
            return REGION_COORDINATES[region_key]
        
        # Default to Bamako, Mali
        return REGION_COORDINATES['bamako']

    @classmethod
    def fetch_and_cache_forecast(cls, farm: Farm):
        lat, lon = cls.get_coordinates_for_farm(farm)
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&"
            f"daily=temperature_2m_max,temperature_2m_min,relative_humidity_2m_mean,precipitation_sum,wind_speed_10m_max&"
            f"timezone=Africa%2FAbidjan"
        )
        
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                daily = data.get('daily', {})
                dates = daily.get('time', [])
                max_temps = daily.get('temperature_2m_max', [])
                min_temps = daily.get('temperature_2m_min', [])
                humidity = daily.get('relative_humidity_2m_mean', [])
                rain = daily.get('precipitation_sum', [])
                wind = daily.get('wind_speed_10m_max', [])

                records = []
                for idx, d_str in enumerate(dates):
                    f_date = datetime.datetime.strptime(d_str, "%Y-%m-%d").date()
                    t_avg = (max_temps[idx] + min_temps[idx]) / 2.0 if idx < len(max_temps) else 30.0
                    h_val = humidity[idx] if idx < len(humidity) else 45.0
                    r_val = rain[idx] if idx < len(rain) else 0.0
                    w_val = wind[idx] if idx < len(wind) else 10.0

                    weather_record, _ = WeatherData.objects.update_or_create(
                        farm=farm,
                        forecast_date=f_date,
                        defaults={
                            'temperature': round(t_avg, 1),
                            'humidity': round(h_val, 1),
                            'rainfall_mm': round(r_val, 1),
                            'wind_speed_kmh': round(w_val, 1),
                            'weather_condition': 'Pluie prévue' if r_val > 5.0 else ('Nuageux' if r_val > 0 else 'Ensoleillé')
                        }
                    )
                    records.append(weather_record)
                return records
        except Exception as e:
            pass

        # Return cached records if network call fails
        today = datetime.date.today()
        return WeatherData.objects.filter(farm=farm, forecast_date__gte=today)
