---
name: flutter
description: "Соберите счётчик Flutter с границей и разделите проверки Dart, виджета и устройства."
category: mobile
tags: [flutter, mobile, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: flutter
author: ssrjkk
---

# Flutter

> Проверьте один переход в виджете Flutter и в обычном Dart.

## Быстрый старт
Создайте проект на стабильном Flutter. Пустой шаблон не добавляет лишнее демо.

```bash
flutter create --empty counter_lab
cd counter_lab
mkdir -p test
```

## Когда использовать
- Когда для взаимодействия достаточно состояния виджета.
- Когда выделенная логика позволяет проверить границы без отрисовки.

## Лучшие практики
- Используйте setState для локальных синхронных изменений; I/O оставляйте снаружи.
- Виджет-тесты рисуют кадры через pump/pumpAndSettle и не проверяют нативные плагины.

## Зависимости
Стабильный Flutter SDK включает Dart; для проверок на Android/iOS нужен набор инструментов платформы.

## Примеры
Сохраните главное приложение, чистый переход и виджет-тест в созданном проекте.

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

## По шагам
1. Запустите виджет-тест.
2. Запустите приложение на настроенном эмуляторе или устройстве.
3. Отдельно проверяйте сборку и плагины/интеграции.

```bash
flutter test test/counter_test.dart
flutter run
```

## Проверка
Три нажатия дают Count: 3 и отключают Add. Взаимодействие Flutter проверяет виджет-тест; чистый Dart проверяет только переход.

## Решение проблем
Запускайте конкретный файл, если генератор оставил посторонний демо-тест. Инструменты платформы проверяйте через `flutter doctor`.

[Widget testing](https://docs.flutter.dev/cookbook/testing/widget/introduction) · [Testing levels](https://docs.flutter.dev/testing/overview)
