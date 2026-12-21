---
name: caption-qc
description: "Проверяйте SRT-субтитры до публикации: нумерацию реплик, синтаксис таймкодов, перекрытия, минимальную и максимальную длительность, строки по 42 символа, лимит в две строки и скорость чтения 20 cps с линтером без зависимостей."
category: media
tags: [captions, subtitles, srt, accessibility, qc, video, reading-speed, media]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: caption-qc
author: ssrjkk
---

# Контроль качества субтитров

> Субтитры читают в реальном времени и один раз. Если строка слишком длинная, висит слишком мало или исчезает раньше, чем взгляд до неё дошёл, зритель её пропускает — и перемотки для первого впечатления нет.

## Быстрый старт
1. Напишите или экспортируйте субтитры в SubRip (`.srt`): номер реплики, `HH:MM:SS,mmm --> HH:MM:SS,mmm`, строки текста, пустая строка между репликами.
2. Запустите `python captions-lint.py captions.srt`; код выхода 1 перечисляет находки в виде `cue N: rule: detail`, код 0 печатает `Captions OK (N cues)`.
3. Исправьте переносы и таймкоды в исходнике, повторяйте до чистого результата, затем вручную просмотрите видео на обычной скорости: синхронизация, имена, смена говорящих и описания звуков.

## Когда использовать
- Перед публикацией любого видео на платформе, в курсе, архиве вебинаров или на странице продукта, который принимает SRT или VTT.
- Когда пришли автосгенерированные субтитры и нужно понять, насколько они далеки от читаемых стандартов до редактирования.
- При локализации: запускайте тот же линтер для каждой языковой дорожки со своими лимитами (детские программы, ширина CJK, конвенции дубляжа).
- Субтитры для заранее записанного видео — требование доступности, а не украшение: критерий WCAG 2.2 1.2.2 требует субтитры для записанного аудиосодержания в синхронизированных медиа; для веб-слоя смотрите `qa/accessibility-audit`, для спецификаций движения — `media/cinetic-studio`.

## Лучшие практики
- **Субтитры — не стенограмма.** Одна мысль на реплику, переносы на границах фраз, текст синхронизирован с речью, которую он передаёт. Не оставляйте артикль, предлог или вспомогательный глагол в одиночестве на строке; избегайте разрыва между прилагательным и существительным.
- **Значения по умолчанию следуют стилю Netflix для английского (США, взрослые).** До 42 символов в строке, не более 2 строк на реплику, до 20 символов в секунду (17 cps для детских программ), минимум 5/6 с (около 833 мс) и максимум 7 с на реплику. Этот линтер по умолчанию берёт 1000 мс как консервативный минимум и предполагает, что лимиты настраиваются под язык и платформу.
- **Считайте символы в секунду вместе с пробелами и пунктуацией.** Скорость чтения — все символы реплики, делённые на её длительность в секундах; 44 символа при 20 cps требуют 2,2 с. Если речь быстрее, сокращайте филлеры («ну», «как бы», «в общем»), делите реплику или растягивайте её в паузу — не поднимайте лимит молча.
- **Детали формата SRT.** Миллисекунды через запятую (`00:00:01,000`), часы всегда две цифры, минуты и секунды 00–59, пустая строка между репликами, кодировка UTF-8 (BOM допускается), реплики по возрастанию времени и сквозная нумерация с 1. Одна реплика должна заканчиваться до начала следующей; между соседними однострочными репликами оставляйте зазор хотя бы в пару кадров.
- **У длительности есть оба предела.** Короче ~5/6 с глаз не успевает заметить новую реплику; дольше 7 с статичная реплика отрывается от речи и её пора делить или переставлять. Скорость чтения двухстрочной реплики должна быть комфортной на всём её времени на экране.
- **Переводите для чтения, а не зеркально.** Перевод субтитров сокращают: Netflix рекомендует более короткие переведённые сегменты и целевую скорость чтения в тех же лимитах; никогда не переносите тайминги исходного языка на перевод без повторной сегментации.
- **Значимые звуки и смена говорящих.** Подписывайте в скобках неречевые звуки, несущие смысл (`[хлопает дверь]`, `[звонит телефон]`), помечайте говорящего, когда по картинке это не очевидно («АДА:»), и держите единое написание имён и чисел.
- **Платформы и языки различаются.** Телетекст BBC допускает 37 символов в строке и рекомендует 160–180 слов в минуту (0,33–0,375 с на слово); для видео 16:9 рекомендуются две строки, для вертикального 9:16 — до трёх. Символы CJK примерно вдвое шире латиницы, поэтому для таких дорожек снижайте лимит символов (и считайте ширину, а не кодовые точки).
- **Сначала отдельный файл, потом вшивание.** Проверьте SRT до импорта куда-либо; оставляйте субтитры переключаемой дорожкой, где плеер это позволяет, чтобы пользователь мог изменить размер, стиль или отключить их. Автоматический линтер — лишь нижняя планка, ручной просмотр обязателен.

