import 'dart:convert';
import 'package:flutter/material.dart';
import '../core/network/api_client.dart';
import '../models/farm_model.dart';

class FarmProvider with ChangeNotifier {
  List<FarmModel> _farms = [];
  bool _isLoading = false;
  String? _errorMessage;

  List<FarmModel> get farms => _farms;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;

  double get totalAreaHa => _farms.fold(0.0, (sum, item) => sum + item.areaHa);
  int get totalFieldsCount => _farms.fold(0, (sum, item) => sum + item.fieldsCount);

  Future<void> fetchFarms() async {
    _isLoading = true;
    notifyListeners();

    try {
      final response = await ApiClient.get('/farms/farms/');
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final results = data['results'] as List? ?? [];
        _farms = results.map((item) => FarmModel.fromJson(item)).toList();
      }
    } catch (e) {
      _errorMessage = 'Erreur lors du chargement des fermes.';
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<bool> addFarm(String name, String region, String circle, double areaHa) async {
    try {
      final response = await ApiClient.post('/farms/farms/', {
        'name': name,
        'region': region,
        'circle': circle,
        'area_ha': areaHa,
      });

      if (response.statusCode == 201) {
        await fetchFarms();
        return true;
      }
    } catch (e) {
      _errorMessage = 'Erreur lors de la création.';
    }
    return false;
  }
}
