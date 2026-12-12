"""Build bilingual offline assignments with reproducible learner downloads."""
from __future__ import annotations

import json
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from scripts.academy_atlas import BASE, LANGUAGES, shell_header, suffix

LEARNER_FILES = ("README.md", "README.ru.md", "order_lifecycle.py", "contract_checks.py", "run_lab.py")
ARCHIVE = "qa-capstone-v1.zip"


def build_offline_assignment(
    dest: Path,
    source: Path,
    atlas: dict,
    *,
    slug: str,
    folder: str,
    archive_name: str,
    learner_files: tuple[str, ...],
    commands: tuple[str, ...],
    back_slug: str,
) -> None:
    lesson = json.loads((source / "academy" / f"{slug}.json").read_text(encoding="utf-8"))
    lab = source / "labs" / folder
    with ZipFile(dest / archive_name, "w") as archive:
        for name in learner_files:
            item = ZipInfo(f"{folder}/{name}")
            item.compress_type = ZIP_DEFLATED
            item.external_attr = 0o100644 << 16
            archive.writestr(item, (lab / name).read_bytes())
    command_text = escape("\n".join(commands))
    for lang in LANGUAGES:
        d = {key: escape(value) for key, value in lesson[lang].items()}
        tail = suffix(lang)
        alt = "ru" if lang == "en" else "en"
        file = f"{slug}{tail}.html"
        next_step = ""
        if slug == "ml-evaluation-lab":
            label = "Дальше: итоговый ML-проект" if lang == "ru" else "Next: ML capstone"
            next_step = f'<p><a href="ml-threshold-capstone{tail}.html">{label} →</a></p>'
        if slug == "web3-finality-lab":
            label = "Дальше: итоговый Web3-проект" if lang == "ru" else "Next: Web3 capstone"
            next_step = f'<p><a href="web3-reconciliation-capstone{tail}.html">{label} →</a></p>'
        page = f"""<!doctype html>
<html lang="{lang}" data-fixed-lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{d['intro']}">
  <title>{d['title']} · Agent Skills Academy</title>
  <link rel="canonical" href="{BASE}{file}">
  <link rel="alternate" hreflang="{lang}" href="{BASE}{file}">
  <link rel="alternate" hreflang="{alt}" href="{BASE}{slug}{suffix(alt)}.html">
  <link rel="icon" href="academy-icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="academy.css">
  <script src="../site.js" defer></script>
</head>
<body class="ac-body">
  <a class="skip-link" href="#assignment">{d['steps']}</a>
  {shell_header(atlas, lang, slug)}
  <main class="ac-shell ac-capstone">
    <header class="ac-hero">
      <p class="ac-kicker">{d['label']}</p>
      <h1>{d['title']}</h1>
      <p class="ac-lede">{d['intro']}</p>
      <p>{d['requirements']}</p>
      <a class="ac-button" href="{archive_name}" download>{d['download']}</a>
    </header>
    <section class="ac-case" id="assignment">
      <h2>{d['steps']}</h2>
      <ol>
        <li>{d['step1']}</li>
        <li>{d['step2']}</li>
        <li>{d['step3']}</li>
      </ol>
      <pre><code>{command_text}</code></pre>
      <p>{d['evidence']}</p>{next_step}
      <p><a href="{back_slug}{tail}.html">← {d['back']}</a></p>
    </section>
  </main>
</body>
</html>
"""
        (dest / file).write_text(page, encoding="utf-8")


def build_qa_capstone(dest: Path, source: Path, atlas: dict) -> None:
    build_offline_assignment(
        dest, source, atlas, slug="qa-capstone", folder="qa-capstone", archive_name=ARCHIVE,
        learner_files=LEARNER_FILES, back_slug="qa-path",
        commands=(
            "python run_lab.py --fixture regression --evidence evidence-regression.json",
            "python run_lab.py --fixture correct --evidence evidence-correct.json",
        ),
    )


def build_ml_evaluation_lab(dest: Path, source: Path, atlas: dict) -> None:
    build_offline_assignment(
        dest, source, atlas, slug="ml-evaluation-lab", folder="ml-evaluation", archive_name="ml-evaluation-v1.zip",
        learner_files=("README.md", "README.ru.md", "run_lab.py"), back_slug="ml-eval",
        commands=(
            "python run_lab.py --seed 7 --evidence evidence-seed-7.json",
            "python run_lab.py --seed 23 --evidence evidence-seed-23.json",
        ),
    )



def build_web3_finality_lab(dest: Path, source: Path, atlas: dict) -> None:
    build_offline_assignment(
        dest, source, atlas, slug="web3-finality-lab", folder="web3-finality", archive_name="web3-finality-v1.zip",
        learner_files=("README.md", "README.ru.md", "run_lab.py", "snapshots.json", "answers-template.json"),
        back_slug="web3-receipts",
        commands=(
            "python run_lab.py",
            "python run_lab.py --answers my-answers.json --evidence evidence.json",
        ),
    )


def build_qualix_lab(dest: Path, source: Path, atlas: dict) -> None:
    build_offline_assignment(
        dest, source, atlas, slug="qualix-contract-lab", folder="qualix-contract",
        archive_name="qualix-contract-v1.zip", back_slug="qa-path",
        learner_files=("README.md", "README.ru.md", "run_lab.py", "extract_schema.py",
                       "contract.json", "LICENSE.upstream", "response-correct.json", "response-regression.json"),
        commands=(
            "python run_lab.py --response response-regression.json --evidence regression.json",
            "python run_lab.py --response my-response.json --evidence corrected.json",
        ),
    )


def build_ml_threshold_capstone(dest: Path, source: Path, atlas: dict) -> None:
    build_offline_assignment(
        dest, source, atlas, slug="ml-threshold-capstone", folder="ml-threshold",
        archive_name="ml-threshold-v1.zip", back_slug="ml-evaluation-lab",
        learner_files=("README.md", "README.ru.md", "run_lab.py", "validation.csv", "holdout.csv"),
        commands=("python run_lab.py", "python run_lab.py --threshold YOUR_CHOICE --evidence ml-threshold.json"),
    )


def build_web3_reconciliation_capstone(dest: Path, source: Path, atlas: dict) -> None:
    build_offline_assignment(
        dest, source, atlas, slug="web3-reconciliation-capstone", folder="web3-reconciliation",
        archive_name="web3-reconciliation-v1.zip", back_slug="web3-finality-lab",
        learner_files=("README.md", "README.ru.md", "fixtures.json", "checks.py", "reconcile.py", "run_lab.py"),
        commands=("python run_lab.py --evidence evidence-before.json", "python run_lab.py --evidence evidence-after.json"),
    )
