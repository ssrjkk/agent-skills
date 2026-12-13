from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from tests.load_scripts import load_script

atlas_module = load_script("academy_atlas.py")
docs_module = load_script("build_docs.py")
index_module = load_script("library_index.py")
page_module = load_script("build_library.py")

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


@pytest.fixture(scope="module")
def index_rows():
    skills = json.loads((DOCS / "skills_catalog.json").read_text(encoding="utf-8"))["skills"]
    return index_module.collect(ROOT, DOCS, skills, docs_module.load_roadmap_tracks(ROOT),
                                docs_module.load_guides(ROOT), docs_module.load_conveyors(ROOT))


def test_legacy_sources_keep_their_type_and_provenance(index_rows, tmp_path):
    by_id = {item["id"]: item for item in index_rows}
    assert len(by_id) == len(index_rows) >= 170
    assert by_id["skill:margins"]["level"] == "unclassified"
    assert by_id["practice:qa-api"]["links"]["ru"] == "qa-api.ru.html"
    assert by_id["video:mit-intro-ml-video"]["languages"] == ["en"]
    assert set(by_id["video:mit-intro-ml-video"]["title"]) == {"en", "ru"}
    assert by_id["course:google-ml-linear-regression"]["minutes"] == 80
    assert by_id["guide:ethereum-networks"]["origin"] == "external"
    assert not [key for key in by_id if key.lower().startswith("guide:resume")]
    out = tmp_path / "index.json"
    index_module.write_index(out, index_rows)
    d = json.loads(out.read_text(encoding="utf-8"))
    assert d["schema"] == 1 and sum(d["counts"].values()) == len(d["entries"])
    assert d == json.loads((DOCS / "academy/library-index.json").read_text(encoding="utf-8"))


def test_ui_shows_all_localized_filters_and_noscript_routes(index_rows):
    atlas = atlas_module.read_atlas(ROOT)
    tracks = docs_module.load_roadmap_tracks(ROOT)
    for lang, link in (("en", "qa-path.html"), ("ru", "qa-path.ru.html")):
        page = page_module.render(atlas, lang, tracks, index_rows)
        assert f'<html lang="{lang}" data-fixed-lang="{lang}">' in page
        assert 'id="lib-controls" hidden' in page
        assert page.count('id="lib-status" role="status"') == 1
        assert f'href="{link}"' in page
        assert all(f'name="{key}"' in page for key in ("q", "kind", "level", "language", "domain", "origin"))


@pytest.mark.parametrize(
    ("row_id", "patch", "message"),
    [
        ("skill:margins", {"level": "invented"}, "invalid Library row"),
        ("skill:margins", {"title": {"en": ""}}, "invalid Library copy"),
        ("skill:margins", {"tags": [""]}, "invalid Library tags"),
        ("skill:margins", {"links": {"en": "https://example.org"}}, "unsupported internal link"),
        ("skill:margins", {"links": {"en": "../skills/missing.html"}}, "missing Library target"),
        ("video:mit-intro-ml-video", {"links": {"en": "https://example.org/watch"}}, "unsupported editorial link"),
    ],
)
def test_index_rejects_bad_metadata_or_targets(index_rows, row_id, patch, message):
    row = copy.deepcopy(next(r for r in index_rows if r["id"] == row_id))
    row.update(patch)
    with pytest.raises(ValueError, match=message):
        index_module.validate_index([row], DOCS)


def test_index_rejects_duplicate_ids(index_rows):
    with pytest.raises(ValueError, match="duplicate"):
        index_module.validate_index([index_rows[0], index_rows[0]], DOCS)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("schema", 0, "invalid Library resource schema"),
        ("level", "unclassified", "unclassified editorial entry"),
        ("title", {"en": "Only one copy"}, "editorial copies"),
        ("minutes", 0, "invalid editorial duration"),
    ],
)
def test_editorial_schema_is_enforced(tmp_path, field, value, message):
    data = json.loads((ROOT / "academy/resources.json").read_text(encoding="utf-8"))
    if field == "schema":
        data[field] = value
    else:
        data["resources"][0][field] = value
    path = tmp_path / "academy" / "resources.json"
    path.parent.mkdir()
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        index_module._editorial(tmp_path)


