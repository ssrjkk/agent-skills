"""Build Library 2.0 from published surfaces and reviewed editorial metadata."""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from scripts.roadmap_journeys import LEVELS as JOURNEY_LEVELS

LANGS = ("en", "ru")
KINDS = {"skill", "guide", "roadmap", "practice", "conveyor", "course", "video", "reference"}
LEVELS = {"beginner", "intermediate", "advanced", "multi", "unclassified"}
SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
TRUSTED_EDITORIAL = {
    "playwright.dev", "docs.pytest.org", "developers.google.com", "ocw.mit.edu", "ethereum.org", "github.com",
    "vuejs.org", "www.qemu.org",
}


def _text(en: str = "", ru: str = "") -> dict[str, str]:
    return {lang: value for lang, value in zip(LANGS, (en, ru), strict=True) if value.strip()}


def _row(kind: str, slug: str, domain: str, title: dict, summary: dict, links: dict,
         *, languages: list[str] | None = None, tags: list[str] | None = None,
         level: str = "unclassified", source: str = "Agent Skills", origin: str = "library", **metadata: object) -> dict:
    return {
        "id": f"{kind}:{slug}", "kind": kind, "domain": domain, "title": title, "summary": summary,
        "links": links, "languages": languages or list(links), "level": level, "source": source,
        "origin": origin, "tags": tags or [], **metadata,
    }


def _editorial(root: Path) -> list[dict]:
    source = json.loads((root / "academy" / "resources.json").read_text(encoding="utf-8"))
    if source.get("schema") != 1 or not isinstance(source.get("resources"), list):
        raise ValueError("invalid Library resource schema")
    out = []
    for item in source["resources"]:
        if item["kind"] not in {"guide", "course", "video", "reference"} or item["level"] not in LEVELS - {"unclassified"}:
            raise ValueError(f"unclassified editorial entry: {item['id']}")
        if set(item["title"]) != set(LANGS) or set(item["summary"]) != set(LANGS) or "en" not in item["links"]:
            raise ValueError(f"editorial copies or landing links missing: {item['id']}")
        date.fromisoformat(item["checked"])
        metadata = {"checked": item["checked"]}
        if "minutes" in item:
            if type(item["minutes"]) is not int or not 1 <= item["minutes"] <= 600:
                raise ValueError(f"invalid editorial duration: {item['id']}")
            metadata["minutes"] = item["minutes"]
        out.append(_row(item["kind"], item["id"], item["domain"], item["title"], item["summary"], item["links"],
                        tags=item["tags"], level=item["level"], source=item["source"], origin="external", **metadata))
    return out


def validate_index(rows: list[dict], output: Path) -> None:
    ids: set[str] = set()
    for r in rows:
        if r["id"] in ids or not SLUG.fullmatch(r["id"].split(":", 1)[1]) or not SLUG.fullmatch(r["domain"]):
            raise ValueError(f"duplicate or invalid Library ID/domain: {r['id']}")
        ids.add(r["id"])
        if (r["kind"] not in KINDS or r["level"] not in LEVELS
                or r["origin"] not in {"library", "external"} or not r["title"]
                or not isinstance(r["source"], str) or not r["source"].strip()
                or not r["languages"] or not set(r["languages"]) <= set(LANGS)
                or not r["links"] or not set(r["links"]) <= set(LANGS)):
            raise ValueError(f"invalid Library row: {r['id']}")
        if any(not isinstance(v, str) or not v.strip() for m in (r["title"], r["summary"]) for v in m.values()):
            raise ValueError(f"invalid Library copy: {r['id']}")
        if any(not isinstance(v, str) or not v.strip() for v in r["tags"]):
            raise ValueError(f"invalid Library tags: {r['id']}")
        for link in r["links"].values():
            url = urlsplit(link)
            if r["origin"] == "external":
                if (url.scheme != "https" or url.hostname not in TRUSTED_EDITORIAL or url.username
                        or url.password or url.port is not None
                        or (url.hostname == "github.com" and not url.path.startswith("/ssrjkk/qualix/"))):
                    raise ValueError(f"unsupported editorial link: {r['id']}")
                continue
            if url.scheme or url.netloc or url.path.startswith("/") or url.query or "\\" in link:
                raise ValueError(f"unsupported internal link: {r['id']}")
            path = (output / "academy" / url.path).resolve()
            if not path.is_relative_to(output.resolve()) or path.suffix != ".html" or not path.is_file():
                raise ValueError(f"missing Library target: {r['id']} → {link}")


