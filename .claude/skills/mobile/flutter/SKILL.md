---
name: flutter
description: "Build a bounded Flutter counter and distinguish pure Dart from widget and device testing."
category: mobile
tags: [flutter, dart, mobile, cross-platform, widgets, state, ios, android]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-26
updated: 2026-12-13
author: ssrjkk
---

# Flutter

> Exercise one transition in a Flutter widget and in ordinary Dart.

## Quick Start
Start a fresh app using the stable Flutter channel. The empty template avoids unused demo code.

```bash
flutter create --empty counter_lab
cd counter_lab
mkdir -p test
```

## When to Use
- When local widget state is enough to implement an interaction.
- When extracting logic makes boundary cases independent of rendering.

## Best Practices
- Use setState for local sync changes; keep I/O outside its callback.
- Widget tests trigger frames with pump/pumpAndSettle. They don't verify device plugins.

## Dependencies
Flutter stable SDK (bundles Dart); Android/iOS device smoke tests need their platform toolchain.

## Examples
Save the main app, one pure transition, and the widget test in the generated project.

`lib/counter.dart`

```dart
int increment(int count) => count < 3 ? count + 1 : 3;
```

`lib/main.dart`

```dart
import 'package:flutter/material.dart';
import 'counter.dart';

void main() => runApp(const MaterialApp(home: CounterScreen()));

class CounterScreen extends StatefulWidget {
  const CounterScreen({super.key});

  @override
  State<CounterScreen> createState() => _CounterScreenState();
}

class _CounterScreenState extends State<CounterScreen> {
  int count = 0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text('Count: $count'),
            ElevatedButton(
              onPressed: count >= 3 ? null : () => setState(() => count = increment(count)),
              child: const Text('Add'),
            ),
          ],
        ),
      ),
    );
  }
}
```

`test/counter_test.dart`

```dart
import 'package:counter_lab/main.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('caps count and disables the button', (tester) async {
    await tester.pumpWidget(const MaterialApp(home: CounterScreen()));
    for (var i = 0; i < 3; i++) {
      await tester.tap(find.text('Add'));
      await tester.pump();
    }
    expect(find.text('Count: 3'), findsOneWidget);
    expect(tester.widget<ElevatedButton>(find.byType(ElevatedButton)).onPressed, isNull);
  });
}
```

## Step-by-Step
1. Run the widget test.
2. Launch on a configured emulator/device and compare behavior.
3. Keep application build checks separate from plugin/integration checks.

```bash
flutter test test/counter_test.dart
flutter run
```

## Validation
Three taps reach Count: 3, with Add disabled. Only the full widget test checks Flutter interaction. A Dart-only check covers the state transition, not the widget.

## Troubleshooting
Target this test file if the generator left an unrelated demo test. Check `flutter doctor` for missing platform tooling.

[Widget testing](https://docs.flutter.dev/cookbook/testing/widget/introduction) · [Testing levels](https://docs.flutter.dev/testing/overview)
