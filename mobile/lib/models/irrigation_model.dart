class IrrigationRecommendationModel {
  final String crop;
  final String statusCode;
  final String recommendationTitle;
  final String recommendationText;
  final String urgency;
  final double forecastRain3DaysMm;

  IrrigationRecommendationModel({
    required this.crop,
    required this.statusCode,
    required this.recommendationTitle,
    required this.recommendationText,
    required this.urgency,
    required this.forecastRain3DaysMm,
  });

  factory IrrigationRecommendationModel.fromJson(Map<String, dynamic> json) {
    var metrics = json['metrics'] as Map<String, dynamic>? ?? {};
    return IrrigationRecommendationModel(
      crop: json['crop'] ?? 'Culture',
      statusCode: json['status_code'] ?? 'UNKNOWN',
      recommendationTitle: json['recommendation_title'] ?? 'Recommendation',
      recommendationText: json['recommendation_text'] ?? '',
      urgency: json['urgency'] ?? 'LOW',
      forecastRain3DaysMm: (metrics['forecast_rain_3days_mm'] as num?)?.toDouble() ?? 0.0,
    );
  }
}
