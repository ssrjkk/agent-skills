"""Run the localization catalog linter on the base and defective Russian catalogs."""

from __future__ import annotations

import json
import re
import runpy
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/frontend/i18n-audit"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")
FIXED_RU = {
    "nav": {"inbox": "Входящие", "settings": "Настройки"},
    "search": {"placeholder": "Поиск по сообщениям"},
    "cart": {
        "title": "Ваша корзина",
        "items": {"one": "{count} товар", "few": "{count} товара", "many": "{count} товаров", "other": "{count} товара"},
        "checkout": "Оформить ({count})",
    },
    "files": {"selected": {"one": "Выбран {count} файл", "few": "Выбрано {count} файла", "many": "Выбрано {count} файлов", "other": "Выбрано {count} файла"}},
}


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    jsons = [source for language, source in english if language == "json"]
    return {
        "en": jsons[0],
        "ru": jsons[1],
        "linter": next(source for language, source in english if language == "python"),
        "output": next(source for language, source in english if language == "text"),
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["json", "json", "python", "text"]


def test_linter_reports_five_defects_and_passes_the_fixed_catalog(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "i18n_lint.py"
    script.write_text(blocks["linter"], encoding="utf-8")
    (tmp_path / "en.json").write_text(blocks["en"], encoding="utf-8")
    (tmp_path / "ru.json").write_text(blocks["ru"], encoding="utf-8")

    def run() -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, "i18n_lint.py", "en.json", "ru.json"], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)

    weak = run()
    assert weak.returncode == 1 and weak.stderr == ""
    assert weak.stdout.strip().splitlines() == [
        "ru: missing-key search.placeholder",
        "ru: extra-key cart.promo",
        "ru: placeholder-mismatch cart.checkout: ru uses no placeholders, en uses {count}",
        "ru: plural-shape files.selected is a plural object in en but not in ru",
        "ru: plural-categories cart.items is missing many",
    ]
    (tmp_path / "ru.json").write_text(json.dumps(FIXED_RU, ensure_ascii=False), encoding="utf-8")
    fixed = run()
    assert fixed.returncode == 0 and fixed.stdout.strip() == "Catalogs OK"


def test_documented_fixed_catalog_is_valid_json_and_matches_the_expected_shape() -> None:
    output = _blocks()["output"]
    snippet = output.split("Fixed ru.json:\n", 1)[1].split("\nSecond run:", 1)[0]
    assert json.loads(snippet) == FIXED_RU
    assert "Second run: Catalogs OK" in output


def test_audit_function_edge_cases(tmp_path: Path) -> None:
    script = tmp_path / "i18n_lint.py"
    script.write_text(_blocks()["linter"], encoding="utf-8")
    module = runpy.run_path(str(script))
    audit, flatten = module["audit"], module["flatten"]
    assert flatten({"a": {"b": "c"}, "d": {"one": "x", "other": "y"}}) == {"a.b": "c", "d": {"one": "x", "other": "y"}}
    assert audit({"en": {"greet": "Hi {name}"}, "ru": {"greet": "Привет, {name}"}}) == []
    renamed = audit({"en": {"greet": "Hi {name}"}, "ru": {"greet": "Привет, {user}"}})
    assert renamed == ["ru: placeholder-mismatch greet: ru uses {user}, en uses {name}"]
    extra_category = audit({"en": {"files": {"one": "{count} file", "other": "{count} files"}},
                            "ru": {"files": {"one": "{count}", "few": "{count}", "many": "{count}", "other": "{count}", "two": "{count}"}}})
    assert extra_category == ["ru: plural-categories files has categories not used by ru: two"]
    unknown_locale = audit({"en": {"files": {"one": "1", "other": "n"}}, "de": {"files": {"one": "1", "other": "n"}}})
    assert unknown_locale == []
    missing_plural = audit({"en": {"files": {"one": "1", "other": "n"}}, "ru": {"files": {"one": "1"}}})
    assert missing_plural == ["ru: plural-categories files is missing few, many, other"]
