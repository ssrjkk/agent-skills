---
name: geojson-qc
description: "Validate GeoJSON against RFC 7946 before it reaches a map or spatial database: object and feature structure, positions and ranges, ring closure, right-hand-rule winding, bbox and legacy crs with a zero-dependency linter."
category: data
tags: [geojson, rfc7946, gis, validation, geometry, winding, coordinates, data]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# GeoJSON QC

> GeoJSON looks like harmless JSON until a hole renders as a solid polygon, a point lands in the ocean and a strict importer refuses the file. Check structure, ranges and winding before any map sees it.

## Quick Start
1. Confirm the file is a JSON object with `type` = Geometry, `Feature` or `FeatureCollection`; coordinates are WGS 84 longitude then latitude in decimal degrees.
2. Run `python geojson_lint.py map.geojson`; findings print as locations such as `$.features[1].geometry.coordinates[0]: ...` with exit code 1, and a clean file prints `map-fixed.geojson: OK (5 features)`.
3. Fix structure, ranges, closure and winding at the source, rerun, then load the fixed file in your real map stack.

## When to Use
- Before loading a dataset into a map, tile pipeline, spatial database or routing engine, especially when a layer shows nothing or polygons lose their holes.
- When accepting GeoJSON from users, partners or generated output: validate shape and coordinate ranges before any geometry operation.
- When migrating legacy GeoJSON 2008 files that still carry a `crs` member, or data reprojected from another coordinate system — reproject to WGS 84 first, then lint.
- For non-geographic charts see `data/data-visualization`; for tabular data gates see `data/data-quality-gates`.

## Best Practices
- **RFC 7946 is the reference.** A GeoJSON object is a JSON object with `type` in `Point`, `MultiPoint`, `LineString`, `MultiLineString`, `Polygon`, `MultiPolygon`, `GeometryCollection`, `Feature` or `FeatureCollection`. All coordinates use WGS 84 (EPSG:4326, equivalent to OGC CRS84) with longitude then latitude in decimal degrees.
- **Longitude first, and range-check it.** `[lon, lat]` with longitude −180..180 and latitude −90..90. Swapped pairs often fall outside a range and get caught, but `[10, 45]` versus `[45, 10]` is valid both ways — eyeball sample points against known places. Objects crossing the antimeridian SHOULD be cut at ±180.
- **Positions have 2 or 3 numbers.** The RFC allows two or more numbers (third is altitude in metres); this linter accepts 2 or 3 finite numbers and rejects strings, nulls, booleans and longer arrays. Empty `coordinates` arrays are legal and may be interpreted as null geometries.
- **Rings: 4 positions, closed, identical ends.** A linear ring needs at least 4 positions and its first and last positions must contain identical values; the linter rejects unclosed rings and zero-area rings.
- **Right-hand rule for winding.** Exterior rings are counterclockwise and holes are clockwise (RFC 7946 §3.1.6). Producers MUST follow it, while parsers SHOULD NOT reject polygons that do not, for backwards compatibility — so fix winding at the source instead of hoping every renderer guesses holes correctly.
- **Feature members are required.** A Feature needs `geometry` (object or null) and `properties` (object or null — not an array), and `id` if present must be a string or number. `FeatureCollection.features` contains Feature objects only: no bare geometries and no nested collections.
- **Keep GeometryCollections flat.** Nested GeometryCollections are allowed but hurt interoperability, and a collection holding one part or one geometry type is better written as that geometry or a Multi* type.
- **Remove the legacy `crs` member.** RFC 7946 removed it; everything is WGS 84. Reproject data to WGS 84 before it becomes GeoJSON.
- **Bounding boxes follow the axes order.** `bbox` has 2×n finite numbers (4 for 2D, 6 for 3D): west, south, east, north, then altitude bounds. Latitude and altitude minima cannot exceed maxima, while a bbox crossing the antimeridian legitimately has west greater than east — `[177.0, -20.0, -178.0, -16.0]` is valid and spans 5 degrees.
- **This linter is structural, not topological.** It checks JSON shape, ranges, closure, winding and bbox. Self-intersections, holes outside the exterior, overlapping rings, property schemas and coordinate precision need a geometry engine or database (GEOS, PostGIS `ST_IsValid`, GDAL) on top.

