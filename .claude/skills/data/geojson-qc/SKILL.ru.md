---
name: geojson-qc
description: "Проверяйте GeoJSON по RFC 7946 до попадания на карту или в пространственную БД: структуру объектов и Feature, позиции и диапазоны, замкнутость колец, обход по правилу правой руки, bbox и устаревший crs с линтером без зависимостей."
category: data
tags: [geojson, rfc7946, gis, validation, geometry, winding, coordinates, data]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: geojson-qc
author: ssrjkk
---

# Контроль качества GeoJSON

> GeoJSON выглядит безобидным JSON, пока дырка не отрисуется сплошным полигоном, точка не упадёт в океан, а строгий импортёр не откажется от файла. Проверяйте структуру, диапазоны и обход до того, как файл увидит карта.

## Быстрый старт
1. Убедитесь, что файл — JSON-объект с `type` = Geometry, `Feature` или `FeatureCollection`; координаты — WGS 84, сначала долгота, затем широта в десятичных градусах.
2. Запустите `python geojson_lint.py map.geojson`; находки печатаются с путями вида `$.features[1].geometry.coordinates[0]: ...` и кодом выхода 1, а чистый файл — `map-fixed.geojson: OK (5 features)`.
3. Исправьте структуру, диапазоны, замкнутость и обход в источнике, повторите проверку и загрузите исправленный файл в реальный картографический стек.

## Когда использовать
- Перед загрузкой данных на карту, в тайловый конвейер, пространственную БД или маршрутизатор, особенно когда слой пуст или полигоны теряют дырки.
- Когда принимаете GeoJSON от пользователей, партнёров или генерации: проверяйте форму и диапазоны координат до любых геометрических операций.
- При миграции устаревших файлов GeoJSON 2008 с членом `crs` или данных, перепроецированных из другой системы координат — сначала перепроецируйте в WGS 84, затем линтуйте.
- Для негеографических графиков смотрите `data/data-visualization`; для табличных гейтов — `data/data-quality-gates`.

## Лучшие практики
- **Эталон — RFC 7946.** Объект GeoJSON — это JSON-объект с `type` из `Point`, `MultiPoint`, `LineString`, `MultiLineString`, `Polygon`, `MultiPolygon`, `GeometryCollection`, `Feature` или `FeatureCollection`. Все координаты используют WGS 84 (EPSG:4326, эквивалент OGC CRS84), долгота затем широта в десятичных градусах.
- **Сначала долгота, и проверяйте диапазон.** `[lon, lat]`, долгота −180..180, широта −90..90. Перепутанные пары часто выходят за диапазон и ловятся, но `[10, 45]` и `[45, 10]` валидны оба — сверяйте выборочные точки с известными местами. Объекты, пересекающие антимеридиан, СЛЕДУЕТ разрезать по ±180.
- **В позиции 2 или 3 числа.** RFC допускает два и более чисел (третье — высота в метрах); этот линтер принимает 2 или 3 конечных числа и отклоняет строки, null, булевы значения и более длинные массивы. Пустые массивы `coordinates` легальны и могут трактоваться как null-геометрии.
- **Кольца: 4 позиции, замкнуто, одинаковые концы.** Линейному кольцу нужно минимум 4 позиции, а первая и последняя позиции должны содержать идентичные значения; линтер отклоняет незамкнутые кольца и кольца нулевой площади.
- **Обход по правилу правой руки.** Внешние кольца — против часовой стрелки, дырки — по часовой (RFC 7946 §3.1.6). Производители ОБЯЗАНЫ его соблюдать, а парсеры НЕ ДОЛЖНЫ отклонять полигоны, нарушающие правило, ради обратной совместимости — поэтому чините обход в источнике, а не надейтесь, что каждый рендерер угадает дырки.
- **Члены Feature обязательны.** Feature нужны `geometry` (объект или null) и `properties` (объект или null — не массив), а `id`, если есть, должен быть строкой или числом. `FeatureCollection.features` содержит только объекты Feature: никаких голых геометрий и вложенных коллекций.
- **Держите GeometryCollection плоскими.** Вложенные GeometryCollection допустимы, но вредят совместимости, а коллекцию из одной части или одного типа геометрии лучше записать самой геометрией или типом Multi*.
- **Уберите устаревший член `crs`.** RFC 7946 его удалил; всё — WGS 84. Перепроецируйте данные в WGS 84 до того, как они станут GeoJSON.
- **Ограничивающие рамки следуют порядку осей.** `bbox` содержит 2×n конечных чисел (4 для 2D, 6 для 3D): запад, юг, восток, север, затем границы высоты. Минимум широты и высоты не может превышать максимум, а рамка, пересекающая антимеридиан, законно имеет запад больше востока — `[177.0, -20.0, -178.0, -16.0]` валидна и покрывает 5 градусов.
- **Линтер структурный, не топологический.** Он проверяет форму JSON, диапазоны, замкнутость, обход и bbox. Самопересечения, дырки вне внешнего кольца, перекрывающиеся кольца, схемы свойств и точность координат требуют геометрического движка или БД (GEOS, PostGIS `ST_IsValid`, GDAL) поверх него.

## Зависимости
Python 3.10+ и только стандартная библиотека (`json`, `math`, `pathlib`, `sys`). Без пакетов и сети.

## Примеры

