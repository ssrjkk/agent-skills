---
name: swift-ios
description: "Build a small stateful SwiftUI screen and separate pure Swift tests from iOS simulator checks."
category: mobile
tags: [swift, ios, swiftui, combine, concurrency, xcode, mobile]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---

# SwiftUI for iOS

> Use the iOS App template for a UI target, not Swift Package Manager alone.

## Quick Start
On macOS create an iOS App in Xcode, interface SwiftUI, language Swift. Keep the generated App entry point.

```bash
xcodebuild -version
xcrun simctl list devices available
```

## When to Use
- For a screen with a simple interaction and view-owned state.
- To separate UI state from persistent model or app services.

## Best Practices
- Use private `@State` for view-owned data and derive button state; state does not persist across app relaunches.
- Don't mix a local state check, simulator build, and signed device deployment.

## Dependencies
A supported macOS/Xcode combination with an installed iOS Simulator runtime; the pure function requires only the Swift compiler.

## Examples
Replace ContentView.swift and add Counter.swift to the same app target. The fixture does not use device services or signing.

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

## Step-by-Step
1. Select an installed iOS simulator.
2. Activate Add three times; the count must reach 3 and Add must become disabled.
3. Validate VoiceOver and Dynamic Type in a separate simulator/device pass.

## Validation
[Hosted XCUITest](https://github.com/ssrjkk/agent-skills/actions/runs/49068546194/job/150936499261) launched both exact language examples in a disposable iOS simulator. It checked Count: 0 before tapping Add three times, then Count: 1, 2, 3 and that Add was disabled. VoiceOver, Dynamic Type, physical devices, signing and release were not tested.

## Troubleshooting
If the counter is unresolved, check target membership for Counter.swift. If there are two entry points, keep only the generated App's @main.

[Create an app project](https://developer.apple.com/documentation/xcode/creating-an-xcode-project-for-an-app) · [State](https://developer.apple.com/documentation/swiftui/state)
