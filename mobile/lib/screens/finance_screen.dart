import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../core/constants/app_colors.dart';
import '../providers/finance_provider.dart';

class FinanceScreen extends StatelessWidget {
  const FinanceScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final financeProv = Provider.of<FinanceProvider>(context);
    final summary = financeProv.summary;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Gestion Financière FCFA'),
        backgroundColor: AppColors.primary,
        foregroundColor: Colors.white,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Net Profit Banner
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                color: (summary?.netProfitFcfa ?? 0) >= 0 ? AppColors.success : AppColors.danger,
                borderRadius: BorderRadius.circular(20),
              ),
              child: Column(
                children: [
                  const Text(
                    'BÉNÉFICE NET ESTIMÉ',
                    style: TextStyle(color: Colors.white70, fontWeight: FontWeight.bold, fontSize: 12),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    '${summary?.netProfitFcfa.toStringAsFixed(0) ?? "0"} FCFA',
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 28,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Coût par Hectare: ${summary?.costPerHectareFcfa.toStringAsFixed(0) ?? "0"} FCFA/ha',
                    style: const TextStyle(color: Colors.white70, fontSize: 13),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 24),

            const Text(
              'Répartition des Coûts',
              style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: AppColors.primary),
            ),
            const SizedBox(height: 12),
            _buildCostCategory('Engrais NPK & Urée', '120 000 FCFA', 0.45, Colors.amber),
            _buildCostCategory('Semences (Maïs Koba)', '45 000 FCFA', 0.20, Colors.green),
            _buildCostCategory('Main d\'œuvre (Désherbage)', '60 000 FCFA', 0.25, Colors.blue),
            _buildCostCategory('Carburant Pompe', '25 000 FCFA', 0.10, Colors.redAccent),
          ],
        ),
      ),
    );
  }

  Widget _buildCostCategory(String label, String amount, double ratio, Color color) {
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(label, style: const TextStyle(fontWeight: FontWeight.bold)),
                Text(amount, style: const TextStyle(fontWeight: FontWeight.bold, color: AppColors.primary)),
              ],
            ),
            const SizedBox(height: 8),
            LinearProgressIndicator(
              value: ratio,
              backgroundColor: Colors.grey.shade200,
              color: color,
              minHeight: 8,
              borderRadius: BorderRadius.circular(4),
            )
          ],
        ),
      ),
    );
  }
}
