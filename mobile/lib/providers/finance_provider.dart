import 'dart:convert';
import 'package:flutter/material.dart';
import '../core/network/api_client.dart';
import '../models/finance_model.dart';

class FinanceProvider with ChangeNotifier {
  FinanceSummaryModel? _summary;
  bool _isLoading = false;

  FinanceSummaryModel? get summary => _summary;
  bool get isLoading => _isLoading;

  Future<void> fetchSummary() async {
    _isLoading = true;
    notifyListeners();

    try {
      final response = await ApiClient.get('/finance/summary/');
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        _summary = FinanceSummaryModel.fromJson(data);
      }
    } catch (e) {
      // Graceful fallback
    }

    _isLoading = false;
    notifyListeners();
  }
}