def test_review_ledger_covers_the_index_without_promoting_link_checks(index_rows):
    evidence = page_module.compile_reviews(ROOT, index_rows)
    by_id = evidence["by_id"]
    assert set(by_id) == {row["id"] for row in index_rows}
    assert evidence == json.loads((DOCS / "academy/library-review.json").read_text(encoding="utf-8"))
    for row in index_rows:
        entry = by_id[row["id"]]
        if row["origin"] == "external":
            assert entry["link"] in {"http", "source", "missing", "unchecked"}
            assert entry["run"] == "none"
            assert entry["effectiveness"] == "unmeasured"
            if entry["content"] == "reviewed":
                assert (DOCS / "audit" / entry["report"]).is_file()
        if entry["run"] != "none":
            assert entry["content"] == "reviewed"
            assert (DOCS / "audit" / entry["report"]).is_file()
    assert all(by_id[key]["content"] == "reviewed" for key in (
        "guide:playwright-mock-apis", "guide:pytest-parametrize", "course:google-ml-linear-regression",
        "video:mit-intro-ml-video", "guide:ethereum-networks", "reference:qualix-isolated-tests",
        "reference:qemu-system-emulation", "guide:vue-virtualize-large-lists",
    ))
    assert by_id["skill:pytest"]["run"] == "offline"
    assert by_id["skill:llm-evals"]["run"] == "fixtures"
    assert by_id["skill:prompt-caching"]["effectiveness"] == "unmeasured"


@pytest.mark.parametrize("revision,expected", [("crlf", "reviewed"), ("edited", "stale")])
def test_review_expires_when_either_language_changes(index_rows, tmp_path, revision, expected):
    row = next(row for row in index_rows if row["id"] == "skill:pytest")
    manifest = json.loads((ROOT / "academy/reviews.json").read_text(encoding="utf-8"))
    record = manifest["reviews"][row["id"]]
    (tmp_path / "academy").mkdir()
    (tmp_path / "academy/reviews.json").write_text(
        json.dumps({"schema": 1, "reviews": {row["id"]: record}}), encoding="utf-8"
    )
    report = tmp_path / "docs/audit" / record["report"]
    report.parent.mkdir(parents=True)
    report.write_text("Evidence", encoding="utf-8")
    skill = Path(".claude/skills/qa/pytest")
    (tmp_path / skill).mkdir(parents=True)
    for name in ("SKILL.md", "SKILL.ru.md"):
        text = (ROOT / skill / name).read_text(encoding="utf-8")
        if revision == "edited" and name == "SKILL.ru.md":
            text += "\nEdited after review\n"
        (tmp_path / skill / name).write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
    entry = page_module.compile_reviews(tmp_path, [row])["by_id"][row["id"]]
    assert entry["content"] == expected
    assert entry["run"] == ("offline" if expected == "reviewed" else "none")
    assert entry["effectiveness"] == ("regression" if expected == "reviewed" else "unmeasured")


@pytest.mark.parametrize("revision", ["unchanged", "mutated_csv", "missing_runner", "omitted_input", "unexpected_path"])
def test_practice_review_binds_all_source_files(index_rows, tmp_path, revision):
    row = next(entry for entry in index_rows if entry["id"] == "practice:ml-threshold-capstone")
    manifest = json.loads((ROOT / "academy/reviews.json").read_text(encoding="utf-8"))
    record = manifest["reviews"][row["id"]]
    for rel in record["sha256"]:
        if revision == "missing_runner" and rel.endswith("/run_lab.py"):
            continue
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        source = (ROOT / rel).read_bytes()
        if revision == "mutated_csv" and rel.endswith("/holdout.csv"):
            source = source.replace(b"H01,94,1", b"H01,91,1")
        target.write_bytes(source)
    if revision == "omitted_input":
        del record["sha256"]["labs/ml-threshold/holdout.csv"]
    if revision == "unexpected_path":
        record["sha256"]["../unrelated.txt"] = "0" * 64
    (tmp_path / "academy/reviews.json").write_text(json.dumps({"schema": 1, "reviews": {row["id"]: record}}), encoding="utf-8")
    report = tmp_path / "docs/audit" / record["report"]
    report.parent.mkdir(parents=True)
    report.write_text("Evidence", encoding="utf-8")
    if revision in {"omitted_input", "unexpected_path"}:
        with pytest.raises(ValueError, match="Invalid reviewed text hashes"):
            page_module.compile_reviews(tmp_path, [row])
    else:
        current = revision == "unchanged"
        entry = page_module.compile_reviews(tmp_path, [row])["by_id"][row["id"]]
        assert entry["content"] == ("reviewed" if current else "stale")
        assert entry["run"] == ("offline" if current else "none")
        assert entry["effectiveness"] == ("regression" if current else "unmeasured")

