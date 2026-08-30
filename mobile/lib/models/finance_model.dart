class FinanceSummaryModel {
  final String currency;
  final int totalFarms;
  final double totalAreaHa;
  final double totalExpensesFcfa;
  final double totalIncomesFcfa;
  final double netProfitFcfa;
  final double costPerHectareFcfa;

  FinanceSummaryModel({
    required this.currency,
    required this.totalFarms,
    required this.totalAreaHa,
    required this.totalExpensesFcfa,
    required this.totalIncomesFcfa,
    required this.netProfitFcfa,
    required this.costPerHectareFcfa,
  });

  factory FinanceSummaryModel.fromJson(Map<String, dynamic> json) {
    return FinanceSummaryModel(
      currency: json['currency'] ?? 'FCFA',
      totalFarms: json['total_farms'] ?? 0,
      totalAreaHa: (json['total_area_ha'] as num?)?.toDouble() ?? 1.0,
      totalExpensesFcfa: (json['total_expenses_fcfa'] as num?)?.toDouble() ?? 0.0,
      totalIncomesFcfa: (json['total_incomes_fcfa'] as num?)?.toDouble() ?? 0.0,
      netProfitFcfa: (json['net_profit_fcfa'] as num?)?.toDouble() ?? 0.0,
      costPerHectareFcfa: (json['cost_per_hectare_fcfa'] as num?)?.toDouble() ?? 0.0,
    );
  }
}
