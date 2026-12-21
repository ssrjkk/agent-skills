---
name: firmware-image-formats
description: "Check Intel HEX and Motorola S-record firmware images before flashing: record checksums, extended addressing, entry points, overlapping data, region maps and termination records with a zero-dependency linter."
category: embedded
tags: [embedded, firmware, intel-hex, s-record, flashing, bootloader, validation, tooling]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Firmware Image Formats

> A firmware image is a memory map written in ASCII. One bad checksum byte or a silent overlap between two merged images is all it takes to ship a board that does not boot.

## Quick Start
1. Export the image as Intel HEX (`.hex`, `.ihex`) or Motorola S-record (`.s19`, `.srec`, `.mot`); both are plain ASCII line formats carrying addresses, data bytes and checksums.
2. Run `python hexlint.py app.hex app.s19`; checksum errors, overlaps, malformed records, missing terminators and count mismatches print as `file:line: message` with exit code 1, clean files print `file: OK (records, regions, entry)`.
3. Fix the image build (merge, linker or conversion step), rerun, and flash only files that pass.

## When to Use
- Before flashing or releasing any firmware: bootloader images, combined bootloader + application images, OTA payloads and factory programming files.
- When a programmer reports a checksum error at a line, or a merged image behaves differently from the two images it was built from.
- When converting between Intel HEX, S-record and raw binary (`objcopy -I ihex -O srec ...`) and you need to confirm the bytes, regions and entry point survived.
- For embedded code and toolchain structure see `embedded/rust-embedded`; for publishing and signing the raw binary see `security/supply-chain`.

## Best Practices
- **Intel HEX record anatomy.** Each line is `:LLAAAATT[DD...]CC`: byte count, 16-bit address, record type, data bytes, checksum. Types: `00` data, `01` EOF (canonically `:00000001FF`), `02` extended segment address (base = value × 16), `03` start segment address (CS:IP), `04` extended linear address (base = value × 65536), `05` start linear address (EIP). The checksum is the two's complement of the sum of every byte from `LL` through the last data byte, so the sum of the whole record's bytes is 0 mod 256.
- **S-record anatomy.** Each line is `S<type><count><address><DD...>CC`: `count` is the number of bytes after the count field (address + data + checksum), and the checksum is the one's complement of the least significant byte of the sum of count, address and data bytes (sum ≡ 0xFF mod 256). `S0` header, `S1`/`S2`/`S3` data with 16/24/32-bit addresses, `S5`/`S6` data-record count, `S7`/`S8`/`S9` termination with the start address (32/24/16-bit), `S4` reserved.
- **Addresses versus offsets.** Intel HEX data records hold offsets relative to the most recent extended-address record, so changing the base affects only the records that follow it; S1/S2/S3 hold absolute addresses. Merge images with a tool that understands records, never by concatenating text files.
- **Overlaps are errors, not last-write-wins.** Two records covering the same byte usually mean two input images overlapped during a merge. A programmer may reject the file or silently program different bytes than intended; the linter reports both ranges and the line that wrote first.
- **The entry point is not data.** Type 03/05 records and S7/S8/S9 records set the start address (reset vector or instruction pointer); they carry no bytes and do not change the data regions. Confirm the entry in the `OK` line lands in your vector table or application, not in a gap left by the merge.
- **One terminator, nothing after it.** Intel HEX ends with one type 01 record, S-records with one S7/S8/S9; any record after the terminator is an error. An S5/S6 count record, when present, must equal the number of data records (S1/S2/S3 only, not the header or count record).
- **One bad line means regenerate.** Checksum failures are reported per line and the failed line is ignored; a single corrupt line usually comes from a truncated or hand-edited transfer. Regenerate the file from the build rather than guessing the checksum, unless you know exactly which byte changed.
- **"It flashed" proves nothing.** Programmers and bootloaders validate different subsets of the format. Lint every published image in CI, and after flashing read the device memory back and compare the raw bytes with the binary the image was built from.
- **Keep the raw binary as the source of truth.** Hex and S-record are transport encodings of a raw binary plus addresses. When two tools disagree, compare the raw binary and its hash, not the text lines.

