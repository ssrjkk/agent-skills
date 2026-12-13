---
name: kotlin-android
description: "Соберите счётчик Jetpack Compose и отделите проверку JVM, сборку APK и проверку на Android."
category: mobile
tags: [kotlin-android, mobile, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: kotlin-android
author: ssrjkk
---

# Kotlin Android with Compose

> Оставьте переход чистым, а временное состояние экрана — в Compose.

## Быстрый старт
В Android Studio выберите Empty Activity (Compose), пакет `example.counter`. Замените сгенерированный MainActivity в каталоге исходников Kotlin приложения.

## Когда использовать
- Для нативного Android-интерфейса с одним действием.
- Чтобы различать состояние при рекомпозиции и долговременные данные.

## Лучшие практики
- `rememberSaveable` хранит подходящее небольшое состояние через saved instance state. Это не постоянное хранилище.
- Учитывайте жизненный цикл и системные отступы; доступность кнопки выводите из текущего значения.

## Зависимости
Нужны Android Studio, сгенерированный Gradle wrapper с зависимостями Compose и настроенный SDK. Чистой проверке Kotlin достаточно совместимых JVM и компилятора.

## Примеры
Добавьте оба файла в исходники Kotlin. Экран вызывает тот же переход, который независимо проверяется на JVM.

`Counter.kt`

```kotlin
package example.counter

fun increment(count: Int): Int = if (count < 3) count + 1 else 3
```

`MainActivity.kt`

```kotlin
package example.counter

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                var count by rememberSaveable { mutableIntStateOf(0) }
                Column(Modifier.windowInsetsPadding(WindowInsets.safeDrawing)) {
                    Text("Count: $count")
                    Button(enabled = count < 3, onClick = { count = increment(count) }) {
                        Text("Add")
                    }
                }
            }
        }
    }
}
```

## По шагам
1. Соберите APK через wrapper.
2. Запустите из Android Studio на эмуляторе или устройстве.
3. Нажмите Add три раза и поверните экран; проверьте восстановление состояния.

```bash
./gradlew assembleDebug
```

## Проверка
Ожидайте Count: 3 и отключённую кнопку. При пересоздании activity с сохранённым состоянием счётчик остаётся 3. JVM-проверка не подтверждает Compose, сохранение состояния, совместимость API или подпись APK.

## Решение проблем
Если нет Material 3, сверьте шаблон Compose. Не копируйте настройки плагинов и версий из проекта с другим AGP.

[Compose state](https://developer.android.com/develop/ui/compose/state) · [State saving](https://developer.android.com/develop/ui/compose/state-saving)
