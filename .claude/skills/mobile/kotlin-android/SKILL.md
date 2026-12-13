---
name: kotlin-android
description: "Build a bounded counter in Jetpack Compose; separate JVM checks, APK builds, and Android device validation."
category: mobile
tags: [kotlin, android, jetpack-compose, coroutines, gradle, mvvm]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---

# Kotlin Android with Compose

> Keep the transition pure and let Compose own ephemeral UI state.

## Quick Start
In Android Studio use Empty Activity (Compose) with package `example.counter`. Replace the generated MainActivity under the app's Kotlin source directory.

## When to Use
- Native Android UI with a single-screen interaction.
- To distinguish state across recomposition from durable app data.

## Best Practices
- `rememberSaveable` stores eligible small UI state via saved instance state. It is not durable storage.
- Keep standard Android lifecycle/insets behavior and derive whether Add is enabled from the current count.

## Dependencies
Use Android Studio, the template's generated Gradle wrapper and Compose dependencies, plus a configured SDK. The pure Kotlin check needs only a compatible JVM and Kotlin compiler.

## Examples
Put both files in the generated Kotlin source directory. On-device UI uses the same transition as the pure file.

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

## Step-by-Step
1. Build the APK through the template wrapper.
2. Use Run in Android Studio for a configured emulator/device.
3. Tap Add three times and rotate; check saved-state behavior.

```bash
./gradlew assembleDebug
```

## Validation
Expect Count: 3 with the button disabled after the third tap. If the activity is recreated with saved state, the count should stay 3. JVM logic does not verify Compose, saved state, API compatibility, or APK signing.

## Troubleshooting
If the import for Material 3 is missing, verify the project was created with a current Compose template; don't splice generic plugin/version blocks from a different AGP setup.

[Compose state](https://developer.android.com/develop/ui/compose/state) · [State saving](https://developer.android.com/develop/ui/compose/state-saving)