## Dependencies
Python 3.10+ and the standard library (`pathlib`, `sys`) for the linter. Any toolchain that emits Intel HEX or S-record (`objcopy`, vendor IDEs, `srec_cat`) to produce and convert the images.

## Examples

A draft Intel HEX image, `app.hex`, for a microcontroller at flash base `0x08000000`: line 4 overlaps line 3, line 7 has a corrupted checksum (`00`) and the type 05 record sets the entry point to `0x08000101`.

```text
:020000040800F2
:10000000000102030405060708090A0B0C0D0E0F78
:10001000101112131415161718191A1B1C1D1E1F68
:08001800A0A1A2A3A4A5A6A7C4
:04004000DEADBEEF84
:0400000508000101ED
:040020002021222300
:00000001FF
```

The linter, `hexlint.py`: detects the format from the first line, validates every record's length and checksum, tracks overlaps and contiguous regions, and reads the entry point.

```python
from pathlib import Path
import sys

IHX_TYPES = {0, 1, 2, 3, 4, 5}
SREC_ADDRESS = {0: 2, 1: 2, 2: 3, 3: 4, 4: 0, 5: 2, 6: 3, 7: 4, 8: 3, 9: 2}


class RecordError(ValueError):
    """One malformed or corrupt record line."""


def parse_ihex(line: str) -> tuple[int, int, bytes]:
    """Decode one Intel HEX line into (address, record type, data), verifying length and checksum."""
    if len(line) < 11 or (len(line) - 1) % 2:
        raise RecordError("record is too short or has an odd number of hex digits")
    try:
        raw = bytes.fromhex(line[1:])
    except ValueError as error:
        raise RecordError("record contains non-hex characters") from error
    count, rtype = raw[0], raw[3]
    if len(raw) != count + 5:
        raise RecordError(f"byte count {count} does not match {len(raw) - 5} data bytes")
    if sum(raw) & 0xFF:
        raise RecordError(f"checksum mismatch: expected 0x{(-sum(raw[:-1])) & 0xFF:02x}, got 0x{raw[-1]:02x}")
    if rtype not in IHX_TYPES:
        raise RecordError(f"unknown record type {rtype:02x}")
    return (raw[1] << 8) | raw[2], rtype, raw[4:-1]


def parse_srec(line: str) -> tuple[int, int, bytes]:
    """Decode one Motorola S-record line into (record kind, address, data), verifying checksum."""
    if len(line) < 10 or (len(line) - 2) % 2 or line[1] not in "0123456789":
        raise RecordError("malformed S-record header or odd number of hex digits")
    kind = int(line[1])
    try:
        raw = bytes.fromhex(line[2:])
    except ValueError as error:
        raise RecordError("record contains non-hex characters") from error
    count = raw[0]
    if len(raw) != count + 1:
        raise RecordError(f"byte count {count} does not match {len(raw) - 1} bytes")
    if (sum(raw) & 0xFF) != 0xFF:
        raise RecordError(f"checksum mismatch: expected 0x{(0xFF - sum(raw[:-1])) & 0xFF:02x}, got 0x{raw[-1]:02x}")
    width = SREC_ADDRESS[kind]
    if len(raw) < width + 2:
        raise RecordError(f"S{kind} record is too short for a {width}-byte address")
    return kind, int.from_bytes(raw[1:1 + width], "big"), raw[1 + width:-1]


def add_data(start: int, data: bytes, line: int, spans: list[tuple[int, int, int]]) -> str | None:
    """Remember a written byte range; return an overlap message when it intersects an earlier one."""
    end = start + len(data) - 1
    for first, last, seen in spans:
        if start <= last and first <= end:
            return f"overlap: 0x{start:08x}-0x{end:08x} already covered by 0x{first:08x}-0x{last:08x} (line {seen})"
    spans.append((start, end, line))
    return None


def regions(spans: list[tuple[int, int, int]]) -> list[tuple[int, int]]:
    """Merge written ranges into contiguous regions, lowest address first."""
    merged: list[tuple[int, int]] = []
    for start, end in sorted((first, last) for first, last, _ in spans):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def check_ihex(name: str, lines: list[str]) -> tuple[list[str], int, list[tuple[int, int]], int | None]:
    findings: list[str] = []
    spans: list[tuple[int, int, int]] = []
    base, entry, eof, records = 0, None, False, 0
    for number, line in enumerate(lines, 1):
        if eof:
            findings.append(f"{name}:{number}: data after EOF record")
            continue
        try:
            address, rtype, data = parse_ihex(line)
        except RecordError as error:
            findings.append(f"{name}:{number}: {error}")
            continue
        records += 1
        if rtype == 0:
            if data:
                problem = add_data(base + address, data, number, spans)
                if problem:
                    findings.append(f"{name}:{number}: {problem}")
        elif rtype == 1:
            eof = True
        elif rtype == 2 and len(data) == 2:
            base = int.from_bytes(data, "big") << 4
        elif rtype == 3 and len(data) == 4:
            entry = (int.from_bytes(data[:2], "big") << 4) + int.from_bytes(data[2:], "big")
        elif rtype == 4 and len(data) == 2:
            base = int.from_bytes(data, "big") << 16
        elif rtype == 5 and len(data) == 4:
            entry = int.from_bytes(data, "big")
        else:
            findings.append(f"{name}:{number}: record type {rtype:02x} has the wrong data length ({len(data)})")
    if not eof:
        findings.append(f"{name}: missing EOF record (type 01)")
    return findings, records, regions(spans), entry


def check_srec(name: str, lines: list[str]) -> tuple[list[str], int, list[tuple[int, int]], int | None]:
    findings: list[str] = []
    spans: list[tuple[int, int, int]] = []
    entry, ended, declared, data_records, records = None, False, None, 0, 0
    for number, line in enumerate(lines, 1):
        if ended:
            findings.append(f"{name}:{number}: record after the termination record")
            continue
        try:
            kind, address, data = parse_srec(line)
        except RecordError as error:
            findings.append(f"{name}:{number}: {error}")
            continue
        records += 1
        if kind in (1, 2, 3):
            data_records += 1
            if data:
                problem = add_data(address, data, number, spans)
                if problem:
                    findings.append(f"{name}:{number}: {problem}")
        elif kind == 0:
            pass  # header: module name, version, date
        elif kind in (5, 6):
            if data:
                findings.append(f"{name}:{number}: S{kind} count record must not carry data")
            declared = address
        elif kind in (7, 8, 9):
            if data:
                findings.append(f"{name}:{number}: S{kind} termination record must not carry data")
            entry, ended = address, True
        elif kind == 4:
            findings.append(f"{name}:{number}: S4 record is reserved")
    if not ended:
        findings.append(f"{name}: missing termination record (S7, S8 or S9)")
    if declared is not None and declared != data_records:
        findings.append(f"{name}: S5/S6 record count {declared} does not match {data_records} data records")
    return findings, records, regions(spans), entry


def check(path: Path) -> tuple[list[str], int, list[tuple[int, int]], int | None]:
    name = path.name
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        return [f"{name}: empty file"], 0, [], None
    if lines[0].startswith(":"):
        return check_ihex(name, lines)
    if lines[0].startswith("S"):
        return check_srec(name, lines)
    return [f"{name}:1: unknown format: expected Intel HEX (':') or Motorola S-record ('S')"], 0, [], None


if __name__ == "__main__":
    output: list[str] = []
    failed = False
    for argument in sys.argv[1:]:
        path = Path(argument)
        problems, records, spans, entry = check(path)
        if problems:
            failed = True
            output.extend(problems)
        else:
            point = f"0x{entry:08x}" if entry is not None else "none"
            output.append(f"{path.name}: OK ({records} records, {len(spans)} regions, entry {point})")
    print("\n".join(output))
    raise SystemExit(1 if failed else 0)
```

