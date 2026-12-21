"""Run the Intel HEX and S-record linter on the documented fixtures and on record-level edge cases."""

from __future__ import annotations

import re
import runpy
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/embedded/firmware-image-formats"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "hex": texts[0],
        "python": next(source for language, source in english if language == "python"),
        "hex_out": texts[1],
        "s19": texts[2],
        "ok_out": texts[3],
        "table": texts[4],
    }


def _ihex(rtype: int, address: int, data: bytes) -> str:
    body = bytes([len(data), (address >> 8) & 0xFF, address & 0xFF, rtype]) + data
    return ":" + (body + bytes([(-sum(body)) & 0xFF])).hex().upper()


def _srec(kind: int, address: int, data: bytes, width: int) -> str:
    body = address.to_bytes(width, "big") + data
    count = len(body) + 1
    checksum = (0xFF - ((count + sum(body)) & 0xFF)) & 0xFF
    return f"S{kind}" + (bytes([count]) + body + bytes([checksum])).hex().upper()


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "text", "text", "text", "text"]


def test_cli_flags_the_draft_and_passes_the_clean_files(tmp_path: Path) -> None:
    blocks = _blocks()
    (tmp_path / "hexlint.py").write_text(blocks["python"], encoding="utf-8")
    (tmp_path / "app.hex").write_text(blocks["hex"], encoding="utf-8")
    (tmp_path / "app.s19").write_text(blocks["s19"], encoding="utf-8")
    clean = [line for index, line in enumerate(blocks["hex"].splitlines(), 1) if index != 4]
    clean[clean.index(":040020002021222300")] = ":040020002021222356"
    (tmp_path / "app-clean.hex").write_text("\n".join(clean) + "\n", encoding="utf-8")

    def run(*names: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "hexlint.py", *names], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False
        )

    draft = run("app.hex")
    assert draft.returncode == 1 and draft.stderr == ""
    assert draft.stdout.strip() == blocks["hex_out"].strip()
    assert draft.stdout.strip().splitlines() == [
        "app.hex:4: overlap: 0x08000018-0x0800001f already covered by 0x08000010-0x0800001f (line 3)",
        "app.hex:7: checksum mismatch: expected 0x56, got 0x00",
    ]
    clean_run = run("app-clean.hex", "app.s19")
    assert clean_run.returncode == 0 and clean_run.stderr == ""
    assert clean_run.stdout.strip() == blocks["ok_out"].strip()
    assert clean_run.stdout.strip().splitlines() == [
        "app-clean.hex: OK (7 records, 2 regions, entry 0x08000101)",
        "app.s19: OK (6 records, 2 regions, entry 0x08000101)",
    ]


def test_record_parsers_and_error_messages(tmp_path: Path) -> None:
    script = tmp_path / "hexlint.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    parse_ihex, parse_srec, record_error = module["parse_ihex"], module["parse_srec"], module["RecordError"]
    check: Callable[[Path], tuple[list[str], int, list[tuple[int, int]], int | None]] = module["check"]

    line = _ihex(0, 0x0010, bytes(range(0x10, 0x20)))
    assert parse_ihex(line) == (0x0010, 0, bytes(range(0x10, 0x20)))
    with pytest.raises(record_error, match="checksum mismatch: expected 0x56, got 0x00"):
        parse_ihex(":040020002021222300")
    with pytest.raises(record_error, match="odd number of hex digits"):
        parse_ihex(":00000001F")
    with pytest.raises(record_error, match="non-hex characters"):
        parse_ihex(":0000000ZFF")
    with pytest.raises(record_error, match="byte count 5 does not match 16 data bytes"):
        parse_ihex(":05" + line[3:])
    with pytest.raises(record_error, match="unknown record type 06"):
        parse_ihex(_ihex(6, 0, b"\x00\x00"))
    with pytest.raises(record_error, match="too short"):
        parse_ihex(":00")

    s3 = _srec(3, 0x08000000, bytes(range(0x10)), 4)
    assert parse_srec(s3) == (3, 0x08000000, bytes(range(0x10)))
    assert parse_srec(_srec(0, 0, b"app v1", 2)) == (0, 0, b"app v1")
    assert parse_srec(_srec(5, 3, b"", 2)) == (5, 3, b"")
    assert parse_srec(_srec(1, 0x100, b"\xAA", 2)) == (1, 0x100, b"\xAA")
    bad = s3[:-2] + "00"
    with pytest.raises(record_error, match="checksum mismatch"):
        parse_srec(bad)
    with pytest.raises(record_error, match="malformed S-record header"):
        parse_srec("SX1508000000")
    with pytest.raises(record_error, match="too short for a 4-byte address"):
        parse_srec("S3030000FC")

    def run_text(name: str, *lines: str) -> tuple[list[str], int, list[tuple[int, int]], int | None]:
        path = tmp_path / name
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return check(path)

    eof = _ihex(1, 0, b"")
    ext = _ihex(4, 0, bytes([0x08, 0x00]))
    data = _ihex(0, 0, b"\x01\x02\x03\x04")
    findings, records, spans, entry = run_text("ok.hex", ext, data, eof)
    assert (findings, records, spans, entry) == ([], 3, [(0x08000000, 0x08000003)], None)

    findings, *_ = run_text("noeof.hex", ext, data)
    assert findings == ["noeof.hex: missing EOF record (type 01)"]
    findings, *_ = run_text("late.hex", ext, data, eof, data)
    assert findings == ["late.hex:4: data after EOF record"]
    findings, *_ = run_text("len.hex", ext, _ihex(5, 0, b"\x08\x00"), eof)
    assert findings == ["len.hex:2: record type 05 has the wrong data length (2)"]

    seg = _ihex(2, 0, bytes([0x10, 0x00]))
    findings, _, spans, _ = run_text("seg.hex", seg, _ihex(0, 0x0010, b"\xAA\xBB"), eof)
    assert findings == [] and spans == [(0x10010, 0x10011)]
    start = _ihex(3, 0, bytes([0x12, 0x34, 0x56, 0x78]))
    findings, _, _, entry = run_text("csip.hex", ext, start, eof)
    assert findings == [] and entry == 0x12340 + 0x5678

    findings, records, spans, entry = run_text("gap.hex", ext, _ihex(0, 0, b"\x00" * 4), _ihex(0, 4, b"\x01" * 4), _ihex(0, 0x10, b"\x02"), _ihex(5, 0, bytes.fromhex("08000101")), eof)
    assert findings == [] and records == 6 and spans == [(0x08000000, 0x08000007), (0x08000010, 0x08000010)] and entry == 0x08000101


