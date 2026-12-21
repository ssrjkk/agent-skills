---
name: save-systems
description: "Сохраняйте прогресс игрока надёжно: версионированный конверт с контрольной суммой, атомарная запись, миграции схемы только вперёд, восстановление после повреждённых сохранений и честные границы против читерства."
category: gamedev
tags: [gamedev, save-games, persistence, migrations, checksum, atomic-write, reliability]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: save-systems
author: ssrjkk
---

# Системы сохранений

> Сохранение — единственный артефакт, потерю которого игрок не простит. Пишите его атомарно, версионируйте с первого дня и считайте каждый байт недоверенным при загрузке.

## Быстрый старт
1. Оберните состояние в конверт: `{"version", "checksum", "payload"}`, где checksum хеширует канонический payload, а не байты файла.
2. Пишите атомарно: временный файл в той же папке, flush и fsync, затем `os.replace`; при любой ошибке удаляйте временный файл.
3. При загрузке сначала проверяйте checksum, затем мигрируйте старые версии шаг за шагом; сохранения из более новой сборки отклоняйте, а не теряйте поля молча.

## Когда использовать
- Когда добавляете слоты сохранений, облачную синхронизацию, автосохранение или чекпоинты в игру или интерактивное приложение.
- Когда изменение схемы добавляет, переименовывает или удаляет поле, а у игроков уже есть сохранения на диске.
- Когда игроки сообщают о повреждённых сохранениях после сбоя, заполненного диска или потери питания.
- Для формы хранимых данных смотрите `database/schema-migrations`; для анти-чита и серверной авторитетности — `security/owasp-web-security`; что не хранить в логах и файлах — `security/secrets-management`.

## Лучшие практики
- **Оборачивайте в конверт с первого релиза.** `version` (целая версия схемы), `checksum` (SHA-256 канонического payload) и `payload`. Без версии нет безопасного способа поменять формат позже; без контрольной суммы не отличить повреждение от легитимной правки.
- **Хешируйте канонический payload.** Сериализуйте payload с отсортированными ключами и фиксированными разделителями до хеширования, чтобы форматирование и порядок ключей никогда не ломали проверку. Контрольная сумма ловит повреждения и обрезку, но не является границей безопасности.
- **Пишите атомарно, никогда на месте.** Временный файл в целевой папке, `flush()`, `os.fsync()`, закрытие, затем `os.replace()` — атомарное переименование на той же файловой системе. Убирайте временный файл при исключении. Сбой оставляет либо старое сохранение, либо новое, но не полузаписанный файл.
- **Проверяйте до доверия.** При загрузке проверьте поля конверта, пересчитайте checksum по сохранённому payload и только потом мигрируйте и используйте. Ловите ошибки JSON и несовпадение checksum как повреждённый слот, а не как падение.
- **Мигрируйте только вперёд.** Одна функция на шаг (`v1 → v2`, `v2 → v3`), сцепляемые до текущей версии. Держите фикстуру каждой исторической версии в тестах и никогда не правьте старый шаг: старые сохранения игроков всё ещё проходят через него.
- **Отклоняйте будущее.** Сохранение от более новой сборки (`version > CURRENT_VERSION`) должно отклоняться с понятным сообщением, а не загружаться частично с молчаливой потерей данных.
- **Держите последнюю рабочую копию.** Ротируйте два слота (A/B) или храните предыдущий файл как резервную копию: если новейшее сохранение не прошло checksum, откатитесь на старый слот и скажите игроку, что произошло. Облачные сохранения хранят серверные версии.
- **Будьте честны насчёт читерства.** Сохранение на устройстве игрока подконтрольно игроку: контрольные суммы ловят аварии, а не читы. Всё экономически важное (валюта, покупки, таблицы лидеров) держите авторитетным на сервере; шифрование или подпись клиентских сохранений помогают, только если ключ никогда не попадает на клиент.
- **Сохраняйте малым и вне горячего пути.** Пишите на чекпоинтах, а не каждый кадр; для больших миров сохраняйте только изменённые секции; дисковый ввод-вывод выполняйте вне потока рендера и никогда не блокируйте игровой цикл.
- **Не храните приватные данные.** Никаких паролей, токенов и лишних персональных данных в открытых сохранениях; храните минимум необходимого и выполняйте запросы на удаление и в облачных, и в локальных сохранениях.

