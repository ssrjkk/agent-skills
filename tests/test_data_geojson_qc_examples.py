"""Run the GeoJSON linter on the documented draft and fixed files and on structural edge cases."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from pathlib import Path
from typing import Any

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/data/geojson-qc"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    jsons = [source for language, source in english if language == "json"]
    texts = [source for language, source in english if language == "text"]
    return {
        "map": jsons[0],
        "python": next(source for language, source in english if language == "python"),
        "output": texts[0],
        "fixed": jsons[1],
        "ok": texts[1],
        "table": texts[2],
    }


def _feature(geometry: Any, properties: Any = None, **extra: Any) -> dict[str, Any]:
    feature: dict[str, Any] = {"type": "Feature", "geometry": geometry, "properties": properties}
    feature.update(extra)
    return feature


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["json", "python", "text", "json", "text", "text"]


def test_cli_flags_the_draft_and_passes_the_fixed_file(tmp_path: Path) -> None:
    blocks = _blocks()
    (tmp_path / "geojson_lint.py").write_text(blocks["python"], encoding="utf-8")
    (tmp_path / "map.geojson").write_text(blocks["map"], encoding="utf-8")
    (tmp_path / "map-fixed.geojson").write_text(blocks["fixed"], encoding="utf-8")

    def run(name: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "geojson_lint.py", name], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False
        )

    draft = run("map.geojson")
    assert draft.returncode == 1 and draft.stderr == ""
    assert draft.stdout.strip() == blocks["output"].strip()
    assert draft.stdout.strip().splitlines() == [
        "$.crs: RFC 7946 uses WGS 84 only; remove the legacy crs member",
        "$.features[0].geometry.coordinates: longitude 200.5 is outside -180..180",
        "$.features[1].geometry.coordinates[0]: exterior ring is clockwise; RFC 7946 winding is counterclockwise",
        "$.features[1].geometry.coordinates[1]: hole is counterclockwise; RFC 7946 holes wind clockwise",
        "$.features[2].geometry.coordinates: expected at least 2 positions",
        "$.features[3].properties: must be an object or null",
        "$.features[4].geometry.geometries[1]: nested GeometryCollection; keep collections flat",
    ]
    fixed = run("map-fixed.geojson")
    assert fixed.returncode == 0 and fixed.stderr == ""
    assert fixed.stdout.strip() == blocks["ok"].strip() == "map-fixed.geojson: OK (5 features)"

    (tmp_path / "single.geojson").write_text(
        '{"type": "Feature", "geometry": {"type": "Point", "coordinates": [0, 0]}, "properties": null}',
        encoding="utf-8",
    )
    single = run("single.geojson")
    assert single.returncode == 0 and single.stdout.strip() == "single.geojson: OK (1 feature)"

    (tmp_path / "broken.geojson").write_text('{"type": "Point",}', encoding="utf-8")
    broken = run("broken.geojson")
    assert broken.returncode == 1
    assert broken.stdout.startswith("broken.geojson: invalid JSON: ") and "at line 1 column" in broken.stdout


def test_positions_geometries_and_features(tmp_path: Path) -> None:
    script = tmp_path / "geojson_lint.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    lint, count_features = module["lint"], module["count_features"]

    assert lint([1, 2]) == ["$: GeoJSON document must be a JSON object"]
    assert lint({"type": "Circle"}) == ["$.type: unknown GeoJSON type 'Circle'"]
    assert lint({"type": "Point", "coordinates": [13.4, 52.5]}) == []
    assert lint({"type": "Point", "coordinates": [13.4, 52.5, 100.0]}) == []
    assert lint({"type": "Point", "coordinates": [200, 0]}) == ["$.coordinates: longitude 200 is outside -180..180"]
    assert lint({"type": "Point", "coordinates": [0, -91]}) == ["$.coordinates: latitude -91 is outside -90..90"]
    assert lint({"type": "Point", "coordinates": ["13.4", "52.5"]}) == ["$.coordinates: position must be an array of 2 or 3 numbers"]
    assert lint({"type": "Point", "coordinates": [1, 2, 3, 4]}) == ["$.coordinates: position must be an array of 2 or 3 numbers"]
    assert lint({"type": "Point", "coordinates": [True, False]}) == ["$.coordinates: position must be an array of 2 or 3 numbers"]
    assert lint({"type": "Point", "coordinates": [float("nan"), 0]}) == ["$.coordinates: coordinates must be finite numbers"]

    assert lint({"type": "MultiPoint", "coordinates": []}) == []
    assert lint({"type": "MultiPoint", "coordinates": [[1, 2], [300, 4]]}) == [
        "$.coordinates[1]: longitude 300 is outside -180..180"
    ]
    assert lint({"type": "MultiPoint", "coordinates": "nope"}) == ["$.coordinates: expected an array of positions"]
    assert lint({"type": "LineString", "coordinates": [[0, 0]]}) == ["$.coordinates: expected at least 2 positions"]
    assert lint({"type": "LineString", "coordinates": [[0, 0], [1, 1]]}) == []
    assert lint({"type": "MultiLineString", "coordinates": [[[0, 0], [1, 1]], [[2, 2]]]}) == [
        "$.coordinates[1]: expected at least 2 positions"
    ]
    assert lint({"type": "MultiLineString", "coordinates": [[[0, 0], [95, 95]]]}) == [
        "$.coordinates[0][1]: latitude 95 is outside -90..90"
    ]
    assert lint({"type": "MultiLineString", "coordinates": {}}) == ["$.coordinates: expected an array of LineStrings"]
    assert lint({"type": "Polygon", "coordinates": "nope"}) == ["$.coordinates: polygon coordinates must be an array of linear rings"]

    square = [[0, 0], [2, 0], [2, 2], [0, 2], [0, 0]]
    hole = [[0.5, 0.5], [0.5, 1.5], [1.5, 1.5], [1.5, 0.5], [0.5, 0.5]]
    assert lint({"type": "Polygon", "coordinates": [square, hole]}) == []
    assert lint({"type": "Polygon", "coordinates": [[[0, 0], [1, 1], [2, 2], [0, 0]]]}) == [
        "$.coordinates[0]: ring has zero area"
    ]
    assert lint({"type": "Polygon", "coordinates": [[[0, 0], [2, 0], [2, 2]]]}) == [
        "$.coordinates[0]: ring must have at least 4 positions"
    ]
    unclosed = [[0, 0], [2, 0], [2, 2], [0, 2], [1, 1]]
    assert lint({"type": "Polygon", "coordinates": [unclosed]}) == [
        "$.coordinates[0]: ring is not closed: first [0, 0] != last [1, 1]"
    ]
    assert lint({"type": "MultiPolygon", "coordinates": [[square], [list(reversed(square))]]}) == [
        "$.coordinates[1][0]: exterior ring is clockwise; RFC 7946 winding is counterclockwise"
    ]
    assert lint({"type": "MultiPolygon", "coordinates": {}}) == ["$.coordinates: expected an array of polygons"]

    flat = {"type": "GeometryCollection", "geometries": [{"type": "Point", "coordinates": [0, 0]}, 5]}
    assert lint(flat) == ["$.geometries[1]: geometry must be an object or null"]
    assert lint({"type": "GeometryCollection", "geometries": {}}) == ["$.geometries: must be an array"]
    assert lint({"type": "GeometryCollection", "geometries": [{"type": "Circle"}]}) == [
        "$.geometries[0]: unknown geometry type 'Circle'"
    ]

    assert lint(_feature({"type": "Point", "coordinates": [0, 0]}, None)) == []
    assert lint(_feature(None, {"name": "unlocated"}, id="f-1")) == []
    assert lint(_feature(None, {}, id=7)) == []
    assert lint(_feature(None, {}, id=True)) == ["$.id: must be a string or a number"]
    assert lint({"type": "Feature", "properties": None}) == ["$.geometry: missing (use null for an unlocated feature)"]
    assert lint({"type": "Feature", "geometry": None}) == ["$.properties: missing (use null when there are none)"]
    assert lint(_feature("POINT (0 0)", {})) == ["$.geometry: geometry must be an object or null"]
    assert lint({"type": "FeatureCollection", "features": "nope"}) == ["$.features: must be an array"]
    assert lint({"type": "FeatureCollection", "features": [{"type": "Point", "coordinates": [0, 0]}]}) == [
        "$.features[0]: expected a Feature object"
    ]
    assert lint({"type": "FeatureCollection", "features": [_feature(None, {}), _feature(None, {})]}) == []
    assert count_features({"type": "FeatureCollection", "features": [{}] * 3}) == 3
    assert count_features(_feature(None, {})) == 1
    assert count_features({"type": "Point", "coordinates": [0, 0]}) == 0
    assert count_features("text") == 0


def test_bbox_rules_and_antimeridian(tmp_path: Path) -> None:
    script = tmp_path / "geojson_lint.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    lint = module["lint"]

    def fc(bbox: Any) -> dict[str, Any]:
        return {"type": "FeatureCollection", "bbox": bbox, "features": [_feature(None, {})]}

    assert lint(fc([100.0, 0.0, 105.0, 1.0])) == []
    assert lint(fc([100.0, 0.0, -100.0, 105.0, 1.0, 0.0])) == []
    assert lint(fc([177.0, -20.0, -178.0, -16.0])) == []  # crosses the antimeridian
    assert lint(fc([-10.0, 10.0, 10.0, -10.0])) == ["$.bbox: minimum on axis 1 is greater than the maximum"]
    assert lint(fc([-10.0, 0.0, 10.0, 10.0, 1.0, -5.0])) == ["$.bbox: minimum on axis 2 is greater than the maximum"]
    assert lint(fc([200.0, 0.0, 10.0, 10.0])) == ["$.bbox: longitude bounds must lie within -180..180"]
    assert lint(fc([-200.0, 0.0, 10.0, 10.0])) == ["$.bbox: longitude bounds must lie within -180..180"]
    assert lint(fc([-10.0, -95.0, 10.0, 10.0])) == ["$.bbox: latitude bounds must lie within -90..90"]
    assert lint(fc([0.0, 0.0, 1.0])) == ["$.bbox: bbox must contain 4 (2D) or 6 (3D) finite numbers"]
    assert lint(fc(["0", 0, 1, 1])) == ["$.bbox: bbox must contain 4 (2D) or 6 (3D) finite numbers"]
    assert lint(_feature(None, {}, bbox=[10.0, 10.0, 0.0, 0.0])) == [
        "$.bbox: minimum on axis 1 is greater than the maximum"
    ]

    table = _blocks()["table"]
    for needle in ("legacy crs", "position range", "winding", "ring closure", "line length", "feature members", "nested collections", "bbox"):
        assert needle in table, needle