## Dependencies
Python 3.10+ and the standard library (`json`, `math`, `pathlib`, `sys`) only. No packages and no network.

## Examples

A draft file, `map.geojson`: legacy `crs`, a point at longitude 200.5, a polygon with a clockwise exterior and a counterclockwise hole, a one-point LineString, `properties` as an array and a nested GeometryCollection.

```json
{
  "type": "FeatureCollection",
  "crs": {"type": "name", "properties": {"name": "EPSG:4326"}},
  "features": [
    {
      "type": "Feature",
      "properties": {"name": "Pier"},
      "geometry": {"type": "Point", "coordinates": [200.5, 10.0]}
    },
    {
      "type": "Feature",
      "properties": {"name": "Yard"},
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [[0, 0], [0, 2], [2, 2], [2, 0], [0, 0]],
          [[0.5, 0.5], [1.5, 0.5], [1.5, 1.5], [0.5, 1.5], [0.5, 0.5]]
        ]
      }
    },
    {
      "type": "Feature",
      "properties": {"name": "Route"},
      "geometry": {"type": "LineString", "coordinates": [[13.4, 52.5]]}
    },
    {
      "type": "Feature",
      "properties": ["not", "an", "object"],
      "geometry": null
    },
    {
      "type": "Feature",
      "properties": {"name": "Nested"},
      "geometry": {
        "type": "GeometryCollection",
        "geometries": [
          {"type": "Point", "coordinates": [13.4, 52.5]},
          {"type": "GeometryCollection", "geometries": []}
        ]
      }
    }
  ]
}
```

The linter, `geojson_lint.py`: walks the document with location paths, checks each geometry type, validates positions, rings, winding, bbox and feature members, and exits 1 when anything is found.

