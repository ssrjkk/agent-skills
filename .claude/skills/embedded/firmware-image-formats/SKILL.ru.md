---
name: firmware-image-formats
description: "Проверяйте образы прошивки Intel HEX и Motorola S-record до прошивки: контрольные суммы записей, расширенная адресация, точки входа, перекрытия данных, карта регионов и терминаторы с линтером без зависимостей."
category: embedded
tags: [embedded, firmware, intel-hex, s-record, flashing, bootloader, validation, tooling]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: firmware-image-formats
author: ssrjkk
---

# Форматы образов прошивки

> Образ прошивки — это карта памяти, записанная в ASCII. Достаточно одного испорченного байта контрольной суммы или молчаливого перекрытия двух объединённых образов, чтобы отгрузить плату, которая не загрузится.

## Быстрый старт
1. Экспортируйте образ в Intel HEX (`.hex`, `.ihex`) или Motorola S-record (`.s19`, `.srec`, `.mot`); оба формата — обычный ASCII, построчно несущий адреса, байты данных и контрольные суммы.
2. Запустите `python hexlint.py app.hex app.s19`; ошибки контрольных сумм, перекрытия, битые записи, отсутствующие терминаторы и несовпадения счётчиков печатаются как `file:line: message` с кодом выхода 1, чистые файлы — `file: OK (records, regions, entry)`.
3. Почините сборку образа (шаг объединения, линкер или конвертацию), повторите проверку и прошивайте только прошедшие файлы.

## Когда использовать
- Перед прошивкой или релизом любой прошивки: образы загрузчика, объединённые образы загрузчик + приложение, OTA-payload и файлы заводского программирования.
- Когда программатор сообщает об ошибке контрольной суммы на строке или объединённый образ ведёт себя не так, как два исходных.
- Когда конвертируете Intel HEX, S-record и сырой бинарник (`objcopy -I ihex -O srec ...`) и нужно убедиться, что байты, регионы и точка входа сохранились.
- Для встроенного кода и структуры тулчейна смотрите `embedded/rust-embedded`; для публикации и подписи сырого бинарника — `security/supply-chain`.

## Лучшие практики
- **Анатомия записи Intel HEX.** Каждая строка — `:LLAAAATT[DD...]CC`: число байт, 16-битный адрес, тип записи, байты данных, контрольная сумма. Типы: `00` данные, `01` EOF (канонически `:00000001FF`), `02` расширенный сегментный адрес (база = значение × 16), `03` стартовый сегментный адрес (CS:IP), `04` расширенный линейный адрес (база = значение × 65536), `05` стартовый линейный адрес (EIP). Контрольная сумма — дополнение до двух суммы всех байтов от `LL` до последнего байта данных, поэтому сумма байтов всей записи равна 0 по модулю 256.
- **Анатомия S-record.** Каждая строка — `S<type><count><address><DD...>CC`: `count` — число байт после поля счётчика (адрес + данные + контрольная сумма), а контрольная сумма — обратное дополнение младшего байта суммы байтов счётчика, адреса и данных (сумма ≡ 0xFF по модулю 256). `S0` заголовок, `S1`/`S2`/`S3` данные с 16/24/32-битным адресом, `S5`/`S6` счётчик записей данных, `S7`/`S8`/`S9` терминатор со стартовым адресом (32/24/16 бит), `S4` зарезервирован.
- **Адреса против смещений.** Записи данных Intel HEX хранят смещения относительно последней записи расширенного адреса, поэтому смена базы влияет только на следующие за ней записи; S1/S2/S3 хранят абсолютные адреса. Объединяйте образы инструментом, понимающим записи, а не склейкой текстовых файлов.
- **Перекрытия — ошибка, а не «последний перезапишет».** Две записи на одном байте обычно означают, что два исходных образа перекрылись при объединении. Программатор может отклонить файл или молча записать не те байты, что вы ожидали; линтер сообщает оба диапазона и строку, записавшую первой.
- **Точка входа — не данные.** Записи типа 03/05 и S7/S8/S9 задают стартовый адрес (вектор сброса или указатель инструкции); они не несут байтов и не меняют регионы данных. Убедитесь, что `entry` в строке `OK` попадает в вашу таблицу векторов или приложение, а не в разрыв, оставшийся после объединения.
- **Один терминатор, после него — ничего.** Intel HEX заканчивается одной записью типа 01, S-record — одним S7/S8/S9; любая запись после терминатора — ошибка. Запись-счётчик S5/S6, если она есть, должна равняться числу записей данных (только S1/S2/S3, без заголовка и счётчика).
- **Одна плохая строка — повод пересобрать.** Ошибки контрольных сумм сообщаются построчно, и сбойная строка игнорируется; единственная битая строка обычно приходит из оборванной или правленой вручную передачи. Пересоберите файл из сборки, а не угадывайте контрольную сумму, если только вы не знаете точно, какой байт изменился.
- **«Прошилось» ничего не доказывает.** Программаторы и загрузчики проверяют разные подмножества формата. Линтуйте каждый публикуемый образ в CI, а после прошивки читайте память устройства обратно и сравнивайте сырые байты с бинарником, из которого собран образ.
- **Сырой бинарник — источник правды.** Hex и S-record — транспортные кодировки сырого бинарника плюс адреса. Когда два инструмента расходятся, сравнивайте сырой бинарник и его хеш, а не текстовые строки.

