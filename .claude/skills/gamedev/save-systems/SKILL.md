---
name: save-systems
description: "Save player progress safely: a versioned envelope with checksums, atomic writes, forward-only schema migrations, recovery from corrupted saves and honest limits against cheating."
category: gamedev
tags: [gamedev, save-games, persistence, migrations, checksum, atomic-write, reliability]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Save Systems

> A save file is the one artifact a player cannot forgive losing. Write it atomically, version it from day one and treat every byte as untrusted on load.

## Quick Start
1. Wrap the state in an envelope: `{"version", "checksum", "payload"}`, where the checksum hashes the canonical payload, not the file bytes.
2. Write atomically: temp file in the same folder, flush and fsync, then `os.replace`; delete the temp on any failure.
3. On load verify the checksum first, then migrate older versions step by step; refuse saves from a newer build instead of dropping fields.

## When to Use
- When adding save slots, cloud sync, autosave or checkpoints to a game or interactive app.
- When a schema change adds, renames or removes a field and existing players already have saves on disk.
- When players report corrupted saves after a crash, a full disk or a power loss.
- For the shape of stored data see `database/schema-migrations`; for anti-cheat and server authority see `security/owasp-web-security`; for what to keep out of logs and files see `security/secrets-management`.

## Best Practices
- **Envelope every save from the first release.** `version` (integer schema version), `checksum` (SHA-256 of the canonical payload) and `payload`. Without a version there is no safe way to change the format later; without a checksum you cannot tell corruption from a legitimate edit.
- **Hash the canonical payload.** Serialise the payload with sorted keys and fixed separators before hashing, so pretty-printing or key order never breaks verification. A checksum detects corruption and truncation; it is not a security boundary.
- **Write atomically, never in place.** Write a temp file in the target directory, `flush()`, `os.fsync()`, close, then `os.replace()` — an atomic rename on the same filesystem. Clean up the temp on exception. A crash leaves either the old save or the new one, never a half-written file.
- **Verify before you trust.** On load check envelope fields, recompute the checksum over the stored payload, and only then migrate and use it. Catch JSON errors and checksum mismatches and treat them as a corrupt slot, not a crash.
- **Migrate forward only.** One function per step (`v1 → v2`, `v2 → v3`), chained until the current version. Keep a fixture of every historical version in tests, and never edit an old step: players' old saves still travel through it.
- **Refuse the future.** A save written by a newer build (`version > CURRENT_VERSION`) must be rejected with a clear message rather than partially loaded with silent data loss.
- **Keep a last known good copy.** Rotate two slots (A/B) or keep the previous file as a backup: if the newest fails the checksum, fall back to the older slot and tell the player what happened. Cloud saves keep server-side versions too.
- **Be honest about cheating.** A save on the player's device is under the player's control: checksums catch accidents, not cheats. Keep anything that matters economically (currency, purchases, leaderboards) authoritative on the server; encrypting or signing client saves only helps if the key never reaches the client.
- **Save small and off the hot path.** Write at checkpoints rather than every frame; for large worlds persist changed sections only; do disk I/O off the render thread and never block the game loop on it.
- **Keep private data out.** No passwords, tokens or unnecessary personal data in plain saves; store the minimum you need and honour deletion requests from cloud saves as well as local ones.

## Dependencies
Python 3.10+ and the standard library (`json`, `hashlib`, `os`, `tempfile`) for the example. No packages.

## Examples

What the envelopes look like: a legacy v1 save written by an old build, and the v2 envelope written after loading and saving it.

```text
legacy v1 (old build):
{"version": 1, "checksum": "<sha256 of the canonical payload>", "payload": {"player": "Ada", "gold": 120, "level": 3}}

current v2 (after load + save):
{"version": 2, "checksum": "<sha256 of the canonical payload>", "payload": {"checkpoint": "pier", "coins": 150, "level": 4, "player": "Ada"}}
```

The save system, `save_system.py`: canonical checksum, atomic write, integrity check before migration, forward-only v1 → v2 step and refusal of future versions.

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

What the script prints: the v1 save is migrated, a fresh save round-trips, a tampered payload is rejected, a future version is refused and no temp files remain.

```text
migrated: {'player': 'Ada', 'coins': 120, 'level': 3, 'checkpoint': 'start'}
roundtrip: {'checkpoint': 'pier', 'coins': 150, 'level': 4, 'player': 'Ada'}
tampered: save file checksum mismatch
future: save version 99 is newer than this build (2)
temp files left: 0
```

The rules worth keeping on the wall:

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

## Step-by-Step
1. Define the payload schema and set `version = 1` in an envelope from the first public build.
2. Implement `checksum` over the canonical payload and wrap every write in the envelope.
3. Implement `save` with a temp file in the target directory, flush, fsync and `os.replace`, cleaning the temp on failure.
4. Implement `load` in the order: parse JSON, check envelope fields, verify checksum, check version, migrate, return.
5. Add one migration function per version step and fixtures for every released version in the test suite.
6. Add slot rotation (A/B) or a backup copy and a recovery message when the newest slot is corrupt.
7. Keep authoritative economy data on the server; document what is client-side and why.
8. Test tampering, truncation, future versions, missing fields, a crash during save and a read-only directory.

## Validation
- `python save_system.py` exits 0 and prints the five lines above: the legacy v1 payload is migrated (`gold` → `coins`, `checkpoint: start`), the new save round-trips, tampering with `coins` yields `save file checksum mismatch`, version 99 yields `save version 99 is newer than this build (2)` and no `.tmp` files remain.
- `checksum` gives the same digest regardless of key order or whitespace, and a different digest when any value changes.
- `load` rejects missing envelope fields, truncated or non-JSON files and unknown older versions with a `ValueError`; a failed `save` leaves the previous file intact.
- The checksum protects against corruption only; the example makes no anti-cheat claim and stores nothing secret.

## Troubleshooting
- Saves are corrupt after a crash: the file was written in place; switch to temp file + fsync + `os.replace` in the same directory.
- A checksum fails after a legitimate update: the payload was serialised differently before hashing; always hash the canonical form, not the raw text.
- Old saves stop loading after a refactor: an old migration step was edited or removed; restore it and keep version fixtures in tests.
- The game freezes while saving: disk I/O runs on the main thread or every frame; save at checkpoints, only changed sections, off the render thread.
- A newer build's save is destroyed by an older build: reject `version > CURRENT_VERSION` before touching the payload and ask the player to update.
- Players edit their coins: expected — client saves are editable; move purchases, currency and rankings to server authority.
- The save folder is read-only or full: catch the I/O error, keep the previous slot untouched and show a clear message instead of crashing.

## Primary Sources
- [Python: os.replace](https://docs.python.org/3/library/os.html#os.replace) · [Python: tempfile](https://docs.python.org/3/library/tempfile.html) · [Python: hashlib](https://docs.python.org/3/library/hashlib.html) · [Python: json](https://docs.python.org/3/library/json.html)
- [RFC 8785: JSON Canonicalization Scheme](https://www.rfc-editor.org/rfc/rfc8785) · [SQLite: atomic commit](https://www.sqlite.org/atomiccommit.html) · [Microsoft GDK: gaming documentation](https://learn.microsoft.com/en-us/gaming/gdk/)