## Зависимости
Python 3.10+ и только стандартная библиотека (`re`, `pathlib`). Без пакетов и сети.

## Примеры

Черновик субтитров `captions-slow.srt`: реплика 1 — строка из 86 символов на 1,5 с, реплика 2 начинается до конца реплики 1, реплика 3 длится 0,5 с, реплика 6 ломает нумерацию и содержит три строки, а реплика 5 прыгает назад.

```srt
1
00:00:01,000 --> 00:00:02,500
Today we look at how the tide gauge station records the water level every ten minutes.

2
00:00:02,000 --> 00:00:05,000
The station sits on the north pier.

3
00:00:05,100 --> 00:00:05,600
Flagged.

6
00:00:06,500 --> 00:00:09,000
The chart keeps
the flagged hour
visible.

5
00:00:09,000 --> 00:00:12,000
Readings arrive every ten minutes.
```

Линтер `captions-lint.py`: разбирает блоки, сообщает о каждой проблеме с номером реплики и именем правила и завершается с кодом 1, если что-то найдено.

```python
from pathlib import Path
import re
import sys

TIME = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})$")
MAX_LINE = 42
MAX_LINES = 2
MAX_CPS = 20.0
MIN_DURATION_MS = 1000
MAX_DURATION_MS = 7000


def ms(h: str, m: str, s: str, milli: str) -> int:
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(milli)


def stamp(total: int) -> str:
    return f"{total // 3600000:02d}:{total // 60000 % 60:02d}:{total // 1000 % 60:02d},{total % 1000:03d}"


def lint(srt: str) -> list[str]:
    srt = srt.lstrip("\ufeff")
    if not srt.strip():
        return ["file: empty: no cues found"]
    problems: list[str] = []
    expected, previous_end = 1, None
    for block in re.split(r"\n\s*\n", srt.strip()):
        lines = block.splitlines()
        number, timing, text_lines = lines[0].strip(), (lines[1].strip() if len(lines) > 1 else ""), lines[2:]
        if not number.isdigit():
            problems.append(f"block {expected}: malformed: expected a cue number, got {number!r}")
            continue
        match = TIME.match(timing)
        if match is None:
            problems.append(f"cue {number}: timing: expected HH:MM:SS,mmm --> HH:MM:SS,mmm, got {timing!r}")
            expected = int(number) + 1
            continue
        fields = [int(value) for value in match.groups()]
        if fields[1] > 59 or fields[2] > 59 or fields[5] > 59 or fields[6] > 59:
            problems.append(f"cue {number}: timing: minutes and seconds must be 00-59, got {timing!r}")
            expected = int(number) + 1
            continue
        if int(number) != expected:
            problems.append(f"cue {number}: numbering: expected {expected}, got {number}")
        start, end = ms(*match.groups()[:4]), ms(*match.groups()[4:])
        if end <= start:
            problems.append(f"cue {number}: timing: end {stamp(end)} is not after start {stamp(start)}")
        elif end - start < MIN_DURATION_MS:
            problems.append(f"cue {number}: duration: {end - start} ms is shorter than {MIN_DURATION_MS} ms")
        elif end - start > MAX_DURATION_MS:
            problems.append(f"cue {number}: duration: {end - start} ms is longer than {MAX_DURATION_MS} ms")
        if previous_end is not None and start < previous_end:
            problems.append(f"cue {number}: overlap: starts at {stamp(start)} before the previous cue ends at {stamp(previous_end)}")
        if not any(line.strip() for line in text_lines):
            problems.append(f"cue {number}: empty: cue has no text")
        if len(text_lines) > MAX_LINES:
            problems.append(f"cue {number}: max-lines: {len(text_lines)} lines, at most {MAX_LINES}")
        for index, line in enumerate(text_lines, 1):
            if len(line) > MAX_LINE:
                problems.append(f"cue {number}: line-length: line {index} has {len(line)} characters, at most {MAX_LINE}")
        chars = sum(len(line) for line in text_lines)
        if end > start and chars:
            cps = chars / ((end - start) / 1000)
            if cps > MAX_CPS:
                problems.append(f"cue {number}: reading-speed: {cps:.1f} cps > {MAX_CPS:.0f}")
        previous_end = end if previous_end is None else max(previous_end, end)
        expected = int(number) + 1
    return problems


if __name__ == "__main__":
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    problems = lint(text)
    cues = len(re.findall(r"(?m)^\d+\n\d{2}:\d{2}:\d{2},\d{3} --> ", text))
    label = "cue" if cues == 1 else "cues"
    print("\n".join(problems) if problems else f"Captions OK ({cues} {label})")
    raise SystemExit(1 if problems else 0)
```

