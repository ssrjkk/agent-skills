---
name: expo-rn
description: "Соберите небольшой экран Expo и различайте проверку логики, development build и совместимые обновления."
category: mobile
tags: [expo-rn, mobile, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: expo-rn
---

# Expo and React Native

> Начните с обычного экрана React Native без скрытой зависимости от роутера или стилей.

## Быстрый старт
Создайте пустой проект с SDK, совместимым с вашим клиентом; корневой файл blank-шаблона — App.js, не app/index.tsx.

```bash
npx create-expo-app@latest expo-counter --template blank
cd expo-counter
```

## Когда использовать
- Для быстрых итераций над общим интерфейсом iOS/Android.
- Для нативных библиотек, отсутствующих в Expo Go, используйте development build.

## Лучшие практики
- Явно описывайте разрешения и поведение платформ. Используйте StyleSheet, если проект не настраивал утилитарную библиотеку.
- Устанавливайте SDK-пакеты через `npx expo install`. Не выпускайте JS-бандл против другой версии нативной среды.

## Зависимости
Нужен Node.js LTS, совместимый с выбранным Expo SDK. В реальном приложении сохраните lockfile; `@latest` выбирает генератор, но не описывает версии в вашем проекте.

## Примеры
Поместите оба файла в корень blank-проекта. Один переход состояния используется экраном и переносимым тестом.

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

## По шагам
1. Проверьте состояние через Node.
2. Запустите Metro, откройте совместимый клиент, нажмите Add четыре раза.
3. Отдельно проверьте доступность и раскладку на платформе.

```bash
node -e 'const assert = require("node:assert/strict"); const { increment } = require("./counter.js"); assert.equal(increment(0), 1); assert.equal(increment(3), 3);'
npx expo start
```

## Проверка
Значение ограничено 3, Add отключается. Node проверяет только переход, не Metro, устройство, подпись или выпуск EAS.

## Решение проблем
Нативная несовместимость: подберите Expo Go под SDK или пересоберите development client. Новый нативный модуль требует совместимой сборки, а не только OTA.

[create-expo-app](https://docs.expo.dev/more/create-expo/) · [SDK reference](https://docs.expo.dev/versions/latest/) · [Runtime versions](https://docs.expo.dev/eas-update/runtime-versions/)