Черновик `map.geojson`: устаревший `crs`, точка с долготой 200.5, полигон с внешним кольцом по часовой и дыркой против часовой, LineString из одной позиции, `properties` как массив и вложенная GeometryCollection.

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

Линтер `geojson_lint.py`: обходит документ с путями до места, проверяет каждый тип геометрии, позиции, кольца, обход, bbox и члены Feature и завершается с кодом 1, если что-то найдено.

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

Что печатает `python geojson_lint.py map.geojson` — семь находок с локациями, код выхода 1:

```text
$.crs: RFC 7946 uses WGS 84 only; remove the legacy crs member
$.features[0].geometry.coordinates: longitude 200.5 is outside -180..180
$.features[1].geometry.coordinates[0]: exterior ring is clockwise; RFC 7946 winding is counterclockwise
$.features[1].geometry.coordinates[1]: hole is counterclockwise; RFC 7946 holes wind clockwise
$.features[2].geometry.coordinates: expected at least 2 positions
$.features[3].properties: must be an object or null
$.features[4].geometry.geometries[1]: nested GeometryCollection; keep collections flat
```

Исправленный файл `map-fixed.geojson`: без `crs`, валидная точка, внешнее кольцо против часовой с дыркой по часовой, LineString из двух точек, `properties`-объект и плоская GeometryCollection.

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

`python geojson_lint.py map-fixed.geojson` завершается с кодом 0 и печатает:

```text
map-fixed.geojson: OK (5 features)
```

Проверки линтера и правила за ними:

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

## По шагам
1. Отформатируйте файл или держите исходник читаемым и сначала проверьте синтаксис JSON; ГИС-инструменты и редакторы не соглашаются, что это за файл, пока он не парсится.
2. Запускайте `python geojson_lint.py` для каждого экспортируемого файла; сначала исправляйте структурные находки (crs, члены Feature, вложенность геометрий), затем геометрические.
3. Перепроецируйте данные в WGS 84 нормальным инструментом до проверки диапазонов; никогда не удаляйте член `crs` из данных в метрах проекции.
4. Исправляйте позиции, замкнутость и обход колец в источнике (GeoPandas, QGIS, GDAL, ваш генератор); разворот кольца — это не то же самое, что сдвиг стартовой вершины.
5. Повторите линт, затем прогоните топологическую валидацию в геометрическом движке или БД (самопересечения, дырки внутри внешнего кольца) и проверьте рендер в целевой карте.
6. Держите линтер в CI для публикуемых или принимаемых файлов рядом с проверкой схемы ваших полей `properties`.

## Валидация
- `python geojson_lint.py map.geojson` завершается с кодом 1 и печатает семь задокументированных находок по порядку: устаревший crs, долгота 200.5, внешнее кольцо по часовой, дырка против часовой, LineString из одной позиции, `properties`-массив, вложенная GeometryCollection.
- `python geojson_lint.py map-fixed.geojson` завершается с кодом 0 и печатает `map-fixed.geojson: OK (5 features)`; одиночный Feature печатает `OK (1 feature)`.
- Покрытые граничные случаи: невалидный JSON со строкой и столбцом, документы не-объекты, неизвестные типы, перепутанные или строковые координаты, широта вне диапазона, незамкнутые и нулевой площади кольца, элементы MultiPoint, MultiLineString и MultiPolygon, отсутствующие geometry или properties, неверные id, битый и выходящий за диапазон bbox, а также рамки, пересекающие антимеридиан (`[177.0, -20.0, -178.0, -16.0]` принимается, а юг > севера отклоняется).
- Линтер проверяет только структуру и плоский обход; он не валидирует топологию, схемы свойств и то, лежит ли точка на суше.

## Решение проблем
- Дырки полигонов отрисовываются сплошными или наоборот: обход дырки или внешнего кольца перевёрнут; сделайте внешнее кольцо против часовой, дырки по часовой и повторите линт.
- Карта пуста или объекты в океане: координаты могут быть перепутаны (сначала широта), заданы строками или в метрах проекции в файле WGS 84; проверьте диапазоны и выборочные точки и перепроецируйте правильно.
- Строгий импортёр жалуется на `crs`: устаревший член всё ещё на месте; уберите его и перепроецируйте данные в WGS 84 до экспорта.
- Кольцо помечено незамкнутым после правки: потеряна замыкающая вершина или она отличается третьей координатой; добавьте в конец точно первую позицию.
- Объекты пустые на карте: `geometry` отсутствует, задана строкой WKT или `properties` — массив; используйте null для объектов без локации и не кладите WKT в GeoJSON.
- Тихоокеанский bbox выглядит «перевёрнутым», но валиден: у рамок, пересекающих антимеридиан, запад больше востока; линтер требует только юг ≤ север и диапазоны долготы.
- Всё проходит, но маршрутизация или наложения ломаются: проблемы топологии (самопересечения, дырка вне внешнего кольца, дубли вершин) или точность; запустите проверки `ST_IsValid`/GEOS/GDAL и посмотрите координаты.

## Первоисточники
- [RFC 7946: The GeoJSON Format](https://datatracker.ietf.org/doc/html/rfc7946) · [geojson.org](https://geojson.org/)
- [geojson/schema: JSON Schema for GeoJSON](https://github.com/geojson/schema) · [Wikipedia: GeoJSON](https://en.wikipedia.org/wiki/GeoJSON)
- [EPSG:4326 — WGS 84](https://epsg.io/4326)