def collect(root: Path, output: Path, skills: list[dict], tracks: list[dict],
            guides: list[dict], conveyors: list[dict]) -> list[dict]:
    rows = []
    for s in skills:
        slug = s["name"]
        rows.append(_row("skill", slug, s["category"], _text(slug), _text(s["description"]),
                         dict.fromkeys(s["languages"], f"../skills/{slug}.html"),
                         languages=s["languages"], tags=s["tags"], updated=s["updated"]))
    for r in tracks:
        slug = r["slug"]
        ru_available = bool(r.get("name_ru") and all(stage.get("title_ru") and stage.get("items_ru") for stage in r["stages"]))
        langs = ["en", "ru"] if ru_available else ["en"]
        rows.append(_row("roadmap", slug, slug, _text(r["name"], r.get("name_ru", "")),
                         _text(r["tagline"], r.get("tagline_ru", "")),
                         dict.fromkeys(langs, f"../roadmaps/{slug}.html"),
                         level=JOURNEY_LEVELS.get(r.get("journey", {}).get("level"), {}).get("index", "multi"),
                         tags=r.get("related_skills", [])))
    for g in guides:
        slug = g["slug"]
        if slug.lower().startswith("resume"):
            continue
        excerpt = g.get("excerpt", "").strip()
        language = g.get("language") or ("ru" if re.search(r"[А-Яа-яЁё]", g["title"] + " " + excerpt) else "en")
        rows.append(_row("guide", slug, g.get("track") or "general", {language: g["title"]},
                         {language: excerpt} if excerpt else {}, {language: f"../guides/{slug}.html"}))
    for c in conveyors:
        slug = c["slug"]
        langs = ["en", "ru"] if c.get("name_ru") and c.get("tagline_ru") else ["en"]
        rows.append(_row("conveyor", slug, "general", _text(c["name"], c.get("name_ru", "")),
                         _text(c["tagline"], c.get("tagline_ru", "")),
                         dict.fromkeys(langs, f"../conveyors/{slug}.html"), level="multi"))
    for slug, file in (("qa", "qa.json"), ("qa-api", "qa-api.json"), ("qa-design", "qa-design.json"), ("qa-lab", "qa-lab.json"), ("qa-capstone", "qa-capstone.json")):
        data = json.loads((root / "academy" / file).read_text(encoding="utf-8"))
        rows.append(_row("practice", slug, "qa",
                         _text(*(data[lang]["title"] for lang in LANGS)),
                         _text(*(data[lang]["intro"] for lang in LANGS)),
                         {"en": f"{slug}.html", "ru": f"{slug}.ru.html"},
                         level="beginner", tags=["testing", "checkout", "api", "доставка", "тестирование"]))
    path = json.loads((root / "academy/qa-path.json").read_text(encoding="utf-8"))
    rows.append(_row("course", "qa-path", "qa", _text(*(path[lang]["title"] for lang in LANGS)),
                     _text(*(path[lang]["intro"] for lang in LANGS)), {"en": "qa-path.html", "ru": "qa-path.ru.html"},
                     level="beginner", tags=["qa", "test design", "regression", "тест-дизайн"]))
    ml = json.loads((root / "academy/ml-eval.json").read_text(encoding="utf-8"))
    rows.append(_row("practice", "ml-eval", "ai", _text(*(ml[lang]["title"] for lang in LANGS)),
                     _text(*(ml[lang]["intro"] for lang in LANGS)), {"en": "ml-eval.html", "ru": "ml-eval.ru.html"},
                     level="beginner", tags=["MAE", "evaluation", "regression", "ошибка", "оценка моделей"]))
    offline_ml = json.loads((root / "academy/ml-evaluation-lab.json").read_text(encoding="utf-8"))
    rows.append(_row("practice", "ml-evaluation-lab", "ai",
                     _text(*(offline_ml[lang]["title"] for lang in LANGS)),
                     _text(*(offline_ml[lang]["intro"] for lang in LANGS)),
                     {"en": "ml-evaluation-lab.html", "ru": "ml-evaluation-lab.ru.html"},
                     level="beginner", tags=["data leakage", "evaluation", "train/test", "утечка данных"]))
    web3 = json.loads((root / "academy/web3-receipts.json").read_text(encoding="utf-8"))
    rows.append(_row("practice", "web3-receipts", "blockchain", _text(*(web3[lang]["title"] for lang in LANGS)),
                     _text(*(web3[lang]["intro"] for lang in LANGS)),
                     {"en": "web3-receipts.html", "ru": "web3-receipts.ru.html"}, level="beginner",
                     tags=["Ethereum", "receipt", "status", "квитанция", "транзакция"]))
    offline_web3 = json.loads((root / "academy/web3-finality-lab.json").read_text(encoding="utf-8"))
    rows.append(_row("practice", "web3-finality-lab", "blockchain",
                     _text(*(offline_web3[lang]["title"] for lang in LANGS)),
                     _text(*(offline_web3[lang]["intro"] for lang in LANGS)),
                     {"en": "web3-finality-lab.html", "ru": "web3-finality-lab.ru.html"},
                     level="beginner", tags=["finality", "receipt", "reorg", "квитанции", "финальность"]))
    qualix = json.loads((root / "academy/qualix-contract-lab.json").read_text(encoding="utf-8"))
    rows.append(_row("practice", "qualix-contract-lab", "qa",
                     _text(*(qualix[lang]["title"] for lang in LANGS)),
                     _text(*(qualix[lang]["intro"] for lang in LANGS)),
                     {"en": "qualix-contract-lab.html", "ru": "qualix-contract-lab.ru.html"},
                     level="beginner", tags=["Qualix", "OpenAPI", "contract", "контракт API"]))
    capstone = json.loads((root / "academy/ml-threshold-capstone.json").read_text(encoding="utf-8"))
    rows.append(_row("practice", "ml-threshold-capstone", "ai",
                     _text(*(capstone[lang]["title"] for lang in LANGS)),
                     _text(*(capstone[lang]["intro"] for lang in LANGS)),
                     {"en": "ml-threshold-capstone.html", "ru": "ml-threshold-capstone.ru.html"},
                     level="intermediate", tags=["threshold", "capacity", "порог", "валидация"]))
    ledger = json.loads((root / "academy/web3-reconciliation-capstone.json").read_text(encoding="utf-8"))
    rows.append(_row("practice", "web3-reconciliation-capstone", "blockchain",
                     _text(*(ledger[lang]["title"] for lang in LANGS)),
                     _text(*(ledger[lang]["intro"] for lang in LANGS)),
                     {"en": "web3-reconciliation-capstone.html", "ru": "web3-reconciliation-capstone.ru.html"},
                     level="intermediate", tags=["reconciliation", "event journal", "сверка", "журнал событий"]))
    career = json.loads((root / "academy/career-evidence.json").read_text(encoding="utf-8"))
    rows.append(_row("practice", "career-evidence", "qa",
                     _text(*(career[lang]["title"] for lang in LANGS)),
                     _text(*(career[lang]["intro"] for lang in LANGS)),
                     {"en": "career-evidence.html", "ru": "career-evidence.ru.html"},
                     level="beginner", tags=["career", "interview", "карьера", "собеседование"]))
    rows.extend(_editorial(root))
    order = ["practice", "course", "video", "roadmap", "guide", "reference", "conveyor", "skill"]
    rows.sort(key=lambda r: (order.index(r["kind"]), r["id"]))
    validate_index(rows, output)
    return rows


def write_index(destination: Path, rows: list[dict]) -> None:
    counts = dict(Counter(r["kind"] for r in rows))
    data = {"schema": 1, "counts": counts, "entries": rows}
    destination.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