Что печатает `python captions-lint.py captions-slow.srt` — семь находок, код выхода 1:

```text
cue 1: line-length: line 1 has 86 characters, at most 42
cue 1: reading-speed: 57.3 cps > 20
cue 2: overlap: starts at 00:00:02,000 before the previous cue ends at 00:00:02,500
cue 3: duration: 500 ms is shorter than 1000 ms
cue 6: numbering: expected 4, got 6
cue 6: max-lines: 3 lines, at most 2
cue 5: numbering: expected 7, got 5
```

Исправленный файл `captions-fixed.srt`: реплика 1 разделена на две строки и держится 4,5 с, реплики 2–5 переставлены по времени и перенумерованы с зазорами, а реплика 4 укладывается в две строки.

```srt
1
00:00:01,000 --> 00:00:05,500
Today we look at how the tide gauge
records the water level every ten minutes.

2
00:00:05,600 --> 00:00:08,600
The station sits on the north pier.

3
00:00:08,700 --> 00:00:10,200
Flagged.

4
00:00:10,300 --> 00:00:14,000
The chart keeps the flagged hour
visible.

5
00:00:14,100 --> 00:00:17,000
Readings arrive every ten minutes.
```

Запуск `python captions-lint.py captions-fixed.srt` теперь завершается с кодом 0 и печатает `Captions OK (5 cues)`; правила, стоящие за каждой находкой:

```text
rule           default              triggers when                            fix
numbering      starts at 1, +1      cue number differs from expected         renumber sequentially on save
timing         HH:MM:SS,mmm --> ... pattern mismatch, or minutes/s > 59      fix the timestamp; SRT uses a comma
duration       1,000 - 7,000 ms     shorter or longer than the range         re-time the cue (Netflix: 5/6 s to 7 s)
overlap        none                 cue starts before the previous ends      trim the earlier end or move the start
empty          at least one line    no non-blank text line                   add the text or delete the cue
max-lines      2                    more than two text lines                 split into two cues or merge lines
line-length    42 characters        a text line longer than the limit        break at a phrase boundary or shorten
reading-speed  20.0 cps             characters / duration > limit            shorten the text, split or extend the cue
```