```python
import json
import math
import sys
from pathlib import Path

GEOMETRY_TYPES = {"Point", "MultiPoint", "LineString", "MultiLineString", "Polygon", "MultiPolygon", "GeometryCollection"}


def is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_position(position: object, path: str, problems: list[str]) -> bool:
    if not isinstance(position, list) or not 2 <= len(position) <= 3 or not all(is_number(value) for value in position):
        problems.append(f"{path}: position must be an array of 2 or 3 numbers")
        return False
    if not all(math.isfinite(value) for value in position):
        problems.append(f"{path}: coordinates must be finite numbers")
        return False
    longitude, latitude = position[0], position[1]
    ok = True
    if not -180 <= longitude <= 180:
        problems.append(f"{path}: longitude {longitude} is outside -180..180")
        ok = False
    if not -90 <= latitude <= 90:
        problems.append(f"{path}: latitude {latitude} is outside -90..90")
        ok = False
    return ok


def check_positions(coords: object, path: str, minimum: int, problems: list[str]) -> bool:
    if not isinstance(coords, list) or (minimum > 0 and len(coords) < minimum):
        problems.append(f"{path}: expected at least {minimum} positions")
        return False
    valid = True
    for index, position in enumerate(coords):
        valid = check_position(position, f"{path}[{index}]", problems) and valid
    return valid


def signed_area(ring: list[list[float]]) -> float:
    """Shoelace sum in degrees: positive means counterclockwise."""
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:])) / 2


def check_ring(ring: object, path: str, exterior: bool, problems: list[str]) -> None:
    if not isinstance(ring, list) or len(ring) < 4:
        problems.append(f"{path}: ring must have at least 4 positions")
        return
    if not check_positions(ring, path, 4, problems):
        return
    if ring[0] != ring[-1]:
        problems.append(f"{path}: ring is not closed: first {ring[0]} != last {ring[-1]}")
        return
    area = signed_area(ring)
    if area == 0:
        problems.append(f"{path}: ring has zero area")
    elif exterior and area < 0:
        problems.append(f"{path}: exterior ring is clockwise; RFC 7946 winding is counterclockwise")
    elif not exterior and area > 0:
        problems.append(f"{path}: hole is counterclockwise; RFC 7946 holes wind clockwise")


def check_polygon(rings: object, path: str, problems: list[str]) -> None:
    if not isinstance(rings, list):
        problems.append(f"{path}: polygon coordinates must be an array of linear rings")
        return
    for index, ring in enumerate(rings):
        check_ring(ring, f"{path}[{index}]", index == 0, problems)


def check_geometry(geom: object, path: str, problems: list[str]) -> None:
    if not isinstance(geom, dict):
        problems.append(f"{path}: geometry must be an object or null")
        return
    kind = geom.get("type")
    if kind not in GEOMETRY_TYPES:
        problems.append(f"{path}: unknown geometry type {kind!r}")
        return
    if kind == "GeometryCollection":
        members = geom.get("geometries")
        if not isinstance(members, list):
            problems.append(f"{path}.geometries: must be an array")
            return
        for index, member in enumerate(members):
            if isinstance(member, dict) and member.get("type") == "GeometryCollection":
                problems.append(f"{path}.geometries[{index}]: nested GeometryCollection; keep collections flat")
            check_geometry(member, f"{path}.geometries[{index}]", problems)
        return
    coords, where = geom.get("coordinates"), f"{path}.coordinates"
    if kind == "Point":
        check_position(coords, where, problems)
    elif kind == "MultiPoint":
        if not isinstance(coords, list):
            problems.append(f"{where}: expected an array of positions")
        else:
            for index, position in enumerate(coords):
                check_position(position, f"{where}[{index}]", problems)
    elif kind == "LineString":
        check_positions(coords, where, 2, problems)
    elif kind == "MultiLineString":
        if not isinstance(coords, list):
            problems.append(f"{where}: expected an array of LineStrings")
        else:
            for index, line in enumerate(coords):
                check_positions(line, f"{where}[{index}]", 2, problems)
    elif kind == "Polygon":
        check_polygon(coords, where, problems)
    elif kind == "MultiPolygon":
        if not isinstance(coords, list):
            problems.append(f"{where}: expected an array of polygons")
        else:
            for index, polygon in enumerate(coords):
                check_polygon(polygon, f"{where}[{index}]", problems)


def check_bbox(bbox: object, path: str, problems: list[str]) -> None:
    if not isinstance(bbox, list) or len(bbox) not in (4, 6) or not all(is_number(value) and math.isfinite(value) for value in bbox):
        problems.append(f"{path}: bbox must contain 4 (2D) or 6 (3D) finite numbers")
        return
    axes = len(bbox) // 2
    for index in range(1, axes):  # latitude and altitude increase; longitude may wrap across the antimeridian
        if bbox[index] > bbox[index + axes]:
            problems.append(f"{path}: minimum on axis {index} is greater than the maximum")
    if any(value < -180 or value > 180 for value in (bbox[0], bbox[axes])):
        problems.append(f"{path}: longitude bounds must lie within -180..180")
    if bbox[1] < -90 or bbox[1 + axes] > 90:
        problems.append(f"{path}: latitude bounds must lie within -90..90")


def check_feature(feature: object, path: str, problems: list[str]) -> None:
    if not isinstance(feature, dict) or feature.get("type") != "Feature":
        problems.append(f"{path}: expected a Feature object")
        return
    if "geometry" not in feature:
        problems.append(f"{path}.geometry: missing (use null for an unlocated feature)")
    elif feature["geometry"] is not None:
        check_geometry(feature["geometry"], f"{path}.geometry", problems)
    if "properties" not in feature:
        problems.append(f"{path}.properties: missing (use null when there are none)")
    elif feature["properties"] is not None and not isinstance(feature["properties"], dict):
        problems.append(f"{path}.properties: must be an object or null")
    if "id" in feature and (isinstance(feature["id"], bool) or not isinstance(feature["id"], (str, int, float))):
        problems.append(f"{path}.id: must be a string or a number")
    if "bbox" in feature:
        check_bbox(feature["bbox"], f"{path}.bbox", problems)


def lint(doc: object) -> list[str]:
    problems: list[str] = []
    if not isinstance(doc, dict):
        return ["$: GeoJSON document must be a JSON object"]
    if "crs" in doc:
        problems.append("$.crs: RFC 7946 uses WGS 84 only; remove the legacy crs member")
    kind = doc.get("type")
    if kind != "Feature" and "bbox" in doc:
        check_bbox(doc["bbox"], "$.bbox", problems)
    if kind == "FeatureCollection":
        features = doc.get("features")
        if not isinstance(features, list):
            problems.append("$.features: must be an array")
        else:
            for index, feature in enumerate(features):
                check_feature(feature, f"$.features[{index}]", problems)
    elif kind == "Feature":
        check_feature(doc, "$", problems)
    elif kind in GEOMETRY_TYPES:
        check_geometry(doc, "$", problems)
    else:
        problems.append(f"$.type: unknown GeoJSON type {kind!r}")
    return problems


def count_features(doc: object) -> int:
    if isinstance(doc, dict):
        if doc.get("type") == "FeatureCollection" and isinstance(doc.get("features"), list):
            return len(doc["features"])
        if doc.get("type") == "Feature":
            return 1
    return 0


if __name__ == "__main__":
    output: list[str] = []
    failed = False
    for argument in sys.argv[1:]:
        path = Path(argument)
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            failed = True
            output.append(f"{path.name}: invalid JSON: {error.msg} at line {error.lineno} column {error.colno}")
            continue
        problems = lint(doc)
        if problems:
            failed = True
            output.extend(problems)
        else:
            count = count_features(doc)
            output.append(f"{path.name}: OK ({count} {'feature' if count == 1 else 'features'})")
    print("\n".join(output))
    raise SystemExit(1 if failed else 0)
```