## Зависимости
Python 3.10+ и стандартная библиотека (`pathlib`, `sys`) для линтера. Любой тулчейн, выдающий Intel HEX или S-record (`objcopy`, вендорские IDE, `srec_cat`), чтобы получать и конвертировать образы.

## Примеры

Черновик образа Intel HEX `app.hex` для микроконтроллера с флеш-базой `0x08000000`: строка 4 перекрывает строку 3, в строке 7 испорчена контрольная сумма (`00`), а запись типа 05 задаёт точку входа `0x08000101`.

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

Линтер `hexlint.py`: определяет формат по первой строке, проверяет длину и контрольную сумму каждой записи, отслеживает перекрытия и непрерывные регионы и читает точку входа.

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

Что печатает `python hexlint.py app.hex`: сначала перекрытие, затем испорченная контрольная сумма, код выхода 1.

```text
app.hex:4: overlap: 0x08000018-0x0800001f already covered by 0x08000010-0x0800001f (line 3)
app.hex:7: checksum mismatch: expected 0x56, got 0x00
```

Чистая сборка S-record с той же раскладкой, `app.s19`: заголовок S0, три записи S3 с 32-битными адресами, запись-счётчик S5 (3 записи данных) и терминатор S7 с точкой входа.

```text
S0090000617070207631EE
S31508000000000102030405060708090A0B0C0D0E0F6A
S31508000010101112131415161718191A1B1C1D1E1F5A
S30908000040DEADBEEF76
S5030003F9
S70508000101F0
```

Запуск `python hexlint.py app-clean.hex app.s19` — исправленный Intel HEX (запись с перекрытием удалена, контрольная сумма восстановлена) и файл S-record проходят с теми же двумя регионами и точкой входа:

```text
app-clean.hex: OK (7 records, 2 regions, entry 0x08000101)
app.s19: OK (6 records, 2 regions, entry 0x08000101)
```

Оба формата рядом:

```text
format     line shape                         checksum rule                           terminator and entry
Intel HEX  :LLAAAATT[DD...]CC                 two's complement: sum of bytes = 0      type 01 EOF; type 03 CS:IP or 05 EIP
S-record   S<type><count><address><DD...>CC   one's complement: sum of bytes = 0xFF   S7/S8/S9 with start address; S5/S6 count
addressing type 02 base x 16, type 04 base x 65536 (offsets);  S1/S2/S3 absolute 16/24/32-bit addresses
```