## По шагам
1. Экспортируйте или напишите SRT в UTF-8; сначала исправьте структурные находки (нумерация, синтаксис таймкодов, перекрытия, длительность), потому что сдвиг таймингов меняет всё остальное.
2. Перезапустите линтер и исправьте скорость чтения и длину строк: делите длинную реплику на границе фразы, убирайте филлеры, используйте запас в соседней реплике, затем снова проверяйте CPS и перекрытия.
3. Прочитайте субтитры вместе со звуком на обычной скорости: имена, числа, смена говорящих, описания звуков в скобках и переносы, уважающие границы фраз.
4. Повторите линт со своими лимитами для каждой переведённой дорожки (17 cps для детского контента, более узкие лимиты для CJK).
5. Импортируйте файл в настоящий плеер или на платформу, пролистайте несколько реплик, проверьте отображение шрифта и кодировки и публикуйте с субтитрами как переключаемой дорожкой.

## Валидация
- `python captions-lint.py captions-slow.srt` завершается с кодом 1 и печатает семь задокументированных строк по порядку: line-length и reading-speed для реплики 1, overlap для реплики 2, duration для реплики 3, numbering и max-lines для реплики 6, numbering для реплики 5.
- `python captions-lint.py captions-fixed.srt` завершается с кодом 0 и печатает `Captions OK (5 cues)`; одна чистая реплика печатает `Captions OK (1 cue)`.
- `lint("")` возвращает `["file: empty: no cues found"]`; UTF-8 BOM в начале файла игнорируется; `00:00:99,000` помечается как `timing: minutes and seconds must be 00-59`; блок, первая строка которого не число, помечается как `block N: malformed`; реплика без текста — как `empty`.
- Скорость чтения — все символы, делённые на секунды: реплика 1 черновика — 86 символов за 1,5 с = 57,3 cps; реплика дольше 7000 мс помечается как `duration: ... longer than 7000 ms`.
- Линтер проверяет только текстовый файл; синхронизацию с видео, качество перевода, подписи говорящих и отображение шрифтов в целевом плеере нужно проверять просмотром.

## Решение проблем
- Соседние реплики помечаются как overlap: следующая начинается в ту же миллисекунду, что заканчивается предыдущая, или раньше; сдвиньте конец предыдущей на кадр (около 42 мс при 24 fps) или начало следующей, не оставляйте их встык.
- Почти все реплики превышают скорость чтения: речь слишком быстрая или текст слишком буквальный; сокращайте филлеры и используйте стяжённые формы, делите реплики по паузам и только потом осознанно поднимайте лимит для этой платформы.
- Переведённые субтитры проваливаются везде: перевод скопировал тайминги исходника; переразметьте перевод под его собственную длину и переставьте по времени под аудио (перевод обычно короче буквального изложения).
- Ошибки нумерации после ручных правок: вставка, перестановка или удаление оставляют пропуски и дубли; перенумеруйте реплики подряд с 1 (большинство редакторов делают это при сохранении, ручные файлы — нет).
- Плеер показывает квадраты или кракозябры: файл не в UTF-8 или в шрифте плеера нет нужной письменности; сохраните в UTF-8 и проверьте именно этот файл в целевом плеере.
- Строки в плеере переносятся иначе, чем в файле: плеер переформатирует текст; держите в SRT явные короткие строки и проверяйте на реальном устройстве, потому что линтер не видит рендеринг.
- Субтитры для CJK или вертикального видео всё ещё тесные: кодовые точки недооценивают ширину иероглифов, а раскладка 9:16 допускает больше строк, но меньше символов в строке; задавайте лимиты под письменность и соотношение сторон.

## Первоисточники
- [W3C: WebVTT](https://www.w3.org/TR/webvtt1/) · [W3C WAI: Audio and Video Media](https://www.w3.org/WAI/media/av/) · [WCAG 2.2: Captions (Prerecorded)](https://www.w3.org/WAI/WCAG22/Understanding/captions-prerecorded.html)
- [MDN: WebVTT API](https://developer.mozilla.org/en-US/docs/Web/API/WebVTT_API) · [Wikipedia: SubRip](https://en.wikipedia.org/wiki/SubRip)
- [BBC: Subtitle guidelines](https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/)
- [Netflix: Timed Text Style Guide — General Requirements](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617-Timed-Text-Style-Guide-General-Requirements) · [Netflix: English (USA) Timed Text Style Guide](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-USA-Timed-Text-Style-Guide)
