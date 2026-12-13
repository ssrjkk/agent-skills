#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "${1:-.}" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
for name in SKILL.md SKILL.ru.md; do
  cd "$scratch"
  python3 - "$repo/.claude/skills/mobile/swift-ios/$name" <<'PY'
from pathlib import Path
import re
import sys
f = Path(sys.argv[1])
counter, view = re.findall(r"^\x60\x60\x60swift\n(.*?)^\x60\x60\x60$", f.read_text(), re.M | re.S)
Path("Counter.swift").write_text(counter)
Path("ContentView.swift").write_text(view)
PY
  cat > main.swift <<'SWIFT'
assert(increment(0) == 1)
assert(increment(1) == 2)
assert(increment(2) == 3)
assert(increment(3) == 3)
SWIFT
  xcrun swiftc Counter.swift main.swift -o check
  ./check
  cat > AuditApp.swift <<'SWIFT'
import SwiftUI

@main
struct AuditApp: App {
    var body: some Scene {
        WindowGroup { ContentView() }
    }
}
SWIFT
  sdk=$(xcrun --sdk iphonesimulator --show-sdk-path)
  arch=$(uname -m)
  xcrun --sdk iphonesimulator swiftc -sdk "$sdk" \
    -target "$arch-apple-ios17.0-simulator" \
    Counter.swift ContentView.swift AuditApp.swift -o audit-app
  file audit-app
  xcrun vtool -show-build audit-app | grep -Fi IOSSIMULATOR
  echo "$name: pure host assertions and iOS simulator SDK compile/link pass; no simulator booted"
done