## Зависимости
Python 3.10+ и стандартная библиотека (`json`, `hashlib`, `os`, `tempfile`) для примера. Без пакетов.

## Примеры

Как выглядят конверты: старое сохранение v1 от прежней сборки и конверт v2, записанный после загрузки и сохранения.

```text
legacy v1 (old build):
{"version": 1, "checksum": "<sha256 of the canonical payload>", "payload": {"player": "Ada", "gold": 120, "level": 3}}

current v2 (after load + save):
{"version": 2, "checksum": "<sha256 of the canonical payload>", "payload": {"checkpoint": "pier", "coins": 150, "level": 4, "player": "Ada"}}
```

Система сохранений, `save_system.py`: канонический checksum, атомарная запись, проверка целостности до миграции, шаг v1 → v2 только вперёд и отказ от будущих версий.

```python
from pathlib import Path
import hashlib
import json
import os
import tempfile

CURRENT_VERSION = 2


def checksum(payload: dict) -> str:
    """Hash the canonical payload, so key order and whitespace never change the result."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def save(path: Path, payload: dict) -> None:
    """Write atomically: a crash leaves either the old file or the new one, never a torn file."""
    envelope = {"version": CURRENT_VERSION, "checksum": checksum(payload), "payload": payload}
    data = json.dumps(envelope, ensure_ascii=False, sort_keys=True).encode("utf-8")
    handle, temp_name = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as temp:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
        os.replace(temp_name, path)
    except BaseException:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
        raise


def load(path: Path) -> dict:
    """Verify integrity first, then migrate an older envelope to the current schema."""
    envelope = json.loads(path.read_text(encoding="utf-8"))
    if not {"version", "checksum", "payload"} <= set(envelope):
        raise ValueError("save file is missing envelope fields")
    if envelope["checksum"] != checksum(envelope["payload"]):
        raise ValueError("save file checksum mismatch")
    payload, version = envelope["payload"], int(envelope["version"])
    if version > CURRENT_VERSION:
        raise ValueError(f"save version {version} is newer than this build ({CURRENT_VERSION})")
    if version == 1:
        payload = {"player": payload["player"], "coins": payload.get("gold", 0), "level": payload["level"], "checkpoint": "start"}
    elif version != CURRENT_VERSION:
        raise ValueError(f"no migration path from version {version}")
    return payload


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        legacy = {"player": "Ada", "gold": 120, "level": 3}
        (root / "legacy.json").write_text(
            json.dumps({"version": 1, "checksum": checksum(legacy), "payload": legacy}), encoding="utf-8"
        )
        print("migrated:", load(root / "legacy.json"))
        save(root / "slot_a.json", {"player": "Ada", "coins": 150, "level": 4, "checkpoint": "pier"})
        print("roundtrip:", load(root / "slot_a.json"))
        envelope = json.loads((root / "slot_a.json").read_text(encoding="utf-8"))
        envelope["payload"]["coins"] = 999999
        (root / "tampered.json").write_text(json.dumps(envelope), encoding="utf-8")
        try:
            load(root / "tampered.json")
        except ValueError as error:
            print("tampered:", error)
        (root / "future.json").write_text(
            json.dumps({"version": 99, "checksum": checksum(legacy), "payload": legacy}), encoding="utf-8"
        )
        try:
            load(root / "future.json")
        except ValueError as error:
            print("future:", error)
        print("temp files left:", len(list(root.glob("*.tmp"))))
```

Что печатает скрипт: сохранение v1 мигрируется, новое сохранение проходит круговой путь, подменённый payload отклоняется, будущая версия отклоняется, временных файлов не осталось.

```text
migrated: {'player': 'Ada', 'coins': 120, 'level': 3, 'checkpoint': 'start'}
roundtrip: {'checkpoint': 'pier', 'coins': 150, 'level': 4, 'player': 'Ada'}
tampered: save file checksum mismatch
future: save version 99 is newer than this build (2)
temp files left: 0
```

Правила, которые стоит держать на стене:

