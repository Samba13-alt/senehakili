import 'dart:convert';
import 'package:flutter/material.dart';
import '../core/network/api_client.dart';
import '../models/weather_model.dart';

class WeatherProvider with ChangeNotifier {
  List<WeatherModel> _forecast = [];
  bool _isLoading = false;

  List<WeatherModel> get forecast => _forecast;
  bool get isLoading => _isLoading;

  WeatherModel? get todayWeather => _forecast.isNotEmpty ? _forecast.first : null;

  Future<void> fetchWeather({int? farmId}) async {
    _isLoading = true;
    notifyListeners();

    try {
      final endpoint = farmId != null ? '/weather/forecast/?farm_id=$farmId' : '/weather/forecast/';
      final response = await ApiClient.get(endpoint);
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final list = data['forecast'] as List? ?? [];
        _forecast = list.map((item) => WeatherModel.fromJson(item)).toList();
      }
    } catch (e) {
      // Handle gracefully
    }

    _isLoading = false;
    notifyListeners();
  }
}
