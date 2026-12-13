"""Create only the resources needed for an unsigned Xcode iOS simulator UI test."""
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as E

source, root = map(Path, sys.argv[1:])
samples = re.findall(r"^```swift\n(.*?)^```$", source.read_text(encoding="utf-8"), re.M | re.S)
if len(samples) != 2:
    sys.exit(f"{source}: expected exact Counter.swift and ContentView.swift fences")
counter, view = samples
root.mkdir(parents=True, exist_ok=True)
(root / "Counter.swift").write_text(counter, encoding="utf-8")
(root / "ContentView.swift").write_text(view, encoding="utf-8")
(root / "AuditApp.swift").write_text("""import SwiftUI

@main
struct AuditApp: App {
    var body: some Scene {
        WindowGroup { ContentView() }
    }
}
""")
(root / "CounterUITests.swift").write_text("""import XCTest

final class CounterUITests: XCTestCase {
    @MainActor
    func testCounterStopsAtThree() {
        continueAfterFailure = false
        let app = XCUIApplication()
        app.launch()
        let button = app.buttons["Add"]
        XCTAssertTrue(button.waitForExistence(timeout: 20))
        XCTAssertTrue(button.isEnabled)
        XCTAssertTrue(app.staticTexts["Count: 0"].exists)
        for count in 1...3 {
            button.tap()
            XCTAssertTrue(app.staticTexts["Count: \\(count)"].waitForExistence(timeout: 5))
        }
        XCTAssertFalse(button.isEnabled)
    }
}
""")

objects = {}

def oid(n):
    return f"{n:024X}"

def obj(n, isa, **fields):
    key = oid(n)
    objects[key] = {"isa": isa, **fields}
    return key

def ref(n, path, t):
    return obj(n, "PBXFileReference", lastKnownFileType=t, path=path, sourceTree="<group>")

def product(n, path, t):
    return obj(n, "PBXFileReference", explicitFileType=t, path=path,
               sourceTree="BUILT_PRODUCTS_DIR", includeInIndex=0)

def phase(n, kind, files):
    return obj(n, "PBX" + kind + "BuildPhase", buildActionMask=2147483647,
               files=files, runOnlyForDeploymentPostprocessing=0)

def configuration(n, **settings):
    c = obj(n, "XCBuildConfiguration", name="Debug", buildSettings=settings)
    return obj(n + 1, "XCConfigurationList", buildConfigurations=[c],
               defaultConfigurationIsVisible=0, defaultConfigurationName="Debug")

project_id, app_id, tests_id = map(oid, [1, 2, 3])
app_files = [ref(n, name, "sourcecode.swift") for n, name in enumerate(
    ["AuditApp.swift", "Counter.swift", "ContentView.swift"], 10)]
test_file = ref(13, "CounterUITests.swift", "sourcecode.swift")
app_product = product(14, "AuditApp.app", "wrapper.application")
test_product = product(15, "CounterUITests.xctest", "wrapper.cfbundle")
products = obj(16, "PBXGroup", name="Products", children=[app_product, test_product],
               sourceTree="<group>")
group = obj(17, "PBXGroup", children=[*app_files, test_file, products],
            sourceTree="<group>")
app_source = phase(24, "Sources", [obj(n, "PBXBuildFile", fileRef=f)
                                   for n, f in enumerate(app_files, 20)])
test_source = phase(25, "Sources", [obj(23, "PBXBuildFile", fileRef=test_file)])
proxy = obj(30, "PBXContainerItemProxy", containerPortal=project_id,
            proxyType=1, remoteGlobalIDString=app_id, remoteInfo="AuditApp")
dep = obj(31, "PBXTargetDependency", target=app_id, targetProxy=proxy)
shared = dict(SDKROOT="iphoneos", IPHONEOS_DEPLOYMENT_TARGET="17.0",
              SWIFT_VERSION="5.0", TARGETED_DEVICE_FAMILY="1",
              PRODUCT_NAME="$(TARGET_NAME)", GENERATE_INFOPLIST_FILE="YES")
