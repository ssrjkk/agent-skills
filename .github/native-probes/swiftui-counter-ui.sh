#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "${1:-.}" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
scratch=$(mktemp -d)
device=
cleanup() {
  if [[ -n "$device" ]]; then
    xcrun simctl shutdown "$device" || true
    xcrun simctl delete "$device" || true
  fi
  rm -rf "$scratch"
}
trap cleanup EXIT
# Keep the Xcode preselected by the runner or the caller. Do not install runtimes.
xcodebuild -version
sdk=$(xcrun --sdk iphonesimulator --show-sdk-version)
xcrun simctl list runtimes --json > "$scratch/runtimes.json"
runtime=$(python3 - "$scratch/runtimes.json" "$sdk" <<'PY'
import json, sys
def version(value):
    return tuple(map(int, value.split(".")))
sdk = version(sys.argv[2])
with open(sys.argv[1], encoding="utf-8") as f:
    present = [r for r in json.load(f)["runtimes"]
               if r["isAvailable"] and r["identifier"].startswith("com.apple.CoreSimulator.SimRuntime.iOS-")
               and (17, 0) <= version(r["version"])[:2] <= sdk[:2]]
if not present:
    sys.exit("No installed iOS Simulator runtime from iOS 17 through the selected Xcode SDK")
print(max(present, key=lambda r: version(r["version"]))["identifier"])
PY
)
devtype=com.apple.CoreSimulator.SimDeviceType.iPhone-16
device=$(xcrun simctl create "Counter audit $$" "$devtype" "$runtime")
xcrun simctl boot "$device"
xcrun simctl bootstatus "$device" -b
for variant in en ru; do
  file=SKILL.md
  [[ "$variant" != ru ]] || file=SKILL.ru.md
  variant_dir="$scratch/$variant"
  python3 "$here/make-swiftui-test-project.py" "$repo/.claude/skills/mobile/swift-ios/$file" "$variant_dir"
  plutil -lint "$variant_dir/Audit.xcodeproj/project.pbxproj"
  xcodebuild test -project "$variant_dir/Audit.xcodeproj" -scheme Audit \
    -destination "platform=iOS Simulator,id=$device" -destination-timeout 60 \
    -parallel-testing-enabled NO -derivedDataPath "$variant_dir/build" \
    -resultBundlePath "$variant_dir/result.xcresult" \
    -only-testing:CounterUITests/CounterUITests/testCounterStopsAtThree \
    CODE_SIGNING_ALLOWED=NO
  # Fail separately if a suite was discovered but the interaction test did not run and pass.
  xcrun xcresulttool get test-results summary --path "$variant_dir/result.xcresult" \
    > "$variant_dir/summary.json"
  python3 - "$variant_dir/summary.json" <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    result = json.load(f)
if not (result.get("passedTests") == 1 and result.get("totalTestCount") == 1):
    sys.exit("exactly one passing native UI test required: " + repr(result))
PY
  printf '%s\n' "$variant: interaction verified and exactly one XCUITest passed"
done