def test_srec_records_counts_and_termination(tmp_path: Path) -> None:
    script = tmp_path / "hexlint.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    check: Callable[[Path], tuple[list[str], int, list[tuple[int, int]], int | None]] = module["check"]

    def run_text(name: str, *lines: str) -> tuple[list[str], int, list[tuple[int, int]], int | None]:
        path = tmp_path / name
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return check(path)

    header = _srec(0, 0, b"app v1", 2)
    first = _srec(3, 0x08000000, b"\x01" * 8, 4)
    second = _srec(3, 0x08000008, b"\x02" * 8, 4)
    counted = _srec(5, 2, b"", 2)
    stop = _srec(7, 0x08000001, b"", 4)

    assert run_text("ok.s19", header, first, second, counted, stop) == ([], 5, [(0x08000000, 0x0800000F)], 0x08000001)
    findings, _, _, _ = run_text("norec.s19", header, first, second)
    assert findings == ["norec.s19: missing termination record (S7, S8 or S9)"]
    findings, *_ = run_text("count.s19", header, first, second, _srec(5, 9, b"", 2), stop)
    assert findings == ["count.s19: S5/S6 record count 9 does not match 2 data records"]
    findings, *_ = run_text("after.s19", first, stop, second)
    assert findings == ["after.s19:3: record after the termination record"]
    findings, *_ = run_text("s4.s19", _srec(4, 0, b"\x00", 2), first, stop)
    assert findings == ["s4.s19:1: S4 record is reserved"]
    findings, *_ = run_text("datacount.s19", first, _srec(5, 1, b"\x01", 2), stop)
    assert findings == ["datacount.s19:2: S5 count record must not carry data"]
    findings, *_ = run_text("overlap.s19", first, _srec(3, 0x08000004, b"\x07" * 8, 4), stop)
    assert findings == ["overlap.s19:2: overlap: 0x08000004-0x0800000b already covered by 0x08000000-0x08000007 (line 1)"]
    findings, _, spans, entry = run_text("s1.s19", _srec(1, 0x0100, b"\xAA" * 4, 2), _srec(9, 0x0100, b"", 2))
    assert (findings, spans, entry) == ([], [(0x0100, 0x0103)], 0x0100)
    findings, _, spans, entry = run_text("s8.s19", _srec(2, 0x010000, b"\xBB" * 2, 3), _srec(8, 0x010000, b"", 3))
    assert (findings, spans, entry) == ([], [(0x010000, 0x010001)], 0x010000)

    (tmp_path / "empty.hex").write_text("\n\n", encoding="utf-8")
    assert check(tmp_path / "empty.hex")[0] == ["empty.hex: empty file"]
    (tmp_path / "notes.txt").write_text("hello world\n", encoding="utf-8")
    assert check(tmp_path / "notes.txt")[0] == [
        "notes.txt:1: unknown format: expected Intel HEX (':') or Motorola S-record ('S')"
    ]
    table = _blocks()["table"]
    for needle in ("two's complement", "one's complement", "type 04 base x 65536", "S7/S8/S9"):
        assert needle in table, needle
