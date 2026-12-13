---
name: swift-ios
description: "Соберите небольшой экран SwiftUI и отделите тесты чистого Swift от проверок симулятора iOS."
category: mobile
tags: [swift-ios, mobile, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: swift-ios
author: ssrjkk
---

# SwiftUI for iOS

> Для UI-таргета нужен шаблон iOS App, а не один Swift Package Manager.

## Быстрый старт
На macOS создайте iOS App в Xcode: интерфейс SwiftUI, язык Swift. Сохраните сгенерированную точку входа App.

```bash
xcodebuild -version
xcrun simctl list devices available
```

## Когда использовать
- Для экрана с простым взаимодействием и собственным состоянием.
- Чтобы различить данные интерфейса, постоянную модель и сервисы.

## Лучшие практики
- Используйте private `@State` для локальных данных и вычисляйте доступность кнопки; состояние не живёт между запусками приложения.
- Не смешивайте проверку логики, сборку для симулятора и подписанный запуск на устройстве.

## Зависимости
Поддерживаемые macOS и Xcode с установленным iOS Simulator runtime. Для чистой функции нужен только компилятор Swift.

## Примеры
Замените ContentView.swift и добавьте Counter.swift в тот же app target. Упражнение не использует сервисы устройства и подпись.

`Counter.swift`

```swift
func increment(_ count: Int) -> Int {
    count < 3 ? count + 1 : 3
}
```

`ContentView.swift`

```swift
import SwiftUI

struct ContentView: View {
    @State private var count = 0

    var body: some View {
        VStack(spacing: 16) {
            Text("Count: \(count)")
            Button("Add") { count = increment(count) }
                .disabled(count >= 3)
        }
        .padding()
    }
}
```

## По шагам
1. Выберите установленный симулятор iOS.
2. Запустите приложение и нажмите Add четыре раза.
3. Проверьте VoiceOver и Dynamic Type отдельным прогоном.

## Проверка
[Прогон macOS CI](https://github.com/ssrjkk/agent-skills/actions/runs/49067367361/job/150932729638) проверил чистую логику на хосте и скомпилировал обе версии с SDK iOS Simulator. Интерфейс, VoiceOver и Dynamic Type ещё требуют запуска симулятора. Ожидайте Count: 3 и отключённую кнопку. Проверка чистого Swift не подтверждает SwiftUI, поведение симулятора, подпись или выпуск.

## Решение проблем
Если функция не найдена, проверьте принадлежность Counter.swift нужному target. Если точек входа две, оставьте один @main сгенерированного App.

[Create an app project](https://developer.apple.com/documentation/xcode/creating-an-xcode-project-for-an-app) · [State](https://developer.apple.com/documentation/swiftui/state)
