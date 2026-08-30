class WeatherModel {
  final int id;
  final double temperature;
  final double humidity;
  final double rainfallMm;
  final double windSpeedKmh;
  final String weatherCondition;
  final String forecastDate;

  WeatherModel({
    required this.id,
    required this.temperature,
    required this.humidity,
    required this.rainfallMm,
    required this.windSpeedKmh,
    required this.weatherCondition,
    required this.forecastDate,
  });

  factory WeatherModel.fromJson(Map<String, dynamic> json) {
    return WeatherModel(
      id: json['id'] ?? 0,
      temperature: (json['temperature'] as num?)?.toDouble() ?? 30.0,
      humidity: (json['humidity'] as num?)?.toDouble() ?? 45.0,
      rainfallMm: (json['rainfall_mm'] as num?)?.toDouble() ?? 0.0,
      windSpeedKmh: (json['wind_speed_kmh'] as num?)?.toDouble() ?? 10.0,
      weatherCondition: json['weather_condition'] ?? 'Ensoleillé',
      forecastDate: json['forecast_date'] ?? '',
    );
  }
}
