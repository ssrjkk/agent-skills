---
name: caption-qc
description: "Quality-check SRT captions before publishing: cue numbering, timing syntax, overlaps, min and max duration, 42-character lines, two-line limit and 20 cps reading speed with a zero-dependency linter."
category: media
tags: [captions, subtitles, srt, accessibility, qc, video, reading-speed, media]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Caption QC

> Captions are read in real time, once. If a line is too long, on screen too briefly or gone before the eye arrives, the viewer misses it — and there is no rewind for a first impression.

## Quick Start
1. Write or export captions as SubRip (`.srt`): cue number, `HH:MM:SS,mmm --> HH:MM:SS,mmm`, text lines, blank line between cues.
2. Run `python captions-lint.py captions.srt`; exit code 1 lists every finding as `cue N: rule: detail`, exit code 0 prints `Captions OK (N cues)`.
3. Fix breaks and timings in the source, rerun until clean, then watch the video at normal speed to check sync, names, speaker changes and sound descriptions by hand.

## When to Use
- Before publishing any video to a platform, course, webinar archive or product page that accepts SRT or VTT captions.
- When auto-generated captions arrive and you need to measure how far they are from human-readable standards before editing.
- When localising: run the same linter per language track with language-specific limits (children's programmes, CJK width, dubbing conventions).
- Pre-recorded captions are an accessibility requirement, not a nice-to-have: WCAG 2.2 success criterion 1.2.2 requires captions for prerecorded audio content in synchronised media; for the web layer see `qa/accessibility-audit`, for motion specs see `media/cinetic-studio`.

## Best Practices
- **Captions are not a transcript.** One idea per cue, breaks at phrase boundaries, text timed to the speech it transcribes. Never leave an article, preposition or auxiliary stranded alone on a line; avoid breaking between an adjective and its noun.
- **Defaults follow the Netflix English (USA) adult style.** Up to 42 characters per line, at most 2 lines per cue, up to 20 characters per second (17 cps for children's programmes), minimum 5/6 s (about 833 ms) and maximum 7 s per cue. This linter defaults to 1,000 ms as a conservative floor and expects those limits to be tuned per language and platform.
- **Count characters per second including spaces and punctuation.** Reading speed is all characters of the cue divided by its duration in seconds; 44 characters at 20 cps need 2.2 s. If speech is faster, condense filler ("you know", "like", "I mean"), split the cue, or extend it into a pause — do not just raise the limit without saying so.
- **SRT format details.** Comma milliseconds (`00:00:01,000`), hours always two digits, minutes and seconds 00–59, a blank line between cues, UTF-8 encoding (a BOM is tolerated), cues in ascending time order and sequential numbering starting at 1. One cue must end before the next begins; leave at least a frame or two of gap between consecutive one-line cues.
- **Duration has both ends.** Below ~5/6 s the eye cannot register a new cue; above 7 s a static cue drifts from the speech and should be split or re-timed. Keep the reading speed of a two-line cue comfortable over its whole time on screen.
- **Translate to read, not to mirror.** Subtitled translation is condensed: Netflix recommends shorter translated segments and target reading speeds that fit the same limits; never copy source-language timings onto a translation without re-segmenting.
- **Meaningful sounds and speaker changes.** Caption non-speech sounds that carry meaning in brackets (`[door slams]`, `[phone rings]`), mark speakers when visuals do not make it obvious ("ADA:"), and keep a consistent spelling of names and numbers.
- **Platform and language differ.** BBC broadcast teletext allows 37 characters per line and recommends 160–180 words per minute (0.33–0.375 s per word); 16:9 video recommends two lines, 9:16 vertical up to three. CJK characters are about twice as wide as Latin ones, so lower the character limit (and count width, not code points) for those tracks.
- **Sidecar first, then burned-in.** Validate the SRT before importing it anywhere; keep captions as a selectable track where the player allows it so users can resize, restyle or turn them off. Automated lint is the floor — a human watch-through remains mandatory.

## Dependencies
Python 3.10+ and the standard library (`re`, `pathlib`) only. No packages and no network.

## Examples

A draft caption file, `captions-slow.srt`: cue 1 is an 86-character line shown for 1.5 s, cue 2 starts before cue 1 ends, cue 3 lasts 0.5 s, cue 6 breaks numbering and has three lines, and cue 5 jumps backwards.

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

The linter, `captions-lint.py`: parses blocks, reports each problem with the cue number and rule name, and exits 1 when anything is found.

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

What `python captions-lint.py captions-slow.srt` prints — seven findings, exit code 1:

```text
cue 1: line-length: line 1 has 86 characters, at most 42
cue 1: reading-speed: 57.3 cps > 20
cue 2: overlap: starts at 00:00:02,000 before the previous cue ends at 00:00:02,500
cue 3: duration: 500 ms is shorter than 1000 ms
cue 6: numbering: expected 4, got 6
cue 6: max-lines: 3 lines, at most 2
cue 5: numbering: expected 7, got 5
```

The repaired file, `captions-fixed.srt`: cue 1 is split into two lines and held for 4.5 s, cues 2–5 are re-timed and renumbered with gaps between them, and cue 4 fits in two lines.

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

Running `python captions-lint.py captions-fixed.srt` now exits 0 and prints `Captions OK (5 cues)`; the rules behind every finding:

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

## Step-by-Step
1. Export or write the SRT in UTF-8; fix structural findings first (numbering, timing syntax, overlaps, duration) because moving timings changes everything downstream.
2. Rerun the linter and fix reading speed and line length: split a long cue at a clause boundary, cut filler words, use the slack in a neighbouring cue, then re-check CPS and overlap.
3. Read the captions against the audio at normal speed: names, numbers, speaker changes, sound descriptions in brackets and line breaks that respect phrases.
4. Repeat the lint with language-specific limits for each translated track (17 cps for children's content, narrower character limits for CJK).
5. Import the file into the actual player or platform, seek through a few cues, check the font and encoding render correctly, then publish with captions as a selectable track.

## Validation
- `python captions-lint.py captions-slow.srt` exits 1 and prints the seven documented lines in order: line-length and reading-speed for cue 1, overlap for cue 2, duration for cue 3, numbering and max-lines for cue 6, numbering for cue 5.
- `python captions-lint.py captions-fixed.srt` exits 0 and prints `Captions OK (5 cues)`; a single clean cue prints `Captions OK (1 cue)`.
- `lint("")` returns `["file: empty: no cues found"]`; a UTF-8 BOM at the start of the file is ignored; `00:00:99,000` is reported as `timing: minutes and seconds must be 00-59`; a block whose first line is not a number is reported as `block N: malformed`; a cue with no text is reported as `empty`.
- Reading speed is total characters divided by seconds: cue 1 in the draft is 86 characters over 1.5 s = 57.3 cps; a cue of over 7,000 ms is reported as `duration: ... longer than 7000 ms`.
- The linter checks the text file only; video sync, translation quality, speaker labels and how the target player renders fonts must be verified by watching the result.

## Troubleshooting
- Adjacent cues flagged as overlap: the next cue starts at the same millisecond the previous ends or earlier; trim the previous end by a frame (about 42 ms at 24 fps) or move the next start, do not leave them touching.
- Almost every cue is over reading speed: the speech is too fast or the text is too literal; condense filler and contractions, split cues across pauses, and only then consider a deliberately higher limit for that platform.
- Translated captions fail everywhere: the translation reused the source timings; re-segment the translation to its own length and re-time it against the audio (translations are usually shorter than literal renderings).
- Numbering errors after manual edits: insert/reorder/delete operations leave gaps or duplicates; renumber cues sequentially from 1 (most editors do this on save; hand-edited files do not).
- Player shows boxes or garbled characters: the file is not UTF-8 or the player's font lacks the script; save as UTF-8 and test the exact file in the target player.
- Lines wrap differently in the player than in the file: the player reflows text; keep explicit short lines in the SRT and verify on the real device, because the linter cannot see the rendering.
- CJK or vertical-video captions still feel cramped: code points undercount wide characters and 9:16 layouts allow more lines but fewer characters per line; set limits per script and aspect ratio.

## Primary Sources
- [W3C: WebVTT](https://www.w3.org/TR/webvtt1/) · [W3C WAI: Audio and Video Media](https://www.w3.org/WAI/media/av/) · [WCAG 2.2: Captions (Prerecorded)](https://www.w3.org/WAI/WCAG22/Understanding/captions-prerecorded.html)
- [MDN: WebVTT API](https://developer.mozilla.org/en-US/docs/Web/API/WebVTT_API) · [Wikipedia: SubRip](https://en.wikipedia.org/wiki/SubRip)
- [BBC: Subtitle guidelines](https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/)
- [Netflix: Timed Text Style Guide — General Requirements](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617-Timed-Text-Style-Guide-General-Requirements) · [Netflix: English (USA) Timed Text Style Guide](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-USA-Timed-Text-Style-Guide)