## По шагам
1. Соберите образ и сохраните сырой бинарник и выход Intel HEX / S-record, полученные на одном шаге сборки.
2. Запускайте `python hexlint.py` для каждого публикуемого образа в CI и валите сборку при коде выхода 1.
3. Исправляйте причину, а не текст: пересоберите испорченные файлы из сборки, уберите перекрытия карты памяти в линкер-скрипте или инструменте объединения, поправьте точку входа в конфигурации сборки.
4. Конвертируйте Intel HEX, S-record и бинарник осознанным к записям конвертером (`objcopy`, `srec_cat`, вендорский инструмент) и повторите линт; регионы, число байт и точка входа должны совпадать между форматами.
5. Прошейте устройство, прочитайте память обратно и сравните с сырым бинарником.
6. Архивируйте сам файл образа, сырой бинарник и их хеши вместе с релизом (см. `security/supply-chain`).

## Валидация
- `python hexlint.py app.hex` завершается с кодом 1 и печатает две задокументированные строки: перекрытие в строке 4 (`0x08000018-0x0800001f` уже покрыт `0x08000010-0x0800001f`, строка 3) и несовпадение контрольной суммы в строке 7 (`expected 0x56, got 0x00`).
- После удаления перекрывающей записи и восстановления контрольной суммы `app-clean.hex` печатает `app-clean.hex: OK (7 records, 2 regions, entry 0x08000101)`; `app.s19` печатает `app.s19: OK (6 records, 2 regions, entry 0x08000101)`.
- Покрытые находки уровня файла: отсутствие EOF или терминатора, записи после терминатора, несовпадение счётчика S5/S6, зарезервированная S4, неверная длина данных для типа записи, неверный счётчик байт, не-hex символы, нечётное число цифр, неизвестный формат и пустой файл.
- Адресация: тип 04 сдвигает базу на 65536, тип 02 — на 16, и только для следующих записей; непрерывные записи сливаются в один регион, разрывы остаются отдельными; `app.s19` с неверным счётчиком S5 отклоняется.

## Решение проблем
- Программатор отклоняет образ на строке: сравните эту строку с `expected 0x..` линтера; пересоберите файл из сборки, а не правьте цифры, если только не знаете точно, какой байт изменился.
- Устройство после объединения стартует не по тому адресу: запись типа 05 или S7 всё ещё указывает на загрузчик или старое приложение; проверьте `entry` в строке `OK` и поправьте порядок или скрипт объединения.
- Объединение молча перезаписывает байты: два образа делят диапазон памяти; дайте им непересекающиеся области линкера или уберите дублирующую таблицу векторов, а линтер назовёт оба диапазона.
- Адреса отличаются в 16 раз: перепутаны или неверно упорядочены сегментная запись типа 02 и линейная типа 04; база действует только на следующие записи.
- Инструмент отклоняет валидный S-record из-за S0 или S5: некоторые программаторы не ждут заголовок или счётчик; пересоберите с нужными опциями и проверьте результат линтером снова.
- Несовпадение счётчика S5 после добавления записей: запись-счётчик не пересчитана; она должна равняться числу только S1/S2/S3.
- «Валидный» образ даёт ошибку контрольной суммы на устройстве: ошибка в байте данных или в конвертации, и оба файла несут один и тот же текст; сравните хеш сырого бинарника до и после конвертации.

## Первоисточники
- [Wikipedia: Intel HEX](https://en.wikipedia.org/wiki/Intel_HEX) · [Wikipedia: SREC (file format)](https://en.wikipedia.org/wiki/SREC_%28file_format%29)
- [GNU Binutils: objcopy](https://sourceware.org/binutils/docs/binutils/objcopy.html) · [Debian manpage: srec_cat(1)](https://manpages.debian.org/srecord/srec_cat.1.en.html)