What `python geojson_lint.py map.geojson` prints — seven findings with their locations, exit code 1:

```text
$.crs: RFC 7946 uses WGS 84 only; remove the legacy crs member
$.features[0].geometry.coordinates: longitude 200.5 is outside -180..180
$.features[1].geometry.coordinates[0]: exterior ring is clockwise; RFC 7946 winding is counterclockwise
$.features[1].geometry.coordinates[1]: hole is counterclockwise; RFC 7946 holes wind clockwise
$.features[2].geometry.coordinates: expected at least 2 positions
$.features[3].properties: must be an object or null
$.features[4].geometry.geometries[1]: nested GeometryCollection; keep collections flat
```

The repaired file, `map-fixed.geojson`: no `crs`, a valid point, a counterclockwise exterior with a clockwise hole, a two-point LineString, object `properties`, and a flat GeometryCollection.

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {"name": "Pier"},
      "geometry": {"type": "Point", "coordinates": [-0.12, 51.5]}
    },
    {
      "type": "Feature",
      "properties": {"name": "Yard"},
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [[0, 0], [2, 0], [2, 2], [0, 2], [0, 0]],
          [[0.5, 0.5], [0.5, 1.5], [1.5, 1.5], [1.5, 0.5], [0.5, 0.5]]
        ]
      }
    },
    {
      "type": "Feature",
      "properties": {"name": "Route"},
      "geometry": {"type": "LineString", "coordinates": [[13.4, 52.5], [13.5, 52.6]]}
    },
    {
      "type": "Feature",
      "properties": {},
      "geometry": null
    },
    {
      "type": "Feature",
      "properties": {"name": "Flat"},
      "geometry": {
        "type": "GeometryCollection",
        "geometries": [
          {"type": "Point", "coordinates": [13.4, 52.5]},
          {"type": "Point", "coordinates": [-0.12, 51.5]}
        ]
      }
    }
  ]
}
```

`python geojson_lint.py map-fixed.geojson` exits 0 and prints:

```text
map-fixed.geojson: OK (5 features)
```

The checks the linter applies, and the rules behind them:

```text
check                 RFC 7946 rule                                    example finding
legacy crs            WGS 84 only; the crs member was removed          $.crs: RFC 7946 uses WGS 84 only; remove the legacy crs member
position range        lon -180..180, lat -90..90, 2-3 finite numbers   longitude 200.5 is outside -180..180
winding               exterior CCW, holes CW (right-hand rule)         exterior ring is clockwise; RFC 7946 winding is counterclockwise
ring closure          first and last positions identical; >= 4 points  ring is not closed: first [...] != last [...]
line length           LineString needs at least 2 positions            expected at least 2 positions
feature members       geometry object/null, properties object/null     properties: must be an object or null
nested collections    SHOULD avoid nested GeometryCollection           nested GeometryCollection; keep collections flat
bbox                  4 or 6 numbers, lat/alt min <= max, lon wraps    bbox: minimum on axis 1 is greater than the maximum
```

## Step-by-Step
1. Pretty-print or keep the source readable and validate JSON syntax first; GIS tools and editors disagree on what a file is until it parses.
2. Run `python geojson_lint.py` on every exported file; fix structural findings (crs, feature members, geometry nesting) before geometric ones.
3. Reproject data to WGS 84 with a proper tool before linting coordinate ranges; never just delete the `crs` member from projected metres.
4. Fix positions, ring closure and winding at the source (GeoPandas, QGIS, GDAL, your generator); reversing ring order is not the same as rotating the start vertex.
5. Rerun the linter, then run topology validation in a geometry engine or database (self-intersections, holes inside exteriors) and test-render in the target map.
6. Keep the linter in CI for files you publish or accept, next to schema checks for your own `properties` fields.

## Validation
- `python geojson_lint.py map.geojson` exits 1 and prints the seven documented findings in order: legacy crs, longitude 200.5, clockwise exterior ring, counterclockwise hole, one-position LineString, array properties, nested GeometryCollection.
- `python geojson_lint.py map-fixed.geojson` exits 0 and prints `map-fixed.geojson: OK (5 features)`; a bare Feature prints `OK (1 feature)`.
- Covered edge cases: invalid JSON with line and column, non-object documents, unknown types, swapped or string coordinates, out-of-range latitude, unclosed and zero-area rings, MultiPoint, MultiLineString and MultiPolygon members, missing geometry or properties, bad feature ids, malformed and out-of-range bbox, and bboxes that cross the antimeridian (`[177.0, -20.0, -178.0, -16.0]` is accepted while south > north is rejected).
- The linter checks structure and planar winding only; it does not validate topology, property schemas or whether a point is on land.

## Troubleshooting
- Polygon holes render filled or the wrong way: hole or exterior winding is reversed; make the exterior counterclockwise and holes clockwise, then re-lint.
- The map shows nothing or features in the ocean: coordinates may be swapped (latitude first), strings instead of numbers, or projected metres left in a WGS 84 file; check ranges and sample points and reproject properly.
- A strict importer complains about `crs`: the legacy member is still present; remove it and reproject data to WGS 84 before export.
- A ring is reported unclosed after editing: the closure vertex was dropped or differs in the third coordinate; append the exact first position as the last one.
- Features appear blank in the map: `geometry` is missing, is a WKT string, or `properties` is an array; use null for unlocated features and keep WKT out of GeoJSON.
- A Pacific bbox looks "inverted" but is valid: antimeridian-crossing bboxes have west greater than east; the linter only enforces south ≤ north and longitude ranges.
- Everything passes but routing or overlays still fail: topology problems (self-intersections, hole outside exterior, duplicate vertices) or precision limits; run `ST_IsValid`/GEOS/GDAL checks and inspect the coordinates.

## Primary Sources
- [RFC 7946: The GeoJSON Format](https://datatracker.ietf.org/doc/html/rfc7946) · [geojson.org](https://geojson.org/)
- [geojson/schema: JSON Schema for GeoJSON](https://github.com/geojson/schema) · [Wikipedia: GeoJSON](https://en.wikipedia.org/wiki/GeoJSON)
- [EPSG:4326 — WGS 84](https://epsg.io/4326)
