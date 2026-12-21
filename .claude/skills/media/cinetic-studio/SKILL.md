---
name: cinetic-studio
description: "Direct, score and verify launch films, feature demos and motion graphics from code with the Cinetic Studio toolkit, bundled references and local Python tools."
category: media
tags: [motion-design, video, launch-film, kinetic-typography, storyboarding, sound, ffmpeg, python]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
license: MIT
source: https://github.com/Leonxlnx/cinetic
upstream_commit: 3f7836b6b7b49f09c4b9768d8930b1ca8004164b
---

# Cinetic Studio: Launch Films from Code

> Deliver a playable film and the editable source that rebuilds it. The strongest idea goes into the motion itself.

## Quick Start
1. Choose a treatment: launch, feature or update, visual article, product walkthrough, fictional product, storyboard-only or a review of an existing cut.
2. Read the [effects guide](./examples/references/effects.md) before storyboarding and give the first two seconds a visible change specific to the subject.
3. Install the tools, render the FX sheet and watch it before writing any scene (see Examples).

The upstream toolkit is bundled under `examples/`: reference guides in `examples/references/` (start with [tools.md](./examples/references/tools.md)), runnable Python tools in `examples/scripts/`, local HTML review pages in `examples/assets/`.

## When to Use
- For a launch film, feature demo, product update, explainer or visual article that must be clear on mute.
- For kinetic typography, animated UI, transitions and VFX built from code rather than stock templates.
- For pacing, effect design, sound matching or an export review of an edit you already have.
- For a first storyboard or concept review before the heavy render.
- Not for static decks (use the `frontend-slides-code` skill) or for one-off UI micro-interactions inside a product (use design skills).

## Best Practices
- **Pick the treatment before the tool.** Launch: name, purpose and reason to care early, proven with one connected example. Update or feature: a visible difference carried through choice, change and second use. Visual article: one question, moving evidence, a composition change per argument. Walkthrough: preserve real sequence and state. Fictional product: label the concept.
- **Direct the words.** Write one sentence in the viewer's language, then break it where an image can finish the thought. Sans serif throughout; one optically centred line of regular or medium weight; try actual ink at 5–8 % of frame height. Reserve "now", superlatives and metrics for verified facts.
- **Build a visual argument.** Choose one visual rule and develop it in different ways. Without references, sketch three very different first two seconds and keep the most specific one. Skip dead time; a static screen with only a cursor, slow reveal or decorative loop needs a cut, a consequence or a shorter stay.
- **Keep one place to read.** A highlighted span can become the next graphic; a short transfer of 6–18 frames can connect two compositions. Keep the next action preparing while the reader finishes the line.
- **Score before locking picture.** Audition licensed tracks, keep contrast and a real rest, compare candidates at matched loudness, align impulses to absolute seconds or beats and leave some actions silent. Verify terms for the intended distribution.
- **Check facts and rights.** Use primary documentation, real assets and current interface states. Label fictional content and staged UI. Keep accounts, secrets and personal data out of frame; record sources and licences in the project.

## Dependencies
- Python 3.10+ and FFmpeg with `libx264` plus `ffprobe` on `PATH`.
- Python packages: `numpy`, `scipy`, `skia-python`, `uharfbuzz`, `opencv-python-headless`.
- The bundled tools resolve their data relative to themselves (`../references/catalog.json`, `../assets/*.html`), so keep the `examples/scripts`, `examples/references` and `examples/assets` folders side by side.
- Any renderer works: Skia, WebGL, a native editor or a 3D toolchain. The bundled tools are a head start, not a requirement.

## Examples

Install the optional dependencies and render the offline FX preview (silent, 60 fps):

```bash
python -m pip install numpy scipy skia-python uharfbuzz opencv-python-headless
python examples/scripts/fx_preview.py --sheet out/FX.png --movie out/FX.mp4
```

Review the pace of a rough cut and save the time series next to it:

```bash
python examples/scripts/tempo.py out/FX.mp4 --out out/pace.json --tail 1
```

Run the same two steps from Python when you need to chain them in a build script:

```python
from pathlib import Path
import subprocess
import sys

scripts = Path("examples/scripts")
out = Path("out")
out.mkdir(exist_ok=True)
for command in (
    [sys.executable, str(scripts / "fx_preview.py"), "--sheet", str(out / "FX.png"), "--movie", str(out / "FX.mp4")],
    [sys.executable, str(scripts / "tempo.py"), str(out / "FX.mp4"), "--out", str(out / "pace.json"), "--tail", "1"],
):
    subprocess.run(command, check=True)
print(sorted(p.name for p in out.iterdir()))
```

