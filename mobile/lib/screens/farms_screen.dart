import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../core/constants/app_colors.dart';
import '../providers/farm_provider.dart';

class FarmsScreen extends StatelessWidget {
  const FarmsScreen({super.key});

  void _showAddFarmDialog(BuildContext context) {
    final nameCtrl = TextEditingController();
    final circleCtrl = TextEditingController();
    final areaCtrl = TextEditingController(text: '2.5');
    String selectedRegion = 'Sikasso';

    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Ajouter une Ferme'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: nameCtrl,
                decoration: const InputDecoration(labelText: 'Nom de la Ferme'),
              ),
              TextField(
                controller: circleCtrl,
                decoration: const InputDecoration(labelText: 'Cercle (ex: Koutiala)'),
              ),
              TextField(
                controller: areaCtrl,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Superficie (ha)'),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(),
            child: const Text('Annuler'),
          ),
          ElevatedButton(
            onPressed: () async {
              if (nameCtrl.text.isNotEmpty) {
                double area = double.tryParse(areaCtrl.text) ?? 1.0;
                await Provider.of<FarmProvider>(context, listen: false).addFarm(
                  nameCtrl.text.trim(),
                  selectedRegion,
                  circleCtrl.text.trim(),
                  area,
                );
                if (ctx.mounted) Navigator.of(ctx).pop();
              }
            },
            style: ElevatedButton.styleFrom(backgroundColor: AppColors.primary),
            child: const Text('Créer', style: TextStyle(color: Colors.white)),
          )
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final farmProv = Provider.of<FarmProvider>(context);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Mes Exploitations'),
        backgroundColor: AppColors.primary,
        foregroundColor: Colors.white,
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => _showAddFarmDialog(context),
        backgroundColor: AppColors.primary,
        child: const Icon(Icons.add, color: Colors.white),
      ),
      body: farmProv.isLoading
          ? const Center(child: CircularProgressIndicator())
          : farmProv.farms.isEmpty
              ? Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      const Icon(Icons.landscape_outlined, size: 64, color: AppColors.textSecondary),
                      const SizedBox(height: 16),
                      const Text(
                        'Aucune ferme enregistrée',
                        style: TextStyle(fontSize: 16, color: AppColors.textSecondary),
                      ),
                      const SizedBox(height: 12),
                      ElevatedButton(
                        onPressed: () => _showAddFarmDialog(context),
                        style: ElevatedButton.styleFrom(backgroundColor: AppColors.primary),
                        child: const Text('Ajouter une Ferme', style: TextStyle(color: Colors.white)),
                      )
                    ],
                  ),
                )
              : ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: farmProv.farms.length,
                  itemBuilder: (ctx, i) {
                    final farm = farmProv.farms[i];
                    return Card(
                      margin: const EdgeInsets.only(bottom: 12),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                      child: ListTile(
                        leading: Container(
                          padding: const EdgeInsets.all(10),
                          decoration: BoxDecoration(
                            color: AppColors.primary.withOpacity(0.1),
                            shape: BoxShape.circle,
                          ),
                          child: const Icon(Icons.eco, color: AppColors.primary),
                        ),
                        title: Text(
                          farm.name,
                          style: const TextStyle(fontWeight: FontWeight.bold),
                        ),
                        subtitle: Text(
                          'Région: ${farm.region} | ${farm.areaHa} ha | ${farm.fieldsCount} parcelles',
                        ),
                        trailing: const Icon(Icons.chevron_right),
                      ),
                    );
                  },
                ),
    );
  }
}
