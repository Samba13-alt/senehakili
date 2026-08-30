import 'package:sqflite/sqflite.dart';
import 'package:path/path.dart';

class OfflineDatabase {
  static Database? _db;

  static Future<Database> get db async {
    if (_db != null) return _db!;
    _db = await _initDb();
    return _db!;
  }

  static Future<Database> _initDb() async {
    final dbPath = await getDatabasesPath();
    final path = join(dbPath, 'senehakili_offline.db');

    return await openDatabase(
      path,
      version: 1,
      onCreate: (db, version) async {
        await db.execute('''
          CREATE TABLE cached_farms (
            id INTEGER PRIMARY KEY,
            name TEXT,
            region TEXT,
            area_ha REAL,
            fields_count INTEGER
          )
        ''');

        await db.execute('''
          CREATE TABLE offline_expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sync_id TEXT UNIQUE,
            crop_cycle_id INTEGER,
            category TEXT,
            amount_fcfa REAL,
            description TEXT,
            date TEXT,
            synced INTEGER DEFAULT 0
          )
        ''');
      },
    );
  }

  static Future<void> saveOfflineExpense(Map<String, dynamic> expense) async {
    final database = await db;
    await database.insert(
      'offline_expenses',
      expense,
      conflictAlgorithm: ConflictAlgorithm.replace,
    );
  }

  static Future<List<Map<String, dynamic>>> getUnsyncedExpenses() async {
    final database = await db;
    return await database.query(
      'offline_expenses',
      where: 'synced = ?',
      whereArgs: [0],
    );
  }

  static Future<void> markExpenseSynced(String syncId) async {
    final database = await db;
    await database.update(
      'offline_expenses',
      {'synced': 1},
      where: 'sync_id = ?',
      whereArgs: [syncId],
    );
  }
}