Check the encoded result before showing it to anyone:

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of default=nw=1 out/FX.mp4
```

| Bundled file | Use it for |
| --- | --- |
| [references/effects.md](./examples/references/effects.md) | Compositing effects, handoffs between shots and the weak-seconds review |
| [references/launch.md](./examples/references/launch.md) | Launch direction, reference reading and one visual rule |
| [references/directing.md](./examples/references/directing.md) | Directing from the real product and continuity fixes |
| [references/type-and-vfx.md](./examples/references/type-and-vfx.md) | Lettering, protected reading lines, masks and specialist geometry |
| [references/tools.md](./examples/references/tools.md) | Working commands: words rehearsal, listening room, export review |
| [references/catalog.json](./examples/references/catalog.json) | Judged sound-effect catalog used by `sound.py` |
| `examples/scripts/*.py` | Stage, lettering, kinetic type, rhythm, sound, review, study and tempo tools |

## Step-by-Step
1. **Write the brief.** Audience, tone, length, format, destination, sound and approvals. If open, default to 1920 × 1080 at 60 progressive fps with music and sound design.
2. **Choose the treatment** from Quick Start and read the matching reference: [launch](./examples/references/launch.md), [directing](./examples/references/directing.md), [type and VFX](./examples/references/type-and-vfx.md) or [tools](./examples/references/tools.md).
3. **Rehearse the words alone.** Play the script at the planned pace with UI and directions hidden; if a viewer could not explain the product to a friend, rewrite it.
4. **Study references at speed.** Distinguish admired clips from styles to avoid, log emphasis, reading windows, anticipation, transfer and the strongest sound. Keep private reference frames out of the film.
5. **Sketch three first-two-seconds options** (outcome, interrupted action, detail of the input) and keep the most specific and legible one.
6. **Design one visual rule and a joined proof**: render the opening, the hardest join, the strongest proof and the mark before the long render. Check colour tags on a short proof.
7. **Control time.** Work in seconds, latch discrete edits at integer frames, give each element its own onset and arrival, and let fast movement carry through a cut.
8. **Score the picture.** Audition licensed tracks, match levels against one picture, place recorded effects on the visual attack and leave space between landings.
9. **Run the tempo review** on a proxy: compare the weakest passage to the strongest at playback speed and tighten accidental waits.
10. **Review the exported file.** Check duration, decoded frame count, cadence, audio, the opening, the midpoint evidence and the ending. Fix, rebuild and recheck before delivery.

## Validation
- Watch the export **muted at phone width**: state the opening promise, the midpoint evidence and the reason to remember it.
- Watch again **with sound**: isolated effects still land under the music; for web aim near −15 to −14 LUFS integrated and below −1 dBTP after encoding; check mono, quiet playback and the final decay.
- Confirm with `ffprobe` the duration, decoded frame count, frame rate, dimensions and audio stream of the actual delivered file.
- Review the weakest passage at the same speed and size as a strong reference; keep a clean, stationary ending of about 1–1.5 seconds.
- Deliver the playable movie first, then the editable source or rebuild path, concise credits and material limits. State what was verified and what was not.

## Troubleshooting
- `ModuleNotFoundError: skia` or `uharfbuzz`: install the optional packages from Dependencies in the environment that runs the scripts.
- `fx_preview.py` or `tempo.py` fails while encoding: confirm `ffmpeg` and `ffprobe` are on `PATH` and that `--movie` / `--out` point to new, writable paths.
- `sound.py` cannot find the catalog: keep `scripts/` and `references/` as sibling folders, exactly as shipped under `examples/`.
- A script runs but finds no assets: restore the `assets/` folder next to `scripts/`; do not copy individual `.py` files out of the bundle.
- A passage still feels slow: check for an unchanged composition or a hold with nothing to read before adding more effects.

## Attribution
Adapted for this library from [Cinetic v3 · `skills/cinetic-studio`](https://github.com/Leonxlnx/cinetic/tree/main/skills/cinetic-studio) by Leonxlnx, MIT License, pinned at commit `3f7836b6b7b49f09c4b9768d8930b1ca8004164b`. Everything under `examples/` is copied verbatim from that commit; the upstream licence text is in [examples/LICENSE.txt](./examples/LICENSE.txt). The reference documents stay in English as published upstream; this file and its Russian translation are the library edition. Upstream's own offline check (`evals/studio.py`, 2026-12-21) passed against these bundled files.