app_config = configuration(40, **shared, PRODUCT_BUNDLE_IDENTIFIER="local.audit.counter",
                           INFOPLIST_KEY_UILaunchScreen_Generation="YES")
test_config = configuration(42, **shared, PRODUCT_BUNDLE_IDENTIFIER="local.audit.counter.tests",
                            TEST_TARGET_NAME="AuditApp")
project_config = configuration(44, SWIFT_VERSION="5.0")
obj(2, "PBXNativeTarget", buildConfigurationList=app_config, buildPhases=[
    app_source, phase(50, "Frameworks", []), phase(51, "Resources", [])],
    buildRules=[], dependencies=[], name="AuditApp", productName="AuditApp",
    productReference=app_product, productType="com.apple.product-type.application")
obj(3, "PBXNativeTarget", buildConfigurationList=test_config, buildPhases=[
    test_source, phase(52, "Frameworks", []), phase(53, "Resources", [])],
    buildRules=[], dependencies=[dep], name="CounterUITests", productName="CounterUITests",
    productReference=test_product, productType="com.apple.product-type.bundle.ui-testing")
obj(1, "PBXProject", attributes={"TargetAttributes": {tests_id: {"TestTargetID": app_id}}},
    buildConfigurationList=project_config, compatibilityVersion="Xcode 14.0",
    developmentRegion="en", hasScannedForEncodings=0, knownRegions=["en", "Base"],
    mainGroup=group, productRefGroup=products, projectDirPath="", projectRoot="",
    targets=[app_id, tests_id])

def serialize(x):
    if isinstance(x, dict):
        return "{\n" + "".join(f"{serialize(k)} = {serialize(v)};\n" for k, v in x.items()) + "}"
    if isinstance(x, list):
        return "(\n" + "".join(f"{serialize(v)},\n" for v in x) + ")"
    return str(x) if isinstance(x, int) else json.dumps(x, ensure_ascii=True)

project = root / "Audit.xcodeproj"
scheme_dir = project / "xcshareddata/xcschemes"
scheme_dir.mkdir(parents=True)
(project / "project.pbxproj").write_text("// !$*UTF8*$!\n" + serialize({
    "archiveVersion": 1, "classes": {}, "objectVersion": 56, "objects": objects,
    "rootObject": project_id,
}) + "\n")
scheme = E.Element("Scheme", version="1.7")
build = E.SubElement(scheme, "BuildAction", parallelizeBuildables="NO", buildImplicitDependencies="YES")
entries = E.SubElement(build, "BuildActionEntries")
test_action = E.SubElement(scheme, "TestAction", buildConfiguration="Debug",
                           selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger.LLDB",
                           selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher.LLDB",
                           shouldUseLaunchSchemeArgsEnv="NO")
testables = E.SubElement(test_action, "Testables")

def reference(parent, target, product_name, target_name):
    E.SubElement(parent, "BuildableReference", BuildableIdentifier="primary",
                 BlueprintIdentifier=target, BuildableName=product_name,
                 BlueprintName=target_name, ReferencedContainer="container:Audit.xcodeproj")

for target, p, n in [(app_id, "AuditApp.app", "AuditApp"),
                     (tests_id, "CounterUITests.xctest", "CounterUITests")]:
    entry = E.SubElement(entries, "BuildActionEntry", buildForTesting="YES",
                         buildForRunning="NO", buildForProfiling="NO", buildForArchiving="NO",
                         buildForAnalyzing="NO")
    reference(entry, target, p, n)
reference(E.SubElement(testables, "TestableReference", skipped="NO"), tests_id,
          "CounterUITests.xctest", "CounterUITests")
E.ElementTree(scheme).write(scheme_dir / "Audit.xcscheme", encoding="UTF-8", xml_declaration=True)
