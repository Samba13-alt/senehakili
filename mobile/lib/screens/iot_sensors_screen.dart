import 'dart:convert';
import 'package:flutter/material.dart';
import '../core/constants/app_colors.dart';
import '../core/network/api_client.dart';

class IotSensorsScreen extends StatefulWidget {
  const IotSensorsScreen({super.key});

  @override
  State<IotSensorsScreen> createState() => _IotSensorsScreenState();
}

class _IotSensorsScreenState extends State<IotSensorsScreen> {
  bool _isLoading = false;
  List<dynamic> _devices = [];
  String? _errorMessage;

  @override
  void initState() {
    super.initState();
    _loadDevices();
  }

  Future<void> _loadDevices() async {
    setState(() => _isLoading = true);
    try {
      final response = await ApiClient.get('/iot/devices/');
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() => _devices = data['results'] ?? []);
      } else {
        setState(() => _errorMessage = 'Erreur de chargement des capteurs.');
      }
    } catch (e) {
      setState(() => _errorMessage = 'Connexion au serveur impossible.');
    }
    setState(() => _isLoading = false);
  }

  Color _moistureColor(double? pct) {
    if (pct == null) return Colors.grey;
    if (pct < 20) return AppColors.danger;
    if (pct < 35) return AppColors.warning;
    return AppColors.success;
  }

  IconData _moistureIcon(double? pct) {
    if (pct == null) return Icons.sensors_off;
    if (pct < 20) return Icons.water_drop_outlined;
    if (pct < 35) return Icons.water_drop;
    return Icons.opacity;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Capteurs IoT ESP32'),
        backgroundColor: AppColors.primary,
        foregroundColor: Colors.white,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadDevices,
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: _loadDevices,
              child: Column(
                children: [
                  if (_errorMessage != null)
                    Container(
                      margin: const EdgeInsets.all(16),
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: AppColors.danger.withValues(alpha: 0.1),
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: Row(
                        children: [
                          const Icon(Icons.error_outline, color: AppColors.danger),
                          const SizedBox(width: 8),
                          Expanded(child: Text(_errorMessage!, style: const TextStyle(color: AppColors.danger))),
                        ],
                      ),
                    ),
                  Expanded(
                    child: _devices.isEmpty
                        ? Center(
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                const Icon(Icons.sensors_off, size: 64, color: AppColors.textSecondary),
                                const SizedBox(height: 16),
                                const Text(
                                  'Aucun capteur ESP32 enregistré',
                                  style: TextStyle(fontSize: 16, color: AppColors.textSecondary),
                                ),
                                const SizedBox(height: 8),
                                const Text(
                                  'Vos capteurs apparaîtront ici\naprès leur enregistrement.',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(color: AppColors.textSecondary, fontSize: 13),
                                ),
                                const SizedBox(height: 24),
                                // Demo sensor for testing
                                _buildDemoSensorCard(),
                              ],
                            ),
                          )
                        : ListView.builder(
                            padding: const EdgeInsets.all(16),
                            itemCount: _devices.length,
                            itemBuilder: (ctx, i) {
                              final device = _devices[i];
                              final latest = device['latest_reading'];
                              final double? soilMoisture = latest != null
                                  ? (latest['soil_moisture_pct'] as num?)?.toDouble()
                                  : null;
                              return _buildSensorCard(device, soilMoisture);
                            },
                          ),
                  ),
                ],
              ),
            ),
    );
  }

  Widget _buildSensorCard(Map<String, dynamic> device, double? soilMoisture) {
    final relayCmd = device['latest_reading']?['relay_command'] ?? 'IDLE';

    return Card(
      margin: const EdgeInsets.only(bottom: 16),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      elevation: 3,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: AppColors.primary.withValues(alpha: 0.1),
                    shape: BoxShape.circle,
                  ),
                  child: Icon(_moistureIcon(soilMoisture), color: AppColors.primary),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        device['name'] ?? 'Capteur',
                        style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                      ),
                      Text(
                        'Parcelle : ${device['field_name'] ?? 'N/A'}',
                        style: const TextStyle(color: AppColors.textSecondary, fontSize: 12),
                      ),
                    ],
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: (device['is_active'] == true ? AppColors.success : Colors.grey).withValues(alpha: 0.15),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Text(
                    device['is_active'] == true ? 'ACTIF' : 'HORS LIGNE',
                    style: TextStyle(
                      fontSize: 10,
                      fontWeight: FontWeight.bold,
                      color: device['is_active'] == true ? AppColors.success : Colors.grey,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(
                  child: _buildMetricTile(
                    'Humidité Sol',
                    soilMoisture != null ? '${soilMoisture.toStringAsFixed(1)}%' : 'N/A',
                    Icons.water_drop,
                    _moistureColor(soilMoisture),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: _buildMetricTile(
                    'Température Air',
                    device['latest_reading']?['air_temperature_c'] != null
                        ? '${device['latest_reading']['air_temperature_c']}°C'
                        : 'N/A',
                    Icons.thermostat,
                    AppColors.warning,
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: _buildMetricTile(
                    'Humidité Air',
                    device['latest_reading']?['air_humidity_pct'] != null
                        ? '${device['latest_reading']['air_humidity_pct']}%'
                        : 'N/A',
                    Icons.cloud,
                    AppColors.info,
                  ),
                ),
              ],
            ),
            if (relayCmd != 'IDLE') ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: (relayCmd == 'OPEN' ? AppColors.info : AppColors.success).withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(
                    color: (relayCmd == 'OPEN' ? AppColors.info : AppColors.success).withValues(alpha: 0.3),
                  ),
                ),
                child: Row(
                  children: [
                    Icon(
                      relayCmd == 'OPEN' ? Icons.play_circle : Icons.stop_circle,
                      color: relayCmd == 'OPEN' ? AppColors.info : AppColors.success,
                      size: 20,
                    ),
                    const SizedBox(width: 8),
                    Text(
                      relayCmd == 'OPEN'
                          ? '💧 Arrosage automatique ACTIVÉ'
                          : '✅ Arrosage automatique ARRÊTÉ',
                      style: TextStyle(
                        fontWeight: FontWeight.bold,
                        color: relayCmd == 'OPEN' ? AppColors.info : AppColors.success,
                        fontSize: 13,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildDemoSensorCard() {
    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 24),
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.grey.shade200),
      ),
      child: const Column(
        children: [
          Text('🔬 Aperçu Capteur (Démo)', style: TextStyle(fontWeight: FontWeight.bold, color: AppColors.primary)),
          SizedBox(height: 12),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              Column(
                children: [
                  Text('💧', style: TextStyle(fontSize: 24)),
                  Text('Sol: 18%', style: TextStyle(fontWeight: FontWeight.bold, color: AppColors.danger, fontSize: 12)),
                ],
              ),
              Column(
                children: [
                  Text('🌡️', style: TextStyle(fontSize: 24)),
                  Text('Temp: 36°C', style: TextStyle(fontWeight: FontWeight.bold, color: AppColors.warning, fontSize: 12)),
                ],
              ),
              Column(
                children: [
                  Text('☁️', style: TextStyle(fontSize: 24)),
                  Text('Air: 32%', style: TextStyle(fontWeight: FontWeight.bold, color: AppColors.info, fontSize: 12)),
                ],
              ),
            ],
          ),
          SizedBox(height: 8),
          Text(
            '🚨 Commande : OUVRIR ÉLECTROVANNE (Sol trop sec)',
            style: TextStyle(color: AppColors.danger, fontSize: 12, fontWeight: FontWeight.bold),
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }

  Widget _buildMetricTile(String label, String value, IconData icon, Color color) {
    return Container(
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Column(
        children: [
          Icon(icon, color: color, size: 20),
          const SizedBox(height: 4),
          Text(value, style: TextStyle(fontWeight: FontWeight.bold, color: color, fontSize: 14)),
          Text(label, style: const TextStyle(fontSize: 10, color: AppColors.textSecondary)),
        ],
      ),
    );
  }
}