What `python hexlint.py app.hex` prints: the overlap comes first, then the corrupted checksum, exit code 1.

```text
app.hex:4: overlap: 0x08000018-0x0800001f already covered by 0x08000010-0x0800001f (line 3)
app.hex:7: checksum mismatch: expected 0x56, got 0x00
```

A clean S-record build of the same layout, `app.s19`: an S0 header, three S3 records with 32-bit addresses, an S5 count record (3 data records) and an S7 termination with the entry point.

```text
S0090000617070207631EE
S31508000000000102030405060708090A0B0C0D0E0F6A
S31508000010101112131415161718191A1B1C1D1E1F5A
S30908000040DEADBEEF76
S5030003F9
S70508000101F0
```

Running `python hexlint.py app-clean.hex app.s19` — the repaired Intel HEX (overlap record removed, checksum restored) and the S-record file pass with the same two regions and entry point:

```text
app-clean.hex: OK (7 records, 2 regions, entry 0x08000101)
app.s19: OK (6 records, 2 regions, entry 0x08000101)
```

Both formats side by side:

```text
format     line shape                         checksum rule                           terminator and entry
Intel HEX  :LLAAAATT[DD...]CC                 two's complement: sum of bytes = 0      type 01 EOF; type 03 CS:IP or 05 EIP
S-record   S<type><count><address><DD...>CC   one's complement: sum of bytes = 0xFF   S7/S8/S9 with start address; S5/S6 count
addressing type 02 base x 16, type 04 base x 65536 (offsets);  S1/S2/S3 absolute 16/24/32-bit addresses
```

