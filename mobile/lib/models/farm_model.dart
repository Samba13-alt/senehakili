class FieldModel {
  final int id;
  final String name;
  final double areaHa;
  final String soilType;

  FieldModel({
    required this.id,
    required this.name,
    required this.areaHa,
    required this.soilType,
  });

  factory FieldModel.fromJson(Map<String, dynamic> json) {
    return FieldModel(
      id: json['id'] ?? 0,
      name: json['name'] ?? '',
      areaHa: (json['area_ha'] as num?)?.toDouble() ?? 0.0,
      soilType: json['soil_type'] ?? '',
    );
  }
}

class FarmModel {
  final int id;
  final String name;
  final String region;
  final String? circle;
  final double areaHa;
  final int fieldsCount;
  final List<FieldModel> fields;

  FarmModel({
    required this.id,
    required this.name,
    required this.region,
    this.circle,
    required this.areaHa,
    required this.fieldsCount,
    required this.fields,
  });

  factory FarmModel.fromJson(Map<String, dynamic> json) {
    var rawFields = json['fields'] as List? ?? [];
    List<FieldModel> fieldsList = rawFields.map((f) => FieldModel.fromJson(f)).toList();

    return FarmModel(
      id: json['id'] ?? 0,
      name: json['name'] ?? '',
      region: json['region'] ?? '',
      circle: json['circle'],
      areaHa: (json['area_ha'] as num?)?.toDouble() ?? 0.0,
      fieldsCount: json['fields_count'] ?? fieldsList.length,
      fields: fieldsList,
    );
  }
}