```text
1. Envelope every save: {"version", "checksum", "payload"}; checksum covers the canonical payload, not the whole file.
2. Write atomically: temp file in the same folder, flush + fsync, then os.replace; clean the temp file on failure.
3. Verify before migrating: check the envelope and checksum on the stored payload, then migrate v1 -> v2 -> v3 step by step.
4. Never rewrite an old migration step; keep a stored fixture of every released version in tests.
5. Refuse saves from a newer build instead of silently dropping fields.
6. Keep the last known good save (slots A/B): if the newest fails the checksum, fall back and tell the player.
7. No secrets or personal data in plain saves; checksums detect corruption, not cheating - keep economies server-side.
8. Test: tamper with one byte, truncate the file, load a v1 fixture, simulate a crash mid-write.
```

## По шагам
1. Определите схему payload и поставьте `version = 1` в конверте с первой публичной сборки.
2. Реализуйте `checksum` по каноническому payload и оборачивайте каждую запись в конверт.
3. Реализуйте `save` с временным файлом в целевой папке, flush, fsync и `os.replace`, удаляя временный файл при сбое.
4. Реализуйте `load` в порядке: разбор JSON, проверка полей конверта, проверка checksum, проверка версии, миграция, возврат.
5. Добавьте по одной функции миграции на шаг версии и фикстуры каждой выпущенной версии в набор тестов.
6. Добавьте ротацию слотов (A/B) или резервную копию и сообщение о восстановлении, когда новейший слот повреждён.
7. Держите авторитетные экономические данные на сервере; задокументируйте, что остаётся на клиенте и почему.
8. Протестируйте подмену, обрезку, будущие версии, отсутствующие поля, сбой во время сохранения и папку только для чтения.

## Валидация
- `python save_system.py` завершается с кодом 0 и печатает пять строк выше: старый payload v1 мигрирован (`gold` → `coins`, `checkpoint: start`), новое сохранение проходит круговой путь, подмена `coins` даёт `save file checksum mismatch`, версия 99 — `save version 99 is newer than this build (2)`, временных `.tmp`-файлов не осталось.
- `checksum` даёт одинаковый дайджест независимо от порядка ключей и пробелов и другой дайджест при изменении любого значения.
- `load` отклоняет отсутствующие поля конверта, обрезанные или не-JSON файлы и неизвестные старые версии через `ValueError`; неудачный `save` оставляет предыдущий файл нетронутым.
- Контрольная сумма защищает только от повреждений; пример не заявляет анти-чит защиту и не хранит секретов.

## Решение проблем
- Сохранения повреждены после сбоя: файл писали на месте; перейдите на временный файл + fsync + `os.replace` в той же папке.
- Checksum не сходится после легитимного обновления: payload сериализовали по-другому до хеширования; всегда хешируйте каноническую форму, а не сырой текст.
- Старые сохранения перестали загружаться после рефакторинга: старый шаг миграции отредактировали или удалили; восстановите его и держите фикстуры версий в тестах.
- Игра зависает во время сохранения: дисковый ввод-вывод идёт в главном потоке или каждый кадр; сохраняйте на чекпоинтах, только изменённые секции, вне потока рендера.
- Сохранение новой сборки уничтожено старой: отклоняйте `version > CURRENT_VERSION` до касания payload и попросите игрока обновиться.
- Игроки правят монеты: ожидаемо — клиентские сохранения редактируемы; переносите покупки, валюту и рейтинги на серверную авторитетность.
- Папка сохранений только для чтения или заполнена: ловите ошибку ввода-вывода, не трогайте предыдущий слот и покажите понятное сообщение вместо падения.

## Первоисточники
- [Python: os.replace](https://docs.python.org/3/library/os.html#os.replace) · [Python: tempfile](https://docs.python.org/3/library/tempfile.html) · [Python: hashlib](https://docs.python.org/3/library/hashlib.html) · [Python: json](https://docs.python.org/3/library/json.html)
- [RFC 8785: JSON Canonicalization Scheme](https://www.rfc-editor.org/rfc/rfc8785) · [SQLite: atomic commit](https://www.sqlite.org/atomiccommit.html) · [Microsoft GDK: gaming documentation](https://learn.microsoft.com/en-us/gaming/gdk/)