## Step-by-Step
1. Build the image and keep the raw binary and the Intel HEX / S-record output produced from the same build step.
2. Run `python hexlint.py` on every image you publish, inside CI, and fail the build on exit code 1.
3. Fix the cause, not the text: regenerate corrupted files from the build, resolve memory-map overlaps in the linker script or merge tool, correct the entry point in the build configuration.
4. Convert between Intel HEX, S-record and binary with a record-aware converter (`objcopy`, `srec_cat`, vendor tool) and rerun the linter; regions, byte count and entry point must agree across formats.
5. Flash the device, read the programmed memory back and compare it with the raw binary.
6. Archive the exact image file, raw binary and their hashes with the release (see `security/supply-chain`).

## Validation
- `python hexlint.py app.hex` exits 1 and prints the two documented lines: the overlap at line 4 (`0x08000018-0x0800001f` already covered by `0x08000010-0x0800001f`, line 3) and the checksum mismatch at line 7 (`expected 0x56, got 0x00`).
- After removing the overlapping record and restoring the checksum, `app-clean.hex` prints `app-clean.hex: OK (7 records, 2 regions, entry 0x08000101)`; `app.s19` prints `app.s19: OK (6 records, 2 regions, entry 0x08000101)`.
- File-level findings covered: missing EOF or termination record, records after the terminator, S5/S6 count mismatch, reserved S4, wrong data length for a record type, bad byte count, non-hex characters, odd digit counts, unknown format and an empty file.
- Addressing: type 04 shifts the base by 65536 and type 02 by 16 for following records only; contiguous records merge into one region while gaps stay separate; `app.s19` with a wrong S5 count is rejected.

## Troubleshooting
- The programmer rejects the image at a line: compare that line with the linter's `expected 0x..` value; regenerate the file from the build instead of editing digits unless you know which byte changed.
- The device boots to the wrong address after merging: the type 05 or S7 entry record still points at the bootloader or an old application; check the `entry` value in the `OK` line and fix the merge order or script.
- A merge silently overwrites bytes: two images share a memory range; give them disjoint linker regions or strip the duplicate vector table, and let the linter name both ranges.
- Addresses are off by a factor of 16: a type 02 segment record and a type 04 linear record were mixed or placed in the wrong order; the base applies only to following records.
- A tool rejects a valid S-record file over S0 or S5 records: some programmers do not expect the header or count; regenerate with the tool's options and lint the result again.
- S5 count mismatch after adding records: the count record was not regenerated; it must equal the number of S1/S2/S3 records only.
- A "valid" image produces a checksum error on the device: the error is in a data byte or in the conversion, and both files share the same text; compare the raw binary hash before and after conversion.

## Primary Sources
- [Wikipedia: Intel HEX](https://en.wikipedia.org/wiki/Intel_HEX) · [Wikipedia: SREC (file format)](https://en.wikipedia.org/wiki/SREC_%28file_format%29)
- [GNU Binutils: objcopy](https://sourceware.org/binutils/docs/binutils/objcopy.html) · [Debian manpage: srec_cat(1)](https://manpages.debian.org/srecord/srec_cat.1.en.html)
