"""Compile per-material evidence without confusing link checks and content review."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urldefrag

MANIFEST = Path("academy/reviews.json")
REPORT_DIR = Path("docs/audit")
REPORT_NAME = re.compile(r"[a-z0-9-]+\.md")
AUDIT_NAME = re.compile(r"materials-[0-9]{4}-[0-9]{2}-[0-9]{2}\.json")
SHA256 = re.compile(r"[0-9a-f]{64}")
REVIEW_EXAMPLE = re.compile(r"examples/(?:[a-zA-Z0-9_-]+/)*(?:[a-zA-Z0-9_-]+|\.gitignore)(?:\.[a-zA-Z0-9_-]+)*")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

# Review inputs exclude generated pages and ZIPs. The assignment builders and
# download tests independently verify that those artifacts match these sources.
GUIDE_SOURCES = {
    "guide:00_README": "roadmaps/guides/00_README.md",
    "guide:11_System_Design_for_DevOps_SRE": "roadmaps/guides/11_System_Design_for_DevOps_SRE.md",
    "guide:12_Postmortem_and_SLO_Templates": "roadmaps/guides/12_Postmortem_and_SLO_Templates.md",
    "guide:13_Cloud_Security_IAM_and_FinOps_Map": "roadmaps/guides/13_Cloud_Security_IAM_and_FinOps_Map.md",
    "guide:14_2026_2027_Trends_AI_eBPF_Wasm_Map": "roadmaps/guides/14_2026_2027_Trends_AI_eBPF_Wasm_Map.md",
    "guide:15_DevOps_Resume_and_Portfolio_Guide": "roadmaps/guides/15_DevOps_Resume_and_Portfolio_Guide.md",
    "guide:16_Custom_K8s_Operators_and_IDP_Backstage_Map": "roadmaps/guides/16_Custom_K8s_Operators_and_IDP_Backstage_Map.md",
    "guide:17_BareMetal_K8s_Talos_and_Cilium_BGP_Map": "roadmaps/guides/17_BareMetal_K8s_Talos_and_Cilium_BGP_Map.md",
    "guide:18_MultiCluster_Federation_and_Global_Traffic_Map": "roadmaps/guides/18_MultiCluster_Federation_and_Global_Traffic_Map.md",
    "guide:20_HandsOn_Troubleshooting_Simulator_Guide": "roadmaps/guides/20_HandsOn_Troubleshooting_Simulator_Guide.md",
    "guide:21_VibeCoding_GitHub_Ecosystem_and_MCP_Map": "roadmaps/guides/21_VibeCoding_GitHub_Ecosystem_and_MCP_Map.md",
    "guide:22_VibeCoding_SEO_SSR_and_Performance_Map": "roadmaps/guides/22_VibeCoding_SEO_SSR_and_Performance_Map.md",
    "guide:23_AI_Coder_Portal_Learning_Practice_Career_Blueprint": "roadmaps/guides/23_AI_Coder_Portal_Learning_Practice_Career_Blueprint.md",
    "guide:04_Kubernetes_and_Cloud_Map": "roadmaps/guides/04_Kubernetes_and_Cloud_Map.md",
    "guide:05_Observability_and_DevSecOps_Map": "roadmaps/guides/05_Observability_and_DevSecOps_Map.md",
    "guide:06_SRE_and_Platform_Engineering_Map": "roadmaps/guides/06_SRE_and_Platform_Engineering_Map.md",
    "guide:07_Pet_Project_Blueprint": "roadmaps/guides/07_Pet_Project_Blueprint.md",
    "guide:08_Interview_Prep_Q_and_A": "roadmaps/guides/08_Interview_Prep_Q_and_A.md",
    "guide:09_Incident_Troubleshooting_Playbooks": "roadmaps/guides/09_Incident_Troubleshooting_Playbooks.md",
    "guide:01_Linux_and_Networking_Map": "roadmaps/guides/01_Linux_and_Networking_Map.md",
    "guide:02_Coding_and_Containers_Map": "roadmaps/guides/02_Coding_and_Containers_Map.md",
    "guide:03_CI_CD_and_IaC_Map": "roadmaps/guides/03_CI_CD_and_IaC_Map.md",
    "guide:10_Database_and_Stateful_Runbooks": "roadmaps/guides/10_Database_and_Stateful_Runbooks.md",
    "guide:19_Data_Streaming_Kafka_ClickHouse_and_Lakehouse_Map": "roadmaps/guides/19_Data_Streaming_Kafka_ClickHouse_and_Lakehouse_Map.md",
}

CONVEYOR_SOURCES = {
    'conveyor:ai-agent-to-production': (
        'conveyors/ai-agent-to-production.json',
        'examples/conveyor-checks/run.py',
        'prompts/01-idea-to-spec.md',
        'prompts/01-idea-to-spec.ru.md',
        'prompts/02-skeleton-and-smoke.md',
        'prompts/02-skeleton-and-smoke.ru.md',
        'prompts/03-mvp-cut-and-ci.md',
        'prompts/03-mvp-cut-and-ci.ru.md',
        'prompts/06-agent-eval-set.md',
        'prompts/06-agent-eval-set.ru.md',
        'prompts/07-guardrails-and-cost.md',
        'prompts/07-guardrails-and-cost.ru.md',
    ),
    'conveyor:prototype-to-production': (
        'conveyors/prototype-to-production.json',
        'examples/conveyor-checks/run.py',
        'prompts/01-idea-to-spec.md',
        'prompts/01-idea-to-spec.ru.md',
        'prompts/02-skeleton-and-smoke.md',
        'prompts/02-skeleton-and-smoke.ru.md',
        'prompts/03-mvp-cut-and-ci.md',
        'prompts/03-mvp-cut-and-ci.ru.md',
        'prompts/04-security-and-observability.md',
        'prompts/04-security-and-observability.ru.md',
        'prompts/05-gitops-canary-slo.md',
        'prompts/05-gitops-canary-slo.ru.md',
    ),
}

COURSE_SOURCES = {
    "course:qa-path": (
        "academy/qa-path.json", "scripts/academy_qa_path.py", "assets/qa-path.js",
        "academy/qa.json", "academy/qa-api.json", "academy/qa-design.json", "scripts/build_academy.py",
        "assets/academy.js", "assets/academy-api.js", "assets/qa-design.js",
    ),
}

PRACTICE_SOURCES = {
    "practice:career-evidence": ("academy/career-evidence.json", "scripts/academy_career.py", "assets/academy-career.mjs"),
    "practice:web3-receipts": ("academy/web3-receipts.json", "scripts/academy_web3.py", "assets/web3-receipts.js"),
    "practice:web3-finality-lab": (
        "academy/web3-finality-lab.json", "scripts/academy_offline_assignments.py",
        "labs/web3-finality/README.md", "labs/web3-finality/README.ru.md", "labs/web3-finality/run_lab.py",
        "labs/web3-finality/answers-template.json", "labs/web3-finality/snapshots.json",
    ),
    "practice:web3-reconciliation-capstone": (
        "academy/web3-reconciliation-capstone.json", "scripts/academy_offline_assignments.py",
        "labs/web3-reconciliation/README.md", "labs/web3-reconciliation/README.ru.md",
        "labs/web3-reconciliation/run_lab.py", "labs/web3-reconciliation/checks.py",
        "labs/web3-reconciliation/reconcile.py", "labs/web3-reconciliation/fixtures.json",
    ),
    "practice:qa": ("academy/qa.json", "scripts/build_academy.py", "assets/academy.js"),
    "practice:qa-api": ("academy/qa-api.json", "academy/qa.json", "scripts/build_academy.py", "assets/academy-api.js"),
    "practice:qa-design": ("academy/qa-design.json", "scripts/academy_qa_path.py", "assets/qa-design.js"),
    "practice:qa-lab": (
        "academy/qa-lab.json", "scripts/academy_qa_lab.py", "labs/qa-delivery/delivery.py", "labs/qa-delivery/check_delivery.py",
    ),
    "practice:qa-capstone": (
        "academy/qa-capstone.json", "scripts/academy_offline_assignments.py", "labs/qa-capstone/README.md",
        "labs/qa-capstone/README.ru.md", "labs/qa-capstone/run_lab.py",
        "labs/qa-capstone/contract_checks.py", "labs/qa-capstone/order_lifecycle.py",
    ),
    "practice:qualix-contract-lab": (
        "academy/qualix-contract-lab.json", "scripts/academy_offline_assignments.py",
        "labs/qualix-contract/README.md", "labs/qualix-contract/README.ru.md", "labs/qualix-contract/contract.json",
        "labs/qualix-contract/extract_schema.py", "labs/qualix-contract/run_lab.py",
        "labs/qualix-contract/response-correct.json", "labs/qualix-contract/response-regression.json",
        "labs/qualix-contract/LICENSE.upstream",
    ),
    "practice:ml-eval": ("academy/ml-eval.json", "scripts/academy_ml.py", "assets/ml-eval.js"),
    "practice:ml-evaluation-lab": (
        "academy/ml-evaluation-lab.json", "scripts/academy_offline_assignments.py",
        "labs/ml-evaluation/README.md", "labs/ml-evaluation/README.ru.md", "labs/ml-evaluation/run_lab.py",
    ),
    "practice:ml-threshold-capstone": (
        "academy/ml-threshold-capstone.json", "scripts/academy_offline_assignments.py",
        "labs/ml-threshold/README.md", "labs/ml-threshold/README.ru.md", "labs/ml-threshold/run_lab.py",
        "labs/ml-threshold/validation.csv", "labs/ml-threshold/holdout.csv",
    ),
}



def read_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected an object in {path.name}")
    return data


def text_hash(path: Path) -> str:
    """Ignore platform newline conversion, not changes to the reviewed text."""
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def editorial_hash(row: dict) -> str:
    """Hash the curated card and exact language destinations, not the remote page."""
    serialized = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _review_sources(key: str, row: dict) -> dict[str, Path]:
    if row["origin"] == "library":
        if row["kind"] == "skill":
            slug = key.removeprefix("skill:")
            category = row["domain"]
            if SLUG.fullmatch(category) and SLUG.fullmatch(slug):
                base = Path(".claude/skills") / category / slug
                return {lang: base / ("SKILL.md" if lang == "en" else "SKILL.ru.md") for lang in row["languages"]}
        if row["kind"] == "guide" and key in GUIDE_SOURCES:
            name = GUIDE_SOURCES[key]
            return {name: Path(name)}
        if row["kind"] == "roadmap":
            slug = key.removeprefix("roadmap:")
            if SLUG.fullmatch(slug) and row["domain"] == slug:
                name = f"roadmaps/{slug}.json"
                return {name: Path(name)}
        if row["kind"] == "conveyor" and key in CONVEYOR_SOURCES:
            return {name: Path(name) for name in CONVEYOR_SOURCES[key]}
        if row["kind"] == "course" and key in COURSE_SOURCES:
            return {name: Path(name) for name in COURSE_SOURCES[key]}
        if row["kind"] == "practice" and key in PRACTICE_SOURCES:
            return {name: Path(name) for name in PRACTICE_SOURCES[key]}
    raise ValueError(f"Unsupported review target: {key}")


def compile_reviews(root: Path, rows: list[dict]) -> dict:
    by_id = {row["id"]: row for row in rows}
    config = read_json(root / MANIFEST) if (root / MANIFEST).exists() else {"schema": 1, "reviews": {}}
    reviews = config.get("reviews")
    if config.get("schema") != 1 or not isinstance(reviews, dict) or set(reviews) - set(by_id):
        raise ValueError("Invalid review manifest or unknown Library material")
    url_statuses: dict[str, str] = {}
    link_date: str | None = None
    audit = config.get("link_audit")
    if audit is not None:
        if not isinstance(audit, str) or not AUDIT_NAME.fullmatch(audit):
            raise ValueError("Invalid link audit filename")
        report = read_json(root / REPORT_DIR / audit)
        link_date = date.fromisoformat(report["date_utc"]).isoformat()
        for record in report["destinations"]:
            for url in [record["url"], *record.get("references", [])]:
                url_statuses.setdefault(urldefrag(url)[0], record["status"])

    evidence = {}
    for key, row in by_id.items():
        if row["origin"] == "library":
            target = "build"
        else:
            statuses = {url_statuses.get(urldefrag(url)[0], "unknown") for url in row["links"].values()}
            target = "missing" if "missing" in statuses else (
                "http" if statuses == {"reachable"} else
                "source" if statuses <= {"reachable", "confirmed_by_source"} else "unchecked"
            )
        entry = {"link": target, "content": "pending", "run": "none", "effectiveness": "unmeasured"}
        review = reviews.get(key)
        if review is not None:
            if not isinstance(review, dict):
                raise ValueError(f"Invalid review record: {key}")
            external = row["origin"] == "external"
            sources = {} if external else _review_sources(key, row)
            examples = review.get("examples", [])
            if (not isinstance(examples, list) or
                    (examples and (external or row["kind"] != "skill")) or
                    not all(isinstance(item, str) and REVIEW_EXAMPLE.fullmatch(item) for item in examples) or
                    len(set(examples)) != len(examples)):
                raise ValueError(f"Invalid review example paths: {key}")
            if examples:
                base = sources["en"].parent
                sources.update({item: base / item for item in examples})
            required_hashes = {"editorial"} if external else set(sources)
            repo_report = review.get("report")
            if (not isinstance(repo_report, str) or not REPORT_NAME.fullmatch(repo_report)
                    or not (root / REPORT_DIR / repo_report).is_file()):
                raise ValueError(f"Missing review report: {key}")
            reviewed_on = date.fromisoformat(review["date"]).isoformat()
            hashes = review.get("sha256")
            if (not isinstance(hashes, dict) or set(hashes) != required_hashes
                    or not all(isinstance(d, str) and SHA256.fullmatch(d) for d in hashes.values())):
                raise ValueError(f"Invalid reviewed text hashes: {key}")
            run = review.get("run")
            effectiveness = review.get("effectiveness")
            scope = review.get("scope")
            if (run not in {"offline", "fixtures", "none"} or effectiveness not in {"regression", "unmeasured"}
                    or (run == "none" and effectiveness != "unmeasured") or (external and run != "none")
                    or not isinstance(scope, dict)
                    or set(scope) != {"en", "ru"} or not all(isinstance(s, str) and s.strip() for s in scope.values())):
                raise ValueError(f"Invalid evidence scope: {key}")
            current = editorial_hash(row) == hashes["editorial"] if external else all(
                (root / path).is_file() and text_hash(root / path) == hashes[name]
                for name, path in sources.items()
            )
            entry = {
                **entry, "content": "reviewed" if current else "stale",
                "run": run if current else "none",
                "effectiveness": effectiveness if current else "unmeasured",
                "date": reviewed_on, "report": repo_report, "scope": scope,
            }
        evidence[key] = entry

    return {
        "schema": 1, "link_date": link_date, "total": len(rows),
        "content_counts": dict(Counter(item["content"] for item in evidence.values())),
        "run_counts": dict(Counter(item["run"] for item in evidence.values())),
        "by_id": evidence,
    }
