"""Run the mobile release linter on the draft manifest and plist and after the documented fixes."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/mobile/app-store-compliance"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")

FIXED_PLIST = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleIdentifier</key>
    <string>org.example.fieldnotes</string>
    <key>NSCameraUsageDescription</key>
    <string>Used to attach photos to your notes.</string>
    <key>NSLocationWhenInUseUsageDescription</key>
    <string>Used to tag notes with your location.</string>
    <key>ITSAppUsesNonExemptEncryption</key>
    <false/>
</dict>
</plist>
"""


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    xmls = [source for language, source in english if language == "xml"]
    return {
        "manifest": xmls[0],
        "plist": xmls[1],
        "linter": next(source for language, source in english if language == "python"),
        "output": next(source for language, source in english if language == "text"),
    }


def _fixed_manifest(manifest: str) -> str:
    fixed = manifest.replace(' android:debuggable="true"', "")
    fixed = fixed.replace('android:usesCleartextTraffic="true"', 'android:usesCleartextTraffic="false"')
    fixed = fixed.replace('android:allowBackup="true"', 'android:allowBackup="false"')
    fixed = fixed.replace(
        '<activity android:name=".ShareActivity" android:exported="true">',
        '<activity android:name=".ShareActivity" android:exported="true" android:permission="org.example.fieldnotes.permission.SHARE">',
    )
    fixed = fixed.replace('<service android:name=".SyncService" android:exported="true"/>', '<service android:name=".SyncService" android:exported="false"/>')
    return fixed


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["xml", "xml", "python", "text"]


def test_linter_reports_eight_findings_and_passes_the_fixed_build(tmp_path: Path) -> None:
    blocks = _blocks()
    (tmp_path / "AndroidManifest.xml").write_text(blocks["manifest"], encoding="utf-8")
    (tmp_path / "Info.plist").write_text(blocks["plist"], encoding="utf-8")
    (tmp_path / "release_lint.py").write_text(blocks["linter"], encoding="utf-8")

    def run() -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, "release_lint.py", "AndroidManifest.xml", "Info.plist"], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)

    weak = run()
    assert weak.returncode == 1 and weak.stderr == ""
    assert weak.stdout.strip().splitlines() == [
        'AndroidManifest.xml: debuggable: remove android:debuggable="true" from release builds',
        "AndroidManifest.xml: cleartext-traffic: disable android:usesCleartextTraffic or use a network security config",
        'AndroidManifest.xml: allow-backup: set android:allowBackup="false" or define data extraction rules',
        "AndroidManifest.xml: exported-component: ShareActivity is exported without android:permission",
        "AndroidManifest.xml: exported-component: SyncService is exported without android:permission",
        "Info.plist: ats-arbitrary-loads: remove NSAllowsArbitraryLoads; scope exceptions per domain",
        "Info.plist: empty-usage-description: NSCameraUsageDescription is empty or too short",
        "Info.plist: export-compliance: add ITSAppUsesNonExemptEncryption (false for standard HTTPS only)",
    ]
    (tmp_path / "AndroidManifest.xml").write_text(_fixed_manifest(blocks["manifest"]), encoding="utf-8")
    (tmp_path / "Info.plist").write_text(FIXED_PLIST, encoding="utf-8")
    fixed = run()
    assert fixed.returncode == 0 and fixed.stdout.strip() == "Release settings OK"


def test_linter_edge_cases(tmp_path: Path) -> None:
    script = tmp_path / "release_lint.py"
    script.write_text(_blocks()["linter"], encoding="utf-8")
    module = runpy.run_path(str(script))
    lint_manifest, lint_plist = module["lint_manifest"], module["lint_plist"]

    base_plist = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0"><dict>'
        "<key>NSCameraUsageDescription</key><string>{description}</string>"
        "<key>ITSAppUsesNonExemptEncryption</key>{flag}</dict></plist>\n"
    )
    short = tmp_path / "short.plist"
    short.write_text(base_plist.format(description="Too short", flag="<false/>"), encoding="utf-8")
    assert lint_plist(short) == ["Info.plist: empty-usage-description: NSCameraUsageDescription is empty or too short"]
    good = tmp_path / "good.plist"
    good.write_text(base_plist.format(description="Used to attach photos to notes.", flag="<false/>"), encoding="utf-8")
    assert lint_plist(good) == []
    string_flag = tmp_path / "flag.plist"
    string_flag.write_text(base_plist.format(description="Used to attach photos to notes.", flag="<string>false</string>"), encoding="utf-8")
    assert lint_plist(string_flag) == ["Info.plist: export-compliance: add ITSAppUsesNonExemptEncryption (false for standard HTTPS only)"]

    empty = tmp_path / "empty.xml"
    empty.write_text("<manifest/>", encoding="utf-8")
    assert lint_manifest(empty) == ["AndroidManifest.xml: missing <application> element"]
    provider = tmp_path / "provider.xml"
    provider.write_text(
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application android:allowBackup="false">'
        '<provider android:name=".FilesProvider" android:exported="true" android:authorities="org.example.files"/>'
        '<service android:name=".Guarded" android:exported="true" android:permission="org.example.BIND"/>'
        "</application></manifest>",
        encoding="utf-8",
    )
    assert lint_manifest(provider) == ["AndroidManifest.xml: exported-component: FilesProvider is exported without android:permission"]
    assert "Second run: Release settings OK" in _blocks()["output"]
