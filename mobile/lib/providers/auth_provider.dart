import 'dart:convert';
import 'package:flutter/material.dart';
import '../core/network/api_client.dart';
import '../models/user_model.dart';

class AuthProvider with ChangeNotifier {
  UserModel? _user;
  bool _isLoading = false;
  String? _errorMessage;

  UserModel? get user => _user;
  bool get isAuthenticated => _user != null;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;

  Future<bool> checkAuth() async {
    _isLoading = true;
    notifyListeners();

    try {
      final response = await ApiClient.get('/auth/me/');
      if (response.statusCode == 200) {
        _user = UserModel.fromJson(jsonDecode(response.body));
        _isLoading = false;
        notifyListeners();
        return true;
      }
    } catch (e) {
      _errorMessage = e.toString();
    }

    _isLoading = false;
    notifyListeners();
    return false;
  }

  Future<bool> login(String phone, String password) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final response = await ApiClient.post('/auth/login/', {
        'phone_number': phone,
        'password': password,
      });

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        await ApiClient.saveTokens(data['access'], data['refresh']);
        _user = UserModel.fromJson(data['user']);
        _isLoading = false;
        notifyListeners();
        return true;
      } else {
        _errorMessage = 'Identifiants incorrects ou compte inexistant.';
      }
    } catch (e) {
      _errorMessage = 'Impossible de se connecter au serveur.';
    }

    _isLoading = false;
    notifyListeners();
    return false;
  }

  Future<bool> register(String phone, String password, String firstName, String lastName, String region) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final response = await ApiClient.post('/auth/register/', {
        'phone_number': phone,
        'password': password,
        'first_name': firstName,
        'last_name': lastName,
        'region': region,
      });

      if (response.statusCode == 201) {
        final data = jsonDecode(response.body);
        await ApiClient.saveTokens(data['access'], data['refresh']);
        _user = UserModel.fromJson(data['user']);
        _isLoading = false;
        notifyListeners();
        return true;
      } else {
        _errorMessage = 'Erreur lors de l\'inscription.';
      }
    } catch (e) {
      _errorMessage = 'Erreur réseau.';
    }

    _isLoading = false;
    notifyListeners();
    return false;
  }

  Future<void> logout() async {
    await ApiClient.clearTokens();
    _user = null;
    notifyListeners();
  }
}
