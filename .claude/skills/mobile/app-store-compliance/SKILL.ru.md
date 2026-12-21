---
name: app-store-compliance
description: "Проверяйте настройки релиза iOS и Android до отправки в магазин: флаги манифеста, экспортируемые компоненты, cleartext-трафик, правила резервного копирования, App Transport Security и описания разрешений."
category: mobile
tags: [mobile, android, ios, release, app-store, play-store, manifest, plist, privacy, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: app-store-compliance
author: ssrjkk
---

# Соответствие требованиям магазинов приложений

> Ревьюер отклоняет за минуты то, что debug-флаг отгружает годами. Проверьте манифест и property list до того, как сборка дойдёт до магазина.

## Быстрый старт
1. Экспортируйте релизные `AndroidManifest.xml` и `Info.plist` из сборки, которую собираетесь загружать, а не из исходников.
2. Запустите `python release_lint.py AndroidManifest.xml Info.plist`; почините debug-флаги, cleartext-трафик, настройки резервного копирования, незащищённые экспортируемые компоненты, исключения ATS, пустые описания разрешений и отсутствие ответа об экспортном контроле.
3. Переэкспортируйте объединённый манифест и plist из релизной сборки, повторите проверку и завершите ручной обзор приватности и карточки магазина.

## Когда использовать
- Перед первой отправкой и перед каждым релизом, который добавляет разрешение, deep link, share target или SDK.
- Когда Android lint падает на `android:exported`, а форма Data safety в Play Console задаёт вопросы, на которые никто не знает ответа.
- Когда App Review отклоняет сборку из-за пустого или размытого описания разрешения, исключения ATS или отсутствия ответа об экспортном контроле.
- Для платформенного кода iOS и Android смотрите `mobile/swift-ios` и `mobile/kotlin-android`; для кроссплатформенных сборок — `mobile/expo-rn` и `mobile/flutter`; для веб-заголовков — `security/security-headers`.

## Лучшие практики
- **Минимальные привилегии, запрос во время работы.** Объявляйте только разрешения, которые использует отгруженная функция, спрашивайте, когда пользователь дошёл до неё, и объясняйте пользу одним предложением. Каждое лишнее разрешение — вопрос магазина, пункт в этикетке приватности и повод для пользователя отказать.
- **Никаких debug- и cleartext-настроек в релизе.** `android:debuggable="true"` живёт только в debug-типах сборки; `android:usesCleartextTraffic="true"` открывает приложение для перехвата — держите HTTPS везде и используйте network security config с исключениями по домену, если устаревший хост действительно требует этого.
- **Контролируйте, что уходит с устройства.** `android:allowBackup="false"` (или явные правила извлечения данных) не пускает данные приложения в adb- и облачные резервные копии; секреты держите в keystore, а не в preferences.
- **Экспортируйте только необходимое.** С Android 12 каждый компонент с intent filter объявляет `android:exported`; launcher-activity может быть экспортирована, остальным нужно `exported="false"` или `android:permission`. Проверяйте и авторизуйте каждый deep link, share intent и вызов привязанного сервиса как недоверенный ввод.
- **Никаких сплошных исключений ATS.** `NSAllowsArbitraryLoads` отключает App Transport Security для всего приложения и требует обоснования; лучше почините сервер до HTTPS или ограничьте исключение конкретными доменами через `NSExceptionDomains` и задокументируйте причину.
- **Описания разрешений — пользовательский текст.** Каждый `NS*UsageDescription` (камера, фото, геолокация, микрофон, контакты, трекинг) — конкретное честное предложение: «Used to attach a photo to your note.» Пустое или шаблонное описание не проходит ревью и может уронить приложение при первом запросе.
- **Ответьте об экспортном контроле один раз.** Корректно ставьте `ITSAppUsesNonExemptEncryption` в Info.plist — `false`, если приложение использует только стандартный HTTPS и шифрование ОС, — чтобы не отвечать вручную на каждую загрузку; объявляйте собственную криптографию, если она есть.
- **Этикетки приватности должны совпадать с реальностью, включая SDK.** Заполняйте privacy manifest Apple (`PrivacyInfo.xcprivacy`, включая required-reason API) и форму Data safety Google Play по тому, что реально собирает приложение и его сторонние SDK; поддерживайте удаление аккаунта, если аккаунты есть.
- **Номера версии и сборки идут только вперёд.** Маркетинговая версия следует правилам в духе SemVer, номер сборки строго растёт с каждой загрузкой; тегируйте отгружаемый коммит и держите соответствие сборки и коммита.
- **Поэтапный rollout и pre-launch отчёты.** TestFlight или внутренний трек, затем поэтапный выпуск; следите за падениями, ANR и vitals до 100 % и останавливайте rollout при регрессиях. Автоматический линтер покрывает только статические настройки — обоснование разрешений, формы приватности и гайдлайны ревью остаются ручными.

## Зависимости
Python 3.10+ и стандартная библиотека (`xml.etree.ElementTree`, `plistlib`) для линтера. Релизная сборка приложения для экспорта объединённого манифеста и `Info.plist`.

## Примеры

Релизный манифест с debug-флагами, cleartext-трафиком, включёнными резервными копиями и двумя незащищёнными экспортируемыми компонентами (`AndroidManifest.xml`):

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET"/>
    <application android:label="Fieldnotes" android:debuggable="true" android:usesCleartextTraffic="true" android:allowBackup="true">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
        <activity android:name=".ShareActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.SEND"/>
                <category android:name="android.intent.category.DEFAULT"/>
                <data android:mimeType="text/plain"/>
            </intent-filter>
        </activity>
        <service android:name=".SyncService" android:exported="true"/>
        <receiver android:name=".BootReceiver" android:exported="false"/>
    </application>
</manifest>
```

`Info.plist` со сплошным исключением ATS, пустым описанием камеры и без ответа об экспортном контроле:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleIdentifier</key>
    <string>org.example.fieldnotes</string>
    <key>NSAppTransportSecurity</key>
    <dict>
        <key>NSAllowsArbitraryLoads</key>
        <true/>
    </dict>
    <key>NSCameraUsageDescription</key>
    <string></string>
    <key>NSLocationWhenInUseUsageDescription</key>
    <string>Used to tag notes with your location.</string>
</dict>
</plist>
```

Линтер `release_lint.py`: код выхода 1 перечисляет каждую находку с именем файла; чистая сборка печатает `Release settings OK`.

```python
import plistlib
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID = "{http://schemas.android.com/apk/res/android}"
COMPONENTS = ("activity", "activity-alias", "service", "receiver", "provider")


def lint_manifest(path: Path) -> list[str]:
    problems: list[str] = []
    root = ET.parse(path).getroot()
    app = root.find("application")
    if app is None:
        return ["AndroidManifest.xml: missing <application> element"]
    if app.get(ANDROID + "debuggable", "false").lower() == "true":
        problems.append('AndroidManifest.xml: debuggable: remove android:debuggable="true" from release builds')
    if app.get(ANDROID + "usesCleartextTraffic", "false").lower() == "true":
        problems.append("AndroidManifest.xml: cleartext-traffic: disable android:usesCleartextTraffic or use a network security config")
    if app.get(ANDROID + "allowBackup", "").lower() != "false":
        problems.append('AndroidManifest.xml: allow-backup: set android:allowBackup="false" or define data extraction rules')
    for component in app:
        if component.tag not in COMPONENTS or component.get(ANDROID + "exported", "false").lower() != "true":
            continue
        if component.get(ANDROID + "permission"):
            continue
        actions = {item.get(ANDROID + "name") for item in component.iter("action")}
        if component.tag == "activity" and "android.intent.action.MAIN" in actions:
            continue
        name = (component.get(ANDROID + "name") or "?").rsplit(".", 1)[-1]
        problems.append(f"AndroidManifest.xml: exported-component: {name} is exported without android:permission")
    return problems


def lint_plist(path: Path) -> list[str]:
    problems: list[str] = []
    with path.open("rb") as handle:
        data = plistlib.load(handle)
    ats = data.get("NSAppTransportSecurity") or {}
    if ats.get("NSAllowsArbitraryLoads"):
        problems.append("Info.plist: ats-arbitrary-loads: remove NSAllowsArbitraryLoads; scope exceptions per domain")
    for key, value in sorted(data.items()):
        if key.startswith("NS") and key.endswith("UsageDescription") and len(str(value).strip()) < 10:
            problems.append(f"Info.plist: empty-usage-description: {key} is empty or too short")
    if not isinstance(data.get("ITSAppUsesNonExemptEncryption"), bool):
        problems.append("Info.plist: export-compliance: add ITSAppUsesNonExemptEncryption (false for standard HTTPS only)")
    return problems


if __name__ == "__main__":
    findings = lint_manifest(Path(sys.argv[1])) + lint_plist(Path(sys.argv[2]))
    print("\n".join(findings) if findings else "Release settings OK")
    raise SystemExit(1 if findings else 0)
```

Что линтер печатает для двух файлов выше и какие исправления делают сборку проходящей:

```text
AndroidManifest.xml: debuggable: remove android:debuggable="true" from release builds
AndroidManifest.xml: cleartext-traffic: disable android:usesCleartextTraffic or use a network security config
AndroidManifest.xml: allow-backup: set android:allowBackup="false" or define data extraction rules
AndroidManifest.xml: exported-component: ShareActivity is exported without android:permission
AndroidManifest.xml: exported-component: SyncService is exported without android:permission
Info.plist: ats-arbitrary-loads: remove NSAllowsArbitraryLoads; scope exceptions per domain
Info.plist: empty-usage-description: NSCameraUsageDescription is empty or too short
Info.plist: export-compliance: add ITSAppUsesNonExemptEncryption (false for standard HTTPS only)

Fix: remove android:debuggable; set usesCleartextTraffic="false" and allowBackup="false"; give ShareActivity
android:permission or exported="false"; set SyncService exported="false" or guard it with a permission;
remove NSAllowsArbitraryLoads; describe the camera use; add ITSAppUsesNonExemptEncryption=false.
Second run: Release settings OK
```

## По шагам
1. Соберите релизный вариант и экспортируйте объединённые `AndroidManifest.xml` и итоговый `Info.plist` из артефакта.
2. Запустите `python release_lint.py AndroidManifest.xml Info.plist` и исправьте каждую находку в исходниках или конфигурации сборки (build types, manifest placeholders), затем переэкспортируйте и повторите.
3. Сверьте объявленные разрешения и описания с реально отгруженными функциями; уберите неиспользуемое и сделайте каждое описание конкретным.
4. Проверьте каждый экспортируемый компонент и deep link: кто его может вызвать, что он валидирует и нужно ли ему разрешение.
5. Заполните раскрытия приватности по реальной карте данных: privacy manifest Apple и required-reason API, Data safety Google Play, удаление аккаунта, сбор данных сторонними SDK.
6. Подтвердите экспортный контроль, версию и номер сборки, затем отправьте в TestFlight или внутренний трек и запустите pre-launch отчёт.
7. Раскатывайте поэтапно и следите за падениями, ANR и vitals; останавливайте rollout при регрессиях до достижения 100 %.

## Валидация
- `python release_lint.py AndroidManifest.xml Info.plist` завершается с кодом 1 на черновике и восемью находками: debuggable, cleartext-трафик, allow-backup, два экспортируемых компонента без разрешения, `NSAllowsArbitraryLoads`, пустое описание камеры и отсутствующий ключ экспортного контроля.
- После перечисленных исправлений та же команда завершается с кодом 0 и печатает `Release settings OK`; launcher-activity остаётся экспортируемой, компонент с `android:permission` или `exported="false"` проходит, а настоящий булев `ITSAppUsesNonExemptEncryption` принимается.
- Манифест без `<application>` помечается; короткое, но осмысленное описание разрешения от десяти символов проходит.
- Линтер читает только статические настройки: обоснование разрешений, privacy manifest, ответы Data safety и гайдлайны App Review требуют ручного обзора и этим скриптом не доказываются.

## Решение проблем
- Исходный манифест выглядит чистым, а релизная сборка не проходит проверку: манифест библиотеки подмешал debug-флаги; чините объединённый манифест через build types или `tools:node="remove"` и проверяйте экспортированный артефакт.
- Ошибка сборки Android 12 про `android:exported`: каждый компонент с intent filter обязан объявить его явно; ставьте `true` только лаунчеру и намеренно публичным точкам входа.
- App Review отклоняет описание разрешения: строка пустая, шаблонная или не соответствует реальному использованию; напишите, что пользователь получает от разрешения.
- Ревью спрашивает про исключение ATS: уберите `NSAllowsArbitraryLoads`, переведите сервер на HTTPS или используйте `NSExceptionDomains` для конкретного хоста с задокументированной причиной.
- Форма Data safety не совпадает с реальностью: SDK собирает идентификаторы или геолокацию, которых нет в форме; проверьте сбор данных SDK и обновите и privacy manifest, и формы магазина.
- Номер сборки отклонён как уже использованный: повышайте номер сборки для каждой загрузки; никогда не переиспользуйте номер даже для идентичного бинарника.
- Play Console спрашивает про шифрование или экспортный контроль на каждом релизе: корректно ставьте `ITSAppUsesNonExemptEncryption` и держите ответ об экспорте в релизном чек-листе.

## Первоисточники
- [Android: `<application>` manifest element](https://developer.android.com/guide/topics/manifest/application-element) · [Android: `<activity>` and android:exported](https://developer.android.com/guide/topics/manifest/activity-element) · [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices)
- [Apple: NSAppTransportSecurity](https://developer.apple.com/documentation/bundleresources/information-property-list/nsapptransportsecurity) · [Apple: NSCameraUsageDescription](https://developer.apple.com/documentation/bundleresources/information-property-list/nscamerausagedescription)
- [Apple: privacy manifest files](https://developer.apple.com/documentation/bundleresources/privacy-manifest-files) · [Apple: ITSAppUsesNonExemptEncryption](https://developer.apple.com/documentation/bundleresources/information-property-list/itsappusesnonexemptencryption)
- [Google Play: Data safety section](https://support.google.com/googleplay/android-developer/answer/10787469)
