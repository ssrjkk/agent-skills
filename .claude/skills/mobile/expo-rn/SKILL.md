---
name: expo-rn
description: "Build a small Expo screen and distinguish pure logic checks, development builds, and compatible over-the-air updates."
category: mobile
tags: [expo, react-native, mobile, ios, android, cross-platform]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-05-14
updated: 2026-12-13
---

# Expo and React Native

> Start with a plain React Native screen, not an implied Router or styling dependency.

## Quick Start
Use a fresh blank template with the CLI choice compatible with your client; the blank root is App.js, not app/index.tsx.

```bash
npx create-expo-app@latest expo-counter --template blank
cd expo-counter
```

## When to Use
- For short iterations on a shared iOS/Android UI.
- Use a development build for native dependencies Expo Go does not bundle.

## Best Practices
- Keep device permissions and platform-specific behavior explicit. Use ordinary StyleSheet styles unless the project configures a utility library.
- Install SDK packages with `npx expo install`. Do not update JavaScript against a different native runtime version.

## Dependencies
Node.js LTS compatible with the selected Expo SDK. Commit the generated lockfile in a real app; this template's `@latest` is a scaffold selector, not an assertion about your installed versions.

## Examples
Place both files in the blank app root. The same transition supports the screen and a portable test.

`counter.js`

```javascript
function increment(count) {
  return Math.min(count + 1, 3);
}

module.exports = { increment };
```

`App.js`

```jsx
import { useState } from "react";
import { Button, StyleSheet, Text, View } from "react-native";

const { increment } = require("./counter.js");

export default function App() {
  const [count, setCount] = useState(0);
  return (
    <View style={styles.screen}>
      <Text>Count: {count}</Text>
      <Button title="Add" disabled={count >= 3} onPress={() => setCount(increment)} />
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, justifyContent: "center", alignItems: "center", gap: 12 },
});
```

## Step-by-Step
1. Test state with Node.
2. Start Metro and open a compatible client; tap Add four times.
3. Verify accessibility and platform layout separately.

```bash
node -e 'const assert = require("node:assert/strict"); const { increment } = require("./counter.js"); assert.equal(increment(0), 1); assert.equal(increment(3), 3);'
npx expo start
```

## Validation
The value caps at 3 and Add disables. Node only proves the transition, not Metro, device rendering, signing, or EAS releases.

## Troubleshooting
Native dependency mismatch: match Expo Go to the SDK or rebuild the development client. A new native module requires a compatible binary, not just an OTA update.

[create-expo-app](https://docs.expo.dev/more/create-expo/) · [SDK reference](https://docs.expo.dev/versions/latest/) · [Runtime versions](https://docs.expo.dev/eas-update/runtime-versions/)
