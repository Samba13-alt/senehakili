class UserModel {
  final int id;
  final String phoneNumber;
  final String firstName;
  final String lastName;
  final String role;
  final String language;
  final String? region;

  UserModel({
    required this.id,
    required this.phoneNumber,
    required this.firstName,
    required this.lastName,
    required this.role,
    required this.language,
    this.region,
  });

  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id'] ?? 0,
      phoneNumber: json['phone_number'] ?? '',
      firstName: json['first_name'] ?? '',
      lastName: json['last_name'] ?? '',
      role: json['role'] ?? 'farmer',
      language: json['language'] ?? 'fr',
      region: json['region'],
    );
  }
}
