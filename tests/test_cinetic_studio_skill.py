"""Guards for the bundled Cinetic Studio toolchain.

The offline checks always run. The render smoke test runs only where the optional
Cinetic Studio runtime (skia-python, uharfbuzz, OpenCV, FFmpeg) is installed.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Literal

import pytest

from claude_skills.portable import export_skills
from claude_skills.skill_assets import example_files

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".claude/skills/media/cinetic-studio"
EXAMPLES = SKILL / "examples"
UPSTREAM_COMMIT = "3f7836b6b7b49f09c4b9768d8930b1ca8004164b"
MAX_ASSET_BYTES = 256 * 1024
EXAMPLE_LINK = re.compile(r"\]\((\./examples/[^)\s]+)\)")
SIBLING_FOLDER = re.compile(r'parents\[1\]\s*/\s*"([a-z]+)"')
RUNTIME_MODULES = ("numpy", "scipy", "skia", "uharfbuzz", "cv2")

# SHA-256 of the files as published in Leonxlnx/cinetic at UPSTREAM_COMMIT.
UPSTREAM_SHA256 = {
    "LICENSE.txt": "4575a543ab88dad12ccea7d97e563d0bce5b448b06072e65d3264497dad326df",
    "assets/listen.html": "a49620d654bdea27dc37788ebbb7a155c761241a34da438035bc7214245d1622",
    "assets/pair.html": "05df7b1258fd9bb82778346695ba1411981073cf1e71362b598ccd8a5420d6bc",
    "assets/review.html": "bb0494913d41194a5d26f0b1299089f6e7073691c5b25327bd93af29a1c2b57a",
    "assets/script.html": "b2e3f302d5916c6c4019d16454d04e2d86a9782efcc59ded3c007429733dc18b",
    "references/catalog.json": "196e4aa5add7932b11fbc8008b1c739876c874de8499a1ee634793a668be4b46",
    "references/directing.md": "c198ff0f039613e74625b6aa78aa5deb0602de6a914393c5cf55b65259dfc4cc",
    "references/effects.md": "b736dae8b01c2b6c664db66d34daebfe5e49ee91ce2e3b74b15d59a58f790e87",
    "references/launch.md": "9f4e964340b2b25f4f01894715d4ce1ca057e5cc9a3e219c8953fafce1be17ae",
    "references/tools.md": "897b2a8878159fc85b29d453c8043ac5d76d1bbea285431ecb2409218ec81010",
    "references/type-and-vfx.md": "e700eb8991d737afd23b8915a3267f8f779182dc4cde451587c9c8f61b51ca3a",
    "scripts/fx.py": "1f1f457a4a5955bbcd674fa77cfa909b0620a0e6650044f4ab89c891bb4345b3",
    "scripts/fx_preview.py": "84cbd6d97b61c69bf0d2aee8506b6635f7e045e2004577e84fbe81f3a2bbe97a",
    "scripts/kinetic.py": "82bae86657f6a2bd739b2fd62bb28a74ebd18e9372f1310eb6daacda6a46b6e7",
    "scripts/lettering.py": "3e1f1eba4a9179aea19b1a4dd4d8e5b7324096f44a06525748bc81a07b19d82f",
    "scripts/listen.py": "663d40e660b4f3aa728e1c9a1016c9fc1bcd240dda57371f69ae42d0bb4e101e",
    "scripts/motion.py": "5de4ea021161452a0e7faf0418ef4f0ff1e9d8f4ef6a83b6bb6fbd9fa7fefb14",
    "scripts/review.py": "e354fed745d052c33780cb79fb8c0e50947c566b071384091a77427fa2718f7c",
    "scripts/rhythm.py": "3629192efdd5378fb8af6321409199d7148d458d2faae1d923e1bcd5b2b64fe5",
    "scripts/sound.py": "8668e4b8b81074bdf45421f9173dfb15f807b2b6d0d4c17d55ef2eab859396d6",
    "scripts/stage.py": "844961d8cbbf2c46ffab3412986b68df721861048ee93525979fe91ecb71ca02",
    "scripts/study.py": "2c6d5bc91d3863d1f51b12a0b4624407a5b3cb4bc6f1c13871f66a100a4b4524",
    "scripts/tempo.py": "6688516374011af959baf683b5d0aa0887752e2dfe5f85d5dd69c131e50d7df7",
}


def _missing_runtime() -> list[str]:
    missing = [name for name in RUNTIME_MODULES if importlib.util.find_spec(name) is None]
    missing.extend(tool for tool in ("ffmpeg", "ffprobe") if shutil.which(tool) is None)
    return missing


MISSING_RUNTIME = _missing_runtime()


def _body(path: Path) -> str:
    parts = re.split(r"^---\s*$", path.read_text(encoding="utf-8"), maxsplit=2, flags=re.MULTILINE)
    assert len(parts) == 3, f"missing frontmatter in {path}"
    return parts[2]


def _export(tmp_path: Path, language: Literal["en", "ru"] = "en") -> Path:
    source = tmp_path / "skills" / "media" / "cinetic-studio"
    shutil.copytree(SKILL, source)
    target = tmp_path / f"export-{language}"
    assert export_skills(tmp_path / "skills", target, name="cinetic-studio", language=language) == 1
    return target / "cinetic-studio"


def test_manifest_is_sorted_unique_and_within_asset_limits() -> None:
    manifest = (EXAMPLES / "manifest.txt").read_text(encoding="utf-8").splitlines()
    assert manifest == sorted(UPSTREAM_SHA256)
    assert len(manifest) == 23 <= 32
    files = example_files(SKILL)
    assert files[0] == EXAMPLES / "manifest.txt"
    assert [path.relative_to(EXAMPLES).as_posix() for path in files[1:]] == manifest
    for relative in manifest:
        assert (EXAMPLES / relative).stat().st_size <= MAX_ASSET_BYTES, relative


def test_bundle_is_byte_identical_to_the_pinned_upstream_commit() -> None:
    for relative, expected in UPSTREAM_SHA256.items():
        payload = (EXAMPLES / relative).read_bytes()
        assert hashlib.sha256(payload).hexdigest() == expected, relative
        assert b"\r" not in payload and not payload.startswith(b"\xef\xbb\xbf"), relative
    for edition in ("SKILL.md", "SKILL.ru.md"):
        text = (SKILL / edition).read_text(encoding="utf-8")
        assert UPSTREAM_COMMIT in text, edition
        assert "https://github.com/Leonxlnx/cinetic" in text, edition
    licence = (EXAMPLES / "LICENSE.txt").read_text(encoding="utf-8")
    assert licence.startswith("MIT License") and "Leonxlnx" in licence


def test_skill_links_point_only_to_bundled_examples() -> None:
    bundled = set(UPSTREAM_SHA256)
    for edition in ("SKILL.md", "SKILL.ru.md"):
        links = EXAMPLE_LINK.findall(_body(SKILL / edition))
        assert links, edition
        for link in links:
            relative = link.removeprefix("./examples/")
            assert relative in bundled, f"{edition}: {link}"
            assert (EXAMPLES / relative).is_file(), link


def test_bundled_scripts_compile_and_keep_their_data_siblings() -> None:
    scripts = sorted((EXAMPLES / "scripts").glob("*.py"))
    assert len(scripts) == 12
    for script in scripts:
        compile(script.read_text(encoding="utf-8"), script.name, "exec")
    catalog = json.loads((EXAMPLES / "references" / "catalog.json").read_text(encoding="utf-8"))
    assert catalog
    referenced: set[str] = set()
    for script in scripts:
        referenced.update(SIBLING_FOLDER.findall(script.read_text(encoding="utf-8")))
    assert {"references", "assets"} <= referenced
    for folder in referenced:
        assert (EXAMPLES / folder).is_dir(), folder
    for page in sorted((EXAMPLES / "assets").glob("*.html")):
        assert "<html" in page.read_text(encoding="utf-8").lower(), page.name


@pytest.mark.parametrize("language", ["en", "ru"])
def test_portable_export_carries_the_full_toolchain(tmp_path: Path, language: Literal["en", "ru"]) -> None:
    exported = _export(tmp_path, language)
    files = sorted(path.relative_to(exported).as_posix() for path in exported.rglob("*") if path.is_file())
    expected = sorted(["SKILL.md", "examples/manifest.txt", *(f"examples/{name}" for name in UPSTREAM_SHA256)])
    assert files == expected
    for relative, digest in UPSTREAM_SHA256.items():
        assert hashlib.sha256((exported / "examples" / relative).read_bytes()).hexdigest() == digest, relative
    skill_text = (exported / "SKILL.md").read_text(encoding="utf-8")
    assert ("# Cinetic Studio" if language == "en" else "# Cinetic Studio: лонч-фильмы из кода") in skill_text
    for link in EXAMPLE_LINK.findall(skill_text):
        assert (exported / link.removeprefix("./")).is_file(), link


@pytest.mark.skipif(bool(MISSING_RUNTIME), reason=f"Cinetic Studio runtime not installed: {MISSING_RUNTIME}")
def test_exported_cinetic_studio_renders_fx_preview(tmp_path: Path) -> None:
    scripts = _export(tmp_path) / "examples" / "scripts"
    out = tmp_path / "out"
    out.mkdir()
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    preview = subprocess.run(
        [sys.executable, "fx_preview.py", "--sheet", str(out / "FX.png"), "--movie", str(out / "FX.mp4")],
        cwd=scripts, env=env, capture_output=True, text=True, timeout=300, check=False,
    )
    assert preview.returncode == 0, preview.stdout + preview.stderr
    assert (out / "FX.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert (out / "FX.mp4").stat().st_size > 100_000
    tempo = subprocess.run(
        [sys.executable, "tempo.py", str(out / "FX.mp4"), "--out", str(out / "pace.json"), "--tail", "1"],
        cwd=scripts, env=env, capture_output=True, text=True, timeout=120, check=False,
    )
    assert tempo.returncode == 0, tempo.stdout + tempo.stderr
    pace = json.loads((out / "pace.json").read_text(encoding="utf-8"))
    assert pace[0]["frames"] == 768 and pace[0]["seconds"] == 12.8
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=codec_name,width,height,r_frame_rate,nb_frames", "-of", "json", str(out / "FX.mp4")],
        capture_output=True, text=True, timeout=60, check=False,
    )
    assert probe.returncode == 0, probe.stderr
    stream = json.loads(probe.stdout)["streams"][0]
    assert (stream["codec_name"], stream["r_frame_rate"], stream["nb_frames"]) == ("h264", "60/1", "768")
