---
name: app-store-compliance
description: "Audit iOS and Android release settings before store submission: manifest flags, exported components, cleartext traffic, backup rules, App Transport Security and usage descriptions."
category: mobile
tags: [mobile, android, ios, release, app-store, play-store, manifest, plist, privacy, audit]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# App Store Release Compliance

> Reviewers reject in minutes what a debug flag ships for years. Check the manifest and the property list before the build reaches the store.

## Quick Start
1. Export the release `AndroidManifest.xml` and `Info.plist` from the build you are about to upload, not from the source tree.
2. Run `python release_lint.py AndroidManifest.xml Info.plist`; fix debug flags, cleartext traffic, backup settings, unprotected exported components, ATS exceptions, empty usage descriptions and missing export compliance.
3. Re-export the merged manifest and plist from the release build, rerun the check, then finish the manual privacy and store-listing review.

## When to Use
- Before the first submission and before every release that adds a permission, a deep link, a share target or an SDK.
- When Android lint fails on `android:exported` or the Play Console data safety form asks questions nobody can answer.
- When App Review rejects a build for a missing or vague usage description, an ATS exception or missing export-compliance answers.
- For the iOS and Android platform code see `mobile/swift-ios` and `mobile/kotlin-android`; for cross-platform builds see `mobile/expo-rn` and `mobile/flutter`; for web headers see `security/security-headers`.

## Best Practices
- **Least privilege, requested at runtime.** Declare only permissions a shipped feature uses, ask when the user reaches that feature and explain the benefit in one sentence. Every extra permission is a store question, a privacy label entry and a reason for users to decline.
- **No debug or cleartext settings in release.** `android:debuggable="true"` belongs only to debug build types; `android:usesCleartextTraffic="true"` opens the app to interception — keep HTTPS everywhere and use a network security config with per-domain exceptions if a legacy host truly needs it.
- **Control what leaves the device.** `android:allowBackup="false"` (or explicit data extraction rules) keeps app data out of adb and cloud backups; keep secrets in the keystore, not in preferences.
- **Export only what must be reachable.** Since Android 12 every component with an intent filter declares `android:exported`; launcher activities may be exported, everything else needs `exported="false"` or a `android:permission`. Validate and authorize every deep link, share intent and bound service call as untrusted input.
- **No blanket ATS exceptions.** `NSAllowsArbitraryLoads` disables App Transport Security for the whole app and needs justification; prefer fixing the server to HTTPS, or scope exceptions to specific domains with `NSExceptionDomains` and document why.
- **Usage descriptions are user-facing copy.** Every `NS*UsageDescription` (camera, photos, location, microphone, contacts, tracking) is a specific, honest sentence: "Used to attach a photo to your note." An empty or generic description fails review and can crash the app on first request.
- **Answer export compliance once.** Set `ITSAppUsesNonExemptEncryption` accurately in Info.plist — `false` when the app only uses standard HTTPS and OS encryption — to avoid a manual question on every upload; declare custom cryptography when you use it.
- **Privacy labels must match reality, including SDKs.** Fill Apple's privacy manifest (`PrivacyInfo.xcprivacy`, including required-reason APIs) and Google Play's Data safety form from what the app and its third-party SDKs actually collect; support account deletion if accounts exist.
- **Version and build numbers move forward.** Marketing version follows SemVer-like rules, build number strictly increases per upload; tag the shipped commit and keep the mapping build-to-commit.
- **Use staged rollout and pre-launch reports.** TestFlight or an internal track, then a staged rollout; watch crashes, ANRs and vitals before 100 %, and halt the rollout on regressions. Automated lint covers static settings only — permission justification, privacy forms and review guidelines stay manual.

## Dependencies
Python 3.10+ and the standard library (`xml.etree.ElementTree`, `plistlib`) for the linter. A release build of the app to export the merged manifest and `Info.plist`.

## Examples

A release manifest with debug flags, cleartext traffic, backups enabled and two unprotected exported components (`AndroidManifest.xml`):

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

An `Info.plist` with a blanket ATS exception, an empty camera description and no export-compliance answer:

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

The linter, `release_lint.py`: exit code 1 lists every finding with its file; a clean build prints `Release settings OK`.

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

What the linter prints for the two files above, and the fixes that make the build pass:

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

## Step-by-Step
1. Build the release variant and export the merged `AndroidManifest.xml` and the final `Info.plist` from the artifact.
2. Run `python release_lint.py AndroidManifest.xml Info.plist` and fix every finding in the source or build configuration (build types, manifest placeholders), then re-export and rerun.
3. Review declared permissions and usage descriptions against the features actually shipped; remove what is unused and make each description specific.
4. Check every exported component and deep link: who can call it, what it validates and whether it needs a permission.
5. Answer privacy disclosures from the real data map: Apple privacy manifest and required-reason APIs, Google Play Data safety, account deletion, third-party SDK data collection.
6. Confirm export compliance, version and build numbers, then ship to TestFlight or an internal track and run the pre-launch report.
7. Roll out in stages and watch crashes, ANRs and vitals; halt the rollout on regressions before reaching 100 %.

## Validation
- `python release_lint.py AndroidManifest.xml Info.plist` exits 1 on the draft with eight findings: debuggable, cleartext traffic, allow-backup, two exported components without permission, `NSAllowsArbitraryLoads`, the empty camera usage description and the missing export-compliance key.
- After the listed fixes the same command exits 0 and prints `Release settings OK`; the launcher activity remains exported, a component with `android:permission` or `exported="false"` passes, and a real `ITSAppUsesNonExemptEncryption` boolean is accepted.
- A manifest without `<application>` is reported; a short but meaningful usage description of at least ten characters passes.
- The linter reads static settings only: permission justification, privacy manifests, Data safety answers and App Review guidelines require a manual review and cannot be proven by this script.

## Troubleshooting
- The source manifest looks clean but the release build fails the check: a library manifest merged debug flags; fix the merged manifest via build types or `tools:node="remove"` and lint the exported artifact.
- Android 12 build error about `android:exported`: every component with an intent filter must declare it explicitly; set `true` only for the launcher and intentionally public entry points.
- App Review rejects a usage description: the string is empty, generic or does not match the actual use; write what the user gets from the permission.
- ATS exception is questioned by review: remove `NSAllowsArbitraryLoads`, move the server to HTTPS or use `NSExceptionDomains` for the specific host with a documented reason.
- Data safety form mismatch: an SDK collects identifiers or location your form omits; audit SDK data collection and update both the privacy manifest and the store forms.
- Build number rejected as already used: bump the build number for every upload; never reuse a build number even for an identical binary.
- Play Console asks for encryption or export answers per release: set `ITSAppUsesNonExemptEncryption` correctly and keep the export answer documented in the release checklist.

## Primary Sources
- [Android: `<application>` manifest element](https://developer.android.com/guide/topics/manifest/application-element) · [Android: `<activity>` and android:exported](https://developer.android.com/guide/topics/manifest/activity-element) · [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices)
- [Apple: NSAppTransportSecurity](https://developer.apple.com/documentation/bundleresources/information-property-list/nsapptransportsecurity) · [Apple: NSCameraUsageDescription](https://developer.apple.com/documentation/bundleresources/information-property-list/nscamerausagedescription)
- [Apple: privacy manifest files](https://developer.apple.com/documentation/bundleresources/privacy-manifest-files) · [Apple: ITSAppUsesNonExemptEncryption](https://developer.apple.com/documentation/bundleresources/information-property-list/itsappusesnonexemptencryption)
- [Google Play: Data safety section](https://support.google.com/googleplay/android-developer/answer/10787469)