@pytest.mark.parametrize("change", ["same", "description", "fragment", "duration", "fabricated_run", "wrong_hash", "unknown_card"])
def test_publisher_review_binds_catalog_claims_without_execution(index_rows, tmp_path, change):
    key = "course:google-ml-linear-regression"
    row = copy.deepcopy(next(record for record in index_rows if record["id"] == key))
    manifest = json.loads((ROOT / "academy/reviews.json").read_text(encoding="utf-8"))
    record = manifest["reviews"][key]
    if change == "description":
        row["summary"]["ru"] += " Изменено."
    elif change == "fragment":
        row["links"]["en"] += "#other"
    elif change == "duration":
        row["minutes"] += 5
    elif change == "fabricated_run":
        record["run"] = "offline"
    elif change == "wrong_hash":
        record["sha256"] = {"en": "0" * 64}
    elif change == "unknown_card":
        key = "course:unrelated"
    (tmp_path / "academy").mkdir()
    (tmp_path / "academy/reviews.json").write_text(
        json.dumps({"schema": 1, "reviews": {key: record}}), encoding="utf-8"
    )
    report = tmp_path / "docs/audit" / record["report"]
    report.parent.mkdir(parents=True)
    report.write_text("Reviewed publisher claims", encoding="utf-8")
    if change in {"wrong_hash", "fabricated_run", "unknown_card"}:
        with pytest.raises(ValueError, match="Invalid reviewed text hashes|Invalid evidence scope|unknown Library material"):
            page_module.compile_reviews(tmp_path, [row])
    else:
        entry = page_module.compile_reviews(tmp_path, [row])["by_id"][key]
        assert entry["content"] == ("reviewed" if change == "same" else "stale")
        assert entry["run"] == "none"
        assert entry["effectiveness"] == "unmeasured"


@pytest.mark.parametrize("edit_lesson", [False, True])
def test_course_evidence_expires_if_a_linked_lesson_changes(index_rows, tmp_path, edit_lesson):
    key = "course:qa-path"
    row = next(item for item in index_rows if item["id"] == key)
    record = json.loads((ROOT / "academy/reviews.json").read_text(encoding="utf-8"))["reviews"][key]
    (tmp_path / "academy").mkdir()
    (tmp_path / "academy/reviews.json").write_text(
        json.dumps({"schema": 1, "reviews": {key: record}}), encoding="utf-8"
    )
    report = tmp_path / "docs/audit" / record["report"]
    report.parent.mkdir(parents=True)
    report.write_text("Evidence", encoding="utf-8")
    for name in record["sha256"]:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes() + (
            b"\n// changed behavior\n" if edit_lesson and name == "assets/academy-api.js" else b""
        ))
    entry = page_module.compile_reviews(tmp_path, [row])["by_id"][key]
    assert entry["content"] == ("stale" if edit_lesson else "reviewed")
    assert entry["run"] == ("none" if edit_lesson else "fixtures")


def test_russian_guide_review_expires_when_authored_text_changes(index_rows, tmp_path):
    key = "guide:19_Data_Streaming_Kafka_ClickHouse_and_Lakehouse_Map"
    row = next(item for item in index_rows if item["id"] == key)
    assert row["languages"] == ["ru"]
    record = json.loads((ROOT / "academy/reviews.json").read_text(encoding="utf-8"))["reviews"][key]
    path, = record["sha256"]
    report = tmp_path / "docs/audit" / record["report"]
    report.parent.mkdir(parents=True)
    report.touch()
    manifest = tmp_path / "academy/reviews.json"
    manifest.parent.mkdir()
    manifest.write_text(json.dumps({"schema": 1, "reviews": {key: record}}), encoding="utf-8")
    source = tmp_path / path
    source.parent.mkdir(parents=True)
    source.write_bytes((ROOT / path).read_bytes())
    verified = page_module.compile_reviews(tmp_path, [row])["by_id"][key]
    assert verified["content"] == "reviewed" and verified["run"] == "fixtures"
    with source.open("a", encoding="utf-8") as f:
        f.write("\nНовый текст.\n")
    stale = page_module.compile_reviews(tmp_path, [row])["by_id"][key]
    assert stale["content"] == "stale" and stale["run"] == "none"
