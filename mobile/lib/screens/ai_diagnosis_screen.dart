import 'dart:convert';
import 'package:flutter/material.dart';
import '../core/constants/app_colors.dart';
import '../core/network/api_client.dart';

class AiDiagnosisScreen extends StatefulWidget {
  const AiDiagnosisScreen({super.key});

  @override
  State<AiDiagnosisScreen> createState() => _AiDiagnosisScreenState();
}

class _AiDiagnosisScreenState extends State<AiDiagnosisScreen> {
  String _selectedCrop = 'Maïs';
  bool _isAnalyzing = false;
  Map<String, dynamic>? _result;
  String? _errorMessage;

  final List<Map<String, String>> _crops = [
    {'name': 'Maïs', 'icon': '🌽'},
    {'name': 'Riz', 'icon': '🌾'},
    {'name': 'Coton', 'icon': '🤍'},
    {'name': 'Tomate', 'icon': '🍅'},
  ];

  Future<void> _runDiagnosis() async {
    setState(() {
      _isAnalyzing = true;
      _result = null;
      _errorMessage = null;
    });

    try {
      final response = await ApiClient.post('/ai/diagnose/', {'crop_type': _selectedCrop});
      if (response.statusCode == 200) {
        setState(() => _result = jsonDecode(response.body));
      } else {
        setState(() => _errorMessage = 'Erreur lors du diagnostic.');
      }
    } catch (e) {
      setState(() => _errorMessage = 'Connexion au serveur impossible.');
    }

    setState(() => _isAnalyzing = false);
  }

  Color _confidenceColor(double score) {
    if (score >= 0.85) return AppColors.danger;
    if (score >= 0.65) return AppColors.warning;
    return AppColors.info;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.bgLight,
      appBar: AppBar(
        title: const Text('Diagnostic IA des Maladies'),
        backgroundColor: AppColors.primary,
        foregroundColor: Colors.white,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Hero banner
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  colors: [Color(0xFF1B4D3E), Color(0xFF2D8C62)],
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),
                borderRadius: BorderRadius.circular(20),
              ),
              child: const Column(
                children: [
                  Text('🔬', style: TextStyle(fontSize: 48)),
                  SizedBox(height: 8),
                  Text(
                    'Assistant IA - Santé des Cultures',
                    style: TextStyle(color: Colors.white, fontSize: 18, fontWeight: FontWeight.bold),
                    textAlign: TextAlign.center,
                  ),
                  SizedBox(height: 4),
                  Text(
                    'Sélectionnez votre culture et lancez l\'analyse',
                    style: TextStyle(color: Colors.white70, fontSize: 13),
                    textAlign: TextAlign.center,
                  ),
                ],
              ),
            ),

            const SizedBox(height: 24),
            const Text(
              'Sélectionner la Culture',
              style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: AppColors.primary),
            ),
            const SizedBox(height: 12),

            // Crop selector grid
            GridView.count(
              crossAxisCount: 4,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              crossAxisSpacing: 10,
              mainAxisSpacing: 10,
              children: _crops.map((crop) {
                final isSelected = _selectedCrop == crop['name'];
                return GestureDetector(
                  onTap: () => setState(() {
                    _selectedCrop = crop['name']!;
                    _result = null;
                  }),
                  child: AnimatedContainer(
                    duration: const Duration(milliseconds: 200),
                    decoration: BoxDecoration(
                      color: isSelected ? AppColors.primary : Colors.white,
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: isSelected ? AppColors.primary : Colors.grey.shade300,
                        width: 2,
                      ),
                      boxShadow: isSelected
                          ? [BoxShadow(color: AppColors.primary.withValues(alpha: 0.3), blurRadius: 8, offset: const Offset(0, 4))]
                          : [],
                    ),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Text(crop['icon']!, style: const TextStyle(fontSize: 28)),
                        const SizedBox(height: 4),
                        Text(
                          crop['name']!,
                          style: TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.bold,
                            color: isSelected ? Colors.white : AppColors.textPrimary,
                          ),
                        ),
                      ],
                    ),
                  ),
                );
              }).toList(),
            ),

            const SizedBox(height: 24),

            // Analyze button
            SizedBox(
              width: double.infinity,
              height: 52,
              child: ElevatedButton.icon(
                onPressed: _isAnalyzing ? null : _runDiagnosis,
                icon: _isAnalyzing
                    ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
                    : const Icon(Icons.biotech, color: Colors.white),
                label: Text(
                  _isAnalyzing ? 'Analyse en cours...' : 'LANCER L\'ANALYSE IA',
                  style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.white),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: AppColors.accent,
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                ),
              ),
            ),

            if (_errorMessage != null) ...[
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(color: AppColors.danger.withValues(alpha: 0.1), borderRadius: BorderRadius.circular(8)),
                child: Row(
                  children: [
                    const Icon(Icons.error_outline, color: AppColors.danger),
                    const SizedBox(width: 8),
                    Expanded(child: Text(_errorMessage!, style: const TextStyle(color: AppColors.danger))),
                  ],
                ),
              ),
            ],

            // Result card
            if (_result != null) ...[
              const SizedBox(height: 24),
              const Text(
                'Résultat du Diagnostic',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: AppColors.primary),
              ),
              const SizedBox(height: 12),

              // Disease name + confidence
              Card(
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                elevation: 4,
                child: Padding(
                  padding: const EdgeInsets.all(20.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          const Icon(Icons.coronavirus, color: AppColors.danger, size: 28),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Text(
                              _result!['detected_disease'] ?? '',
                              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: AppColors.danger),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 4),
                      Text(
                        _result!['scientific_name'] ?? '',
                        style: const TextStyle(fontStyle: FontStyle.italic, color: AppColors.textSecondary, fontSize: 13),
                      ),
                      const SizedBox(height: 16),

                      // Confidence bar
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          const Text('Indice de Confiance IA :', style: TextStyle(fontWeight: FontWeight.bold)),
                          Text(
                            '${((_result!['confidence_score'] as num) * 100).toStringAsFixed(0)}%',
                            style: TextStyle(
                              fontWeight: FontWeight.bold,
                              color: _confidenceColor((_result!['confidence_score'] as num).toDouble()),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      LinearProgressIndicator(
                        value: (_result!['confidence_score'] as num).toDouble(),
                        backgroundColor: Colors.grey.shade200,
                        color: _confidenceColor((_result!['confidence_score'] as num).toDouble()),
                        minHeight: 8,
                        borderRadius: BorderRadius.circular(4),
                      ),

                      const SizedBox(height: 20),
                      const Text('Symptômes Observés', style: TextStyle(fontWeight: FontWeight.bold, color: AppColors.primary)),
                      const SizedBox(height: 8),
                      Text(_result!['symptoms'] ?? '', style: const TextStyle(height: 1.6)),

                      const SizedBox(height: 16),
                      const Text('Traitement Recommandé', style: TextStyle(fontWeight: FontWeight.bold, color: AppColors.primary)),
                      const SizedBox(height: 8),
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: AppColors.primary.withValues(alpha: 0.05),
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(color: AppColors.primary.withValues(alpha: 0.2)),
                        ),
                        child: Text(
                          _result!['treatment_recommendation'] ?? '',
                          style: const TextStyle(height: 1.8),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
