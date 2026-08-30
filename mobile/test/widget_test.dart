import 'package:flutter_test/flutter_test.dart';
import 'package:mobile/main.dart';

void main() {
  testWidgets('SƐ̀NƐHAKILI Smoke test', (WidgetTester tester) async {
    await tester.pumpWidget(const SeneHakiliApp());
    expect(find.text('SƐ̀NƐHAKILI'), findsOneWidget);
  });
}
