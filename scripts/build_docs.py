#!/usr/bin/env python3
"""Agent Skills Library by ssrjkk. Generate the static catalog and learning site.

Pages:
  index.html          - landing with hero, dashboard, search, filters, cards
  skills/<name>.html  - a full page per skill
  domains/<name>.html - a page per domain listing its skills
  roadmaps.html       - roadmap tracks overview + one page per track
  guides.html         - full-text maps library + one page per guide
  hire.html           - open-to-work landing (career mode)
  conveyors.html      - prototype->production pipelines + one page per conveyor
  feed.xml            - Atom feed of maps and conveyors
"""

from __future__ import annotations

import functools
import html as html_lib
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://ssrjkk.github.io/agent-skills/"
REPO = "https://github.com/ssrjkk/agent-skills"

DOMAIN_COLORS = {
    "ai": "#8b5cf6",
    "backend": "#0ea5e9",
    "blockchain": "#f59e0b",
    "data": "#10b981",
    "database": "#14b8a6",
    "desktop": "#6366f1",
    "devops": "#f43f5e",
    "embedded": "#84cc16",
    "engineering": "#a855f7",
    "finance": "#eab308",
    "frontend": "#3b82f6",
    "gamedev": "#ef4444",
    "healthcare": "#06b6d4",
    "mobile": "#ec4899",
    "qa": "#22c55e",
    "security": "#dc2626",
    "design": "#f472b6",
    "communications": "#fb923c",
    "education": "#a3e635",
    "media": "#c084fc",
}

# IT roadmap tracks. Status is "soon" until real maps land.
# Shape is stable so future maps drop in without template changes:
# each track gets stages[] with title, items[], status per stage.
ROADMAP_TRACKS = [
    {"slug": "frontend", "name": "Frontend", "icon": "🖥️", "tagline": "React, Next.js, CSS, UI engineering", "status": "soon", "eta": "soon", "skills": 10, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "backend", "name": "Backend", "icon": "⚙️", "tagline": "APIs, frameworks, runtimes, realtime", "status": "soon", "eta": "soon", "skills": 14, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "mobile", "name": "Mobile", "icon": "📱", "tagline": "Flutter, SwiftUI, Kotlin, React Native", "status": "soon", "eta": "soon", "skills": 4, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "devops", "name": "DevOps", "icon": "🚀", "tagline": "Docker, K8s, CI/CD, observability", "status": "soon", "eta": "soon", "skills": 19, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "qa", "name": "QA", "icon": "🧪", "tagline": "Jest, Playwright, pytest, E2E", "status": "soon", "eta": "soon", "skills": 3, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "data", "name": "Data", "icon": "📊", "tagline": "Spark, Airflow, dbt, SQL, viz", "status": "soon", "eta": "soon", "skills": 7, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "database", "name": "Databases", "icon": "🗄️", "tagline": "Postgres, Redis, Mongo, vectors", "status": "soon", "eta": "soon", "skills": 8, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "ai", "name": "AI / LLM", "icon": "🤖", "tagline": "Agents, RAG, evals, prompt, MCP", "status": "soon", "eta": "soon", "skills": 15, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "security", "name": "Security", "icon": "🔒", "tagline": "OWASP, API security, secrets, OAuth", "status": "soon", "eta": "soon", "skills": 4, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "engineering", "name": "Engineering", "icon": "🏗️", "tagline": "Architecture, TDD, review, git", "status": "soon", "eta": "soon", "skills": 7, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "gamedev", "name": "GameDev", "icon": "🎮", "tagline": "Unity ECS, physics, gameplay", "status": "soon", "eta": "soon", "skills": 2, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "healthcare", "name": "Healthcare IT", "icon": "🏥", "tagline": "FHIR, HIPAA, integrations", "status": "soon", "eta": "soon", "skills": 2, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "finance", "name": "FinTech", "icon": "💹", "tagline": "Trading, risk, quant models", "status": "soon", "eta": "soon", "skills": 2, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "blockchain", "name": "Blockchain", "icon": "⛓️", "tagline": "ZK-proofs, protocols, dApps", "status": "soon", "eta": "soon", "skills": 1, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "desktop", "name": "Desktop", "icon": "🖥️", "tagline": "Electron, native apps", "status": "soon", "eta": "soon", "skills": 1, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "embedded", "name": "Embedded", "icon": "🔌", "tagline": "Rust embedded, firmware", "status": "soon", "eta": "soon", "skills": 1, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "design", "name": "Design", "icon": "🎨", "tagline": "Specs, diagrams, systems, taste", "status": "soon", "eta": "soon", "skills": 2, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "communications", "name": "Writing", "icon": "✍️", "tagline": "Humanize, no-slop, docs", "status": "soon", "eta": "soon", "skills": 0, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "education", "name": "Education", "icon": "🎓", "tagline": "Explain anything, onboarding", "status": "soon", "eta": "soon", "skills": 0, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
    {"slug": "media", "name": "Media / Slides", "icon": "📽️", "tagline": "Decks as code, visuals", "status": "soon", "eta": "soon", "skills": 0, "stages": ["Fundamentals", "Core", "Advanced", "Expert"]},
]

MODEL_REFERENCES = Path(__file__).resolve().parent.parent / "models" / "provider-references.json"

# Conveyor pipelines: conveyors/<slug>.json + prompts/<slug>[.ru].md -
# staged quality gates that turn an idea/prototype/MVP into a full product.
CONVEYORS_SUBDIR = "conveyors"
PROMPTS_SUBDIR = "prompts"

# Full-text maps shipped in roadmaps/guides/*.md. They are rendered into the
# site (guides.html + guides/<slug>.html) so every map is a real indexed page,
# not just a repo file — the portal principle: every stage pairs with an
# artifact a reader can open.
GUIDES_SUBDIR = "guides"

# Progressive competency tiers (devops-sre-portal-architect): numbered maps
# group into tiers; 00_* handbooks and the resume/career files stand apart.
# (tier key, EN label, RU label)
GUIDE_TIERS: list[tuple[str, str, str]] = [
    ("meta", "Handbook & Index", "Справочник и указатель"),
    ("foundation", "Foundation · Maps 01–03", "Фундамент · мапы 01–03"),
    ("cloud", "Cloud-Native & SRE · Maps 04–13", "Cloud-Native и SRE · мапы 04–13"),
    ("principal", "Principal & AI-Infra · Maps 14–20", "Principal и AI-Infra · мапы 14–20"),
    ("vibe", "Vibe-Coding & Portal · Maps 21–23", "Вайбкодинг и портал · мапы 21–23"),
    ("career", "Career & Portfolio", "Карьера и портфолио"),
]

# Map number → roadmap track slug (00_* and career files map to no track).
def _guide_track(number: int) -> str | None:
    if 1 <= number <= 20:
        return "devops"
    if number in (21, 22):
        return "frontend"
    if number == 23:
        return "education"
    return None


def _guide_tier(stem: str) -> str:
    m = re.match(r"^(\d+)_", stem)
    if not m:
        return "career" if "resume" in stem.lower() else "meta"
    n = int(m.group(1))
    if n == 0:
        return "meta"
    if n <= 3:
        return "foundation"
    if n <= 13:
        return "cloud"
    if n <= 20:
        return "principal"
    return "vibe"


# Roadmap live-state cache, refreshed by the builders that know the source
# dir (index, roadmaps). Subpage builders (skills/domains/guides) reuse it to
# keep the shared nav honest; None → keep the legacy "soon" styling.
RM_STATE: dict[str, int] | None = None


def _remember_rm_state(tracks: list[dict]) -> None:
    global RM_STATE
    live = sum(1 for t in tracks if t.get("status") == "live")
    RM_STATE = {"live": live, "total": len(tracks)}


def rm_nav_dot() -> str:
    """Honest nav badge: green 'live' when every track is live, amber 'soon'
    otherwise (or when the state is unknown, e.g. isolated page builds)."""
    if RM_STATE and RM_STATE["total"] > 0 and RM_STATE["live"] == RM_STATE["total"]:
        return '<span class="live-dot">live</span>'
    return '<span class="soon-dot" data-i18n="soon">soon</span>'


def rm_cta_pill() -> str:
    """Honest hero/tab pill: real live counts instead of a hardcoded 'soon'."""
    if RM_STATE and RM_STATE["total"] > 0 and RM_STATE["live"] == RM_STATE["total"]:
        return f'<span class="live-pill">all {RM_STATE["total"]} live</span>'
    if RM_STATE and RM_STATE.get("live"):
        soon = RM_STATE["total"] - RM_STATE["live"]
        return f'<span class="soon-pill">{RM_STATE["live"]} live · {soon} soon</span>'
    return '<span class="soon-pill" data-i18n="soon">soon</span>'


def rm_tier_label(en: str, ru: str) -> str:
    """Bilingual tier/label pair using the data-slang-body mechanism."""
    return (
        f'<span lang="en" data-slang-body="en">{esc(en)}</span>'
        f'<span lang="ru" data-slang-body="ru" hidden>{esc(ru)}</span>'
    )


def guide_language(guide: dict) -> str:
    """Current guides carry their source language, not the UI preference."""
    return "ru" if re.search(r"[А-Яа-яЁё]", guide["title"] + " " + guide["excerpt"]) else "en"


def guide_card_html(g: dict, href_prefix: str = GUIDES_SUBDIR + "/") -> str:
    """One guide card. Cards are anchors, so the track chip must be a span:
    nested <a> makes browsers split the card around the inner anchor."""
    num = f"{g['number']:02d}" if g["number"] is not None else "✦"
    track_chip = f'<span class="rm-chip">{esc(g["track"])}</span>' if g["track"] else ""
    title_attr = esc((g["title"] + " " + (g["track"] or "")).lower())
    content_lang = guide_language(g)
    return (
        f'<a class="guide-card" href="{href_prefix}{esc(g["slug"])}.html" hreflang="{content_lang}" data-title="{title_attr}">'
        f'<span class="guide-num">{num}</span>'
        f'<span class="guide-card-title" lang="{content_lang}">{esc(g["title"])}</span>'
        f'<span class="guide-card-excerpt" lang="{content_lang}">{esc(g["excerpt"])}</span>'
        f'<span class="guide-card-meta">{track_chip}<span class="rm-chip">{content_lang.upper()}</span>'
        f'<span class="guide-words" data-i18n="words_n" data-n="{g["words"]}">~{g["words"]} words</span></span>'
        "</a>"
    )


def rm_soon_hero(live: int, soon: int) -> str:
    """Server-rendered fallback for the rm_s headline (data-i18n re-renders
    it client-side; crawlers and no-JS readers must also see the truth)."""
    if soon == 0 and live > 0:
        return f"all {live} live"
    return "soon everywhere"


# ---------------------------------------------------------------------------
# Guides (roadmaps/guides/*.md → site pages)


_MD_INLINE = re.compile(
    r"`(?P<code>[^`\n]+)`|\*\*(?P<bold>[^*\n]+)\*\*|"
    r"\[(?P<label>[^\[\]\n]+)\]\((?P<url>[^\s()<>]+)\)"
)


def md_inline(text: str, example_links: dict[str, str] | None = None) -> str:
    """Render a small inline Markdown dialect. Escape all user-controlled text once.

    Pattern branches cannot re-interpret rendered HTML or format inside inline code.
    Links outside HTTP(S) and same-page fragments stay visible as literal text.
    """
    parts: list[str] = []
    cursor = 0
    for token in _MD_INLINE.finditer(text):
        parts.append(esc(text[cursor:token.start()]))
        code, bold, label, url = token.group("code", "bold", "label", "url")
        if url is not None and example_links is not None:
            url = example_links.get(url, url)
        if code is not None:
            parts.append(f"<code>{esc(code)}</code>")
        elif bold is not None:
            parts.append(f"<strong>{esc(bold)}</strong>")
        elif url is not None and label is not None and url.startswith(("https://", "http://", "#")):
            parts.append(f'<a href="{esc(url)}" rel="noopener">{esc(label)}</a>')
        else:
            parts.append(esc(token.group()))
        cursor = token.end()
    parts.append(esc(text[cursor:]))
    return "".join(parts)


def render_guide_markdown(body: str) -> str:
    """Renderer for the guide markdown dialect: fences, headings, lists,
    task lists, tables, hr, quotes, paragraphs. Everything is escaped;
    structure tags are generated, never taken from input."""
    out: list[str] = []
    in_fence = False
    fence_lines: list[str] = []
    list_mode: str | None = None  # None | 'ul' | 'ol' | 'task'
    para: list[str] = []

    def close_list() -> None:
        nonlocal list_mode
        if list_mode == "ol":
            out.append("</ol>")
        elif list_mode is not None:
            out.append("</ul>")
        list_mode = None

    def close_para() -> None:
        nonlocal para
        if para:
            out.append(f"<p>{md_inline(' '.join(para))}</p>")
            para = []

    def flush_pending() -> None:
        close_para()
        close_list()

    lines = body.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            flush_pending()
            if not in_fence:
                in_fence = True
                fence_lines = []
            else:
                in_fence = False
                code = esc("\n".join(fence_lines))
                out.append(
                    f'<div class="codeblock"><pre class="code"><code>{code}</code></pre>'
                    f'<button class="copy-btn code-copy" onclick="copyText(this.parentNode.querySelector(\'code\').textContent)">copy</button></div>'
                )
            i += 1
            continue
        if in_fence:
            fence_lines.append(line)
            i += 1
            continue
        if not stripped:
            flush_pending()
            i += 1
            continue
        # tables: consecutive |...| rows; the ---|--- row is the separator
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?[\s:|-]+\|[\s:|]*$", lines[i + 1].strip()):
            flush_pending()
            rows: list[list[str]] = []
            header = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head = "".join(f"<th>{md_inline(c)}</th>" for c in header)
            body_rows = "".join(
                "<tr>" + "".join(f"<td>{md_inline(c)}</td>" for c in r) + "</tr>" for r in rows
            )
            out.append(f'<div class="md-table"><table><thead><tr>{head}</tr></thead><tbody>{body_rows}</tbody></table></div>')
            continue
        if stripped.startswith("### "):
            flush_pending()
            out.append(f"<h3>{md_inline(stripped[4:])}</h3>")
            i += 1
            continue
        if stripped.startswith("## "):
            flush_pending()
            out.append(f"<h2>{md_inline(stripped[3:])}</h2>")
            i += 1
            continue
        if stripped == "---":
            flush_pending()
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith(">"):
            flush_pending()
            out.append(f"<blockquote>{md_inline(stripped.lstrip('> '))}</blockquote>")
            i += 1
            continue
        task = re.match(r"^- \[( |x|X)\] (.*)$", stripped)
        if task:
            if list_mode not in ("task", "ul"):
                close_para()
                if list_mode == "ol":
                    out.append("</ol>")
                elif list_mode is not None:
                    out.append("</ul>")
                out.append('<ul class="task-list">')
                list_mode = "task"
            checked = " checked" if task.group(1).lower() == "x" else ""
            out.append(f'<li class="task"><input type="checkbox" disabled{checked}> {md_inline(task.group(2))}</li>')
            i += 1
            continue
        if stripped.startswith("- "):
            if list_mode not in ("ul", "task"):
                flush_pending()
                out.append("<ul>")
                list_mode = "ul"
            elif list_mode == "task":
                out.append("</ul>")
                out.append("<ul>")
                list_mode = "ul"
            out.append(f"<li>{md_inline(stripped[2:])}</li>")
            i += 1
            continue
        ordered = re.match(r"^(\d+)\. (.*)$", stripped)
        if ordered:
            if list_mode != "ol":
                flush_pending()
                out.append("<ol>")
                list_mode = "ol"
            out.append(f"<li>{md_inline(ordered.group(2))}</li>")
            i += 1
            continue
        para.append(stripped)
        i += 1
    flush_pending()
    return "\n".join(out)


@functools.lru_cache(maxsize=4)
def _load_guides_cached(root: str) -> tuple[tuple[str, str, str, str, int | None, str, int], ...]:
    """(slug, title, tier, track, number, excerpt, words) per guide file."""
    gdir = Path(root) / "roadmaps" / GUIDES_SUBDIR
    guides: list[tuple[str, str, str, str, int | None, str, int]] = []
    if not gdir.is_dir():
        return ()
    for path in sorted(gdir.glob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"warning: cannot read guide {path.name}: {e}", file=sys.stderr)
            continue
        title = path.stem
        body_lines = text.splitlines()
        for ln in body_lines:
            if ln.startswith("# "):
                title = ln[2:].strip()
                break
        excerpt = next((ln.strip() for ln in body_lines[1:] if ln.strip() and not ln.startswith("#")), "")
        # plain-text excerpt: strip task-list prefixes and inline markdown
        if excerpt.startswith("- [") and len(excerpt) >= 7 and excerpt[4] == "]":
            excerpt = excerpt[6:].strip()
        excerpt = excerpt.replace("**", "").replace("`", "").strip()
        while excerpt.startswith("*"):
            excerpt = excerpt[1:].strip()
        if len(excerpt) > 160:
            excerpt = excerpt[:157] + "…"
        m = re.match(r"^(\d+)", path.stem)
        number = int(m.group(1)) if m else None
        guides.append(
            (
                path.stem,
                title,
                _guide_tier(path.stem),
                _guide_track(number) if number else None,
                number,
                excerpt,
                len(text.split()),
            )
        )
    # handbooks (00_*) first, then numbered maps, career files last
    guides.sort(key=lambda g: (2 if g[4] is None else (0 if g[4] == 0 else 1), g[4] or 0, g[0]))
    return tuple(guides)


def load_guides(source_dir: Path | None = None) -> list[dict]:
    root = source_dir or Path(__file__).resolve().parent.parent
    return [
        {"slug": s, "title": t, "tier": tier, "track": track, "number": n, "excerpt": ex, "words": w,
         "language": guide_language({"title": t, "excerpt": ex})}
        for s, t, tier, track, n, ex, w in _load_guides_cached(str(root))
    ]


def searchable_guides(source_dir: Path | None = None) -> list[dict]:
    """Keep direct portfolio documents out of downloadable learning search data."""
    return [guide for guide in load_guides(source_dir) if not guide["slug"].casefold().startswith("resume")]


def esc(s: str) -> str:
    return html_lib.escape(s, quote=True)


def json_for_script(data: object) -> str:
    """JSON safe to inline inside <script>: quotes stay raw (browsers do NOT
    decode HTML entities in classic scripts), < becomes \\u003c so a future
    track containing </script> can never break out of the block."""
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def read_catalog(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def skill_metrics(path_str: str) -> dict:
    en_path = Path(path_str)
    if not en_path.exists():
        return {"score": 0, "lines": 0, "blocks": 0, "sections": 0, "preview": ""}
    try:
        text = en_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"warning: cannot read {en_path}: {e}", file=sys.stderr)
        return {"score": 0, "lines": 0, "blocks": 0, "sections": 0, "preview": ""}
    lines = text.count("\n") + 1
    blocks = text.count("```") // 2
    sections = text.count("\n## ")
    # extract a code preview: first fenced block, up to 6 lines
    m = re.search(r"```[a-zA-Z0-9]*\n(.*?)```", text, re.DOTALL)
    preview = ""
    if m:
        code = m.group(1)
        preview = "\n".join(code.splitlines()[:6])
    score = 100
    if blocks < 4:
        score -= 10
    if lines < 90:
        score -= 10
    if sections < 7:
        score -= 5
    return {"score": max(0, score), "lines": lines, "blocks": blocks, "sections": sections, "preview": preview}


def skill_search_text(skill_path: Path) -> str:
    """Extract a searchable plain-text blob from a SKILL.md: headings, bullet
    lines, and prose (code fences excluded) so search matches skill content."""
    try:
        text = skill_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""
    parts = text.split("---", 2)
    body = parts[2] if len(parts) >= 3 else text
    out = []
    in_fence = False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        s = line.strip()
        if not s:
            continue
        s = re.sub(r"^#{1,6}\s+", "", s)
        s = re.sub(r"^[-*]\s+", "", s)
        s = re.sub(r"^>\s?", "", s)
        if len(s) > 3:
            out.append(s.lower())
    return " ".join(out)


def load_all(path: Path, jobs: int | None = None) -> tuple[dict, dict, dict]:
    data = read_catalog(path)
    meta = data["metadata"]
    skills = data["skills"]
    # Edge case: duplicate names (keep first, deterministic) and nameless entries.
    seen: set[str] = set()
    unique: list = []
    for s in skills:
        name = s.get("name")
        if not name:
            print("warning: catalog entry without name skipped", file=sys.stderr)
            continue
        if name in seen:
            print(f"warning: duplicate skill {name!r} ignored (keeping first)", file=sys.stderr)
            continue
        seen.add(name)
        unique.append(s)
    skills = unique
    # Metrics are per-file I/O: parallelize so 1000+ skills still build fast.
    # executor.map preserves input order; results keyed by name (unique here).
    workers = jobs or min(8, os.cpu_count() or 4)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        computed = list(ex.map(lambda s: skill_metrics(s["path"]), skills))
    metrics = {s["name"]: m for s, m in zip(skills, computed, strict=True)}
    by_category: dict[str, list] = {}
    for s in skills:
        by_category.setdefault(s["category"], []).append(s)
    return meta, skills, metrics


THEME_BOOTSTRAP = """<script>(function(){var t;try{t=localStorage.getItem('theme')}catch(e){}if(!t){try{t=sessionStorage.getItem('theme')}catch(e){}}if(t==='light'||t==='dark')document.documentElement.dataset.siteTheme=t})();</script>"""


def page_head(
    title: str,
    desc: str,
    canonical: str,
    extra: str = "",
    css_path: str = "../style.css",
    nav_index: str = "../index.html",
    lang_attr: str = "en",
    system_fonts: bool = False,
) -> str:
    root = "" if nav_index == "index.html" else "../"
    roadmaps_href = f"{root}roadmaps.html"
    guides_href = f"{root}guides.html"
    hire_href = f"{root}hire.html"
    conveyors_href = f"{root}conveyors.html"
    fonts = "" if system_fonts else """  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">"""
    initial_hire = "Hire me" if system_fonts else "Hire"
    body_class = ' class="catalog-system-fonts"' if system_fonts else ""
    theme_bootstrap = THEME_BOOTSTRAP if system_fonts else ""
    skip_href = f"{nav_index}#catalog" if system_fonts else "#main-content"
    skip_label = "Skip to catalog" if system_fonts else "Skip to content"
    skip_key = "skip" if system_fonts else "skip_content"
    content_attrs = ' id="main-content" role="main" tabindex="-1"'
    extra_markup = f"  {extra}\n" if extra else "\n"
    author_meta = '\n  <meta name="author" content="ssrjkk">' if system_fonts else ""
    nav_routes = f"""        <a class="nav-link" href="{nav_index}#catalog" data-i18n="nav_catalog">Catalog</a>
        <a class="nav-link nav-hot" href="{roadmaps_href}"><span data-i18n="nav_roadmaps">Roadmaps</span>{rm_nav_dot()}</a>
        <a class="nav-link" href="{guides_href}" data-i18n="nav_guides">Guides</a>
        <a class="nav-link" href="{conveyors_href}" data-i18n="nav_conveyors">Conveyors</a>
        <a class="nav-link nav-hot" href="{hire_href}" data-i18n="nav_hire">{initial_hire}</a>
        <a class="nav-link" href="{nav_index}#stats" data-i18n="nav_stats">Stats</a>
        <a class="nav-link" href="{nav_index}#how" data-i18n="nav_how">How&nbsp;it&nbsp;works</a>
        <a class="nav-link" href="{REPO}">GitHub</a>
        <a class="nav-link" href="https://t.me/ssrjkk_bot">Telegram</a>
"""
    compact_menu = (
        f'<details class="matrix-nav-menu"><summary aria-label="Menu" data-i18n-aria="matrix_menu">☰</summary>'
        f'<div class="matrix-nav-panel">{nav_routes}</div></details>' if system_fonts else ''
    )
    return f"""<!DOCTYPE html>
<html lang="{lang_attr}">
<head>
  <meta charset="UTF-8">{theme_bootstrap}
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{canonical}">
  <meta name="theme-color" content="#0b0f0a">{author_meta}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Agent Skills Library">
  <meta property="og:locale" content="en_US">
  <meta property="og:locale:alternate" content="ru_RU">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{REPO}/raw/main/.github/site-preview.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <meta name="twitter:image" content="{REPO}/raw/main/.github/site-preview.png">
  <link rel="alternate" type="application/atom+xml" href="{BASE}feed.xml">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 96 96%22><rect x=%224%22 y=%224%22 width=%2288%22 height=%2288%22 rx=%2222%22 fill=%22%230e140d%22 stroke=%22%237dff4a%22 stroke-opacity=%22.45%22 stroke-width=%223%22/><polyline points=%2227,33 48,43 69,33%22 fill=%22none%22 stroke=%22%237dff4a%22 stroke-width=%227%22 stroke-linecap=%22round%22 stroke-linejoin=%22round%22/><polyline points=%2227,49 48,59 69,49%22 fill=%22none%22 stroke=%22%2300ffd1%22 stroke-width=%227%22 stroke-linecap=%22round%22 stroke-linejoin=%22round%22/><polyline points=%2227,65 48,75 69,65%22 fill=%22none%22 stroke=%22%237dff4a%22 stroke-opacity=%22.55%22 stroke-width=%227%22 stroke-linecap=%22round%22 stroke-linejoin=%22round%22/></svg>">
{fonts}
  <link rel="stylesheet" href="{css_path}">
{extra_markup}</head>
<body data-theme="dark"{body_class}>
  <div class="bg-glow" aria-hidden="true"><span class="orb orb-a"></span><span class="orb orb-b"></span><span class="orb orb-c"></span></div>
  <a class="skip-link" href="{skip_href}" data-i18n="{skip_key}">{skip_label}</a>
  <nav class="nav">
    <div class="nav-inner">
      <a class="nav-brand" href="{nav_index}"><span class="nav-logo"><svg viewBox="0 0 96 96" aria-hidden="true"><rect x="4" y="4" width="88" height="88" rx="22" fill="#0e140d" stroke="#7dff4a" stroke-opacity=".45" stroke-width="3"/><polyline points="27,33 48,43 69,33" fill="none" stroke="#7dff4a" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><polyline points="27,49 48,59 69,49" fill="none" stroke="#00ffd1" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><polyline points="27,65 48,75 69,65" fill="none" stroke="#7dff4a" stroke-opacity=".55" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg></span><span class="nav-name">Agent&nbsp;Skills</span></a>
      <div class="nav-right">
{nav_routes}        <button class="lang-toggle" onclick="toggleLang()" aria-label="Switch language">РУ</button>
        <button class="theme-toggle" onclick="toggleTheme()" aria-label="Toggle theme">🌙</button>
{compact_menu}      </div>
    </div>
  </nav>
  <div class="container"{content_attrs}>
"""


def page_foot(js_path: str = "../site.js") -> str:
    return f"""  </div>
  <button class="back-top" id="back-top" onclick="window.scrollTo({{top:0,behavior:'smooth'}})" aria-label="Back to top" data-i18n-aria="back_top" hidden>↑</button>
  <div class="toast" id="toast" role="status" aria-live="polite"></div>
  <script src="{js_path}"></script>
</body>
</html>"""


def rm_statuses(tracks: list[dict]) -> tuple[int, int]:
    """(live, soon) track counts — keeps hero claims honest per build."""
    live = sum(1 for t in tracks if t.get("status") == "live")
    return live, len(tracks) - live


def build_index_html(catalog_path: Path, output_dir: Path, jobs: int | None = None) -> str:
    source_dir = catalog_path.parent
    meta, skills, metrics = load_all(catalog_path, jobs=jobs)
    has_academy = (source_dir / "academy" / "qa.json").is_file()
    academy_cta = (
        '<a class="btn-primary" href="academy/index.html" data-academy-entry="academy/index.ru.html" data-i18n="learn_start">Start learning →</a>'
        if has_academy else ""
    )
    academy_library = (
        '<a href="academy/library.html" data-academy-entry="academy/library.ru.html" data-i18n="learn_library">Learning library</a>'
        if has_academy else ""
    )

    # Read source content next to the catalog, not relative to the build target.
    tracks = load_roadmap_tracks(source_dir)
    rm_live, rm_soon = rm_statuses(tracks)
    _remember_rm_state(tracks)
    guides = searchable_guides(source_dir)
    guides_n = len(guides)
    conveyors = load_conveyors(source_dir)
    prompt_owner: dict[str, str] = {}
    for c in conveyors:
        for stage in c["stages"]:
            for slug in stage.get("prompts", []):
                prompt_owner.setdefault(slug, c["slug"])
    doc_anchor_parts = []
    for g in guides:
        blob = md_search_blob(source_dir / "roadmaps" / "guides" / f"{g['slug']}.md", 260)
        title_esc = esc(g["title"])
        href = f"guides/{esc(g['slug'])}.html"
        doc_anchor_parts.append(
            f'<a class="doc-hit" data-search="{esc((g["title"] + " " + blob).lower())}" href="{href}">🗺️ {title_esc}</a>')
    for c in conveyors:
        blob = (c["name"] + " " + c.get("tagline", "")).lower()
        href = f"conveyors/{esc(c['slug'])}.html"
        doc_anchor_parts.append(
            f'<a class="doc-hit" data-search="{esc(blob)}" href="{href}">🏭 {esc(c["name"])}</a>')
        for slug in c.get_stage_prompts() if False else [sp for st in c["stages"] for sp in st.get("prompts", [])]:
            pblob = md_search_blob(source_dir / "prompts" / f"{slug}.md", 260)
            phref = f"conveyors/{esc(c['slug'])}.html"
            doc_anchor_parts.append(
                f'<a class="doc-hit" data-search="{esc((slug + " " + pblob).lower())}" href="{phref}">📝 {esc(slug)}</a>')
    doc_anchor = "".join(doc_anchor_parts)

    def _index_rm_links(t: dict) -> str:
        links = [f'<a class="btn-ghost" href="roadmaps/{esc(t["slug"])}.html"><span data-i18n="open_map">Open full map →</span></a>']
        if t.get("catalog_domain"):
            links.append(f'<a class="btn-ghost" href="domains/{esc(t["catalog_domain"])}.html"><span data-i18n="rel_skills">Related skills →</span></a>')
        return "".join(links)

    rm_tabs_html = "".join(
        f'<button class="rm-tab{" active" if i == 0 else ""}" data-track="{esc(t["slug"])}" aria-pressed="{str(i == 0).lower()}" '
        f'style="--dc:{DOMAIN_COLORS.get(t["slug"], "#64748b")}" '
        f"onclick=\"showTrack('{esc(t['slug'])}', this)\">{esc(t['icon'])} {esc(t['name'])}"
        f'{rm_status_pill(t.get("status", "soon"))}</button>'
        for i, t in enumerate(tracks)
    )
    stages0 = "".join(
        f'<div class="rm-stage"><h3>{rm_text_pair(s["checkpoint"]["title"])}</h3>'
        f'<p>{rm_text_pair(s["checkpoint"]["deliverable"])}</p></div>' if s.get("checkpoint") else rm_stage_html(s)
        for s in tracks[0]["stages"]
    )
    guides_sections_html = "".join(
        f'<section class="tier-head"><h2>{rm_tier_label(tier_en, tier_ru)}</h2>'
        f'<div class="guide-grid">{"".join(guide_card_html(g) for g in guides if g["tier"] == tier_key)}</div></section>'
        for tier_key, tier_en, tier_ru in GUIDE_TIERS
        if any(g["tier"] == tier_key for g in guides)
    )

    model_refs = json.loads(MODEL_REFERENCES.read_text(encoding="utf-8"))
    models_badges = "".join(
        f'<a class="model-badge" href="{esc(ref["url"])}">{esc(ref["label"])}</a>'
        for ref in model_refs["references"]
    )

    by_category: dict[str, list] = {}
    for s in skills:
        by_category.setdefault(s["category"], []).append(s)

    domain_pills = []
    for domain in sorted(by_category):
        color = DOMAIN_COLORS.get(domain, "#64748b")
        domain_pills.append(
            f'<button class="pill" data-domain="{esc(domain)}" style="--dc:{color}" onclick="filterByDomain(this.getAttribute(\'data-domain\'), this)">'
            f'{esc(domain)}<span class="pill-count">{len(by_category[domain])}</span></button>'
        )

    # dashboard bars by domain
    max_count = max(len(v) for v in by_category.values()) if by_category else 1
    dash_rows = []
    for domain in sorted(by_category, key=lambda d: -len(by_category[d])):
        color = DOMAIN_COLORS.get(domain, "#64748b")
        n = len(by_category[domain])
        pct = int(n / max_count * 100)
        dash_rows.append(
            f'<div class="dash-row"><span class="dash-name">{esc(domain)}</span>'
            f'<div class="dash-bar"><div class="dash-fill" style="width:{pct}%;background:{color}"></div></div>'
            f'<span class="dash-count">{n}</span></div>'
        )

    cards = []
    for s in sorted(skills, key=lambda x: (-metrics[x["name"]]["score"], x["category"], x["name"])):
        color = DOMAIN_COLORS.get(s["category"], "#64748b")
        tags = s.get("tags", [])[:3]
        tag_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in tags)
        ru_badge = '<span class="ru-badge">RU</span>' if s.get("has_ru") else ""
        m = metrics[s["name"]]
        score = m["score"]
        bar_color = "#22c55e" if score >= 95 else "#f59e0b" if score >= 85 else "#ef4444"
        preview = esc(m["preview"])
        preview_html = f'<pre class="card-code"><code>{preview}</code></pre>' if preview else ""
        cards.append(
            f'<article class="card" data-name="{esc(s["name"].lower())}" '
            f'data-domain="{esc(s["category"].lower())}" data-score="{score}" '
            f'data-tags=\'{esc(" ".join(s.get("tags", [])).lower())}\'>'
            f'<div class="card-top"><a class="card-name card-link" href="skills/{esc(s["name"])}.html">'
            f'{esc(s["name"])}</a><span class="card-top-right">{ru_badge}'
            f'<button class="card-copy" type="button" title="Copy skill path" data-i18n-aria="copy_path"'
            f' aria-label="Copy skill path" onclick="copyBtn(this,this.dataset.path)"'
            f' data-path=".claude/skills/{esc(s["category"])}/{esc(s["name"])}">⧉</button></span></div>'
            f'<div class="card-desc">{esc(s["description"])}</div>'
            f'{preview_html}'
            f'<div class="card-score"><div class="score-row"><span data-i18n="quality" title="Automated structure check, not a technical review">Structure</span><strong>{score}%</strong></div>'
            f'<div class="bar"><div class="bar-fill" style="width:{score}%;background:{bar_color}"></div></div></div>'
            f'<div class="card-meta"><span>{m["blocks"]} blocks</span><span>{m["sections"]} sections</span><span>{m["lines"]} lines</span></div>'
            f'<div class="card-tags">{tag_html}</div>'
            f'<div class="card-domain" style="--domain-accent:{color}">{esc(s["category"])}</div>'
            "</article>"
        )

    ordered_skill_names = sorted(s["name"] for s in skills)
    sample_skill = "pytest" if "pytest" in ordered_skill_names else next(iter(ordered_skill_names), "")
    sample_command = (f"agent-skills export --name {sample_skill} --target portable-{sample_skill}-en --language en"
                      if sample_skill else "No skills to export")
    install_options = "".join(
        f'<option value="{esc(name)}"{" selected" if name == sample_skill else ""}>{esc(name)}</option>'
        for name in ordered_skill_names
    )

    html_doc = page_head(
        f"Agent Skills Library — {meta['total_skills']} curated bilingual skills",
        f"{meta['total_skills']} curated bilingual (EN + RU) skills in the universal Agent Skills format for Claude Code, OpenCode, Cursor, Windsurf and other tools that support the Agent Skills format.",
        BASE,
        '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebSite","name":"Agent Skills Library","url":"' + BASE + '"}</script>',
        css_path="style.css",
        nav_index="index.html",
        system_fonts=True,
    ) + f"""
    <header class="hero matrix-hero reveal in">
      <div class="matrix-grid">
        <div class="matrix-intro">
          <p class="matrix-kicker"><span aria-hidden="true">[ // ]</span> <span data-i18n="matrix_kicker">Field manual for coding agents</span></p>
          <h1>Agent Skills <span class="gradient">Library</span></h1>
          <p class="hero-sub" data-i18n="hero_sub" data-i18n-html>Give your coding agent a playbook. Find bilingual instructions you can read, reuse or practice in the Academy.</p>
          <div class="hero-cta">
            {academy_cta}
            <a class="{'btn-ghost' if has_academy else 'btn-primary'}" href="#catalog" id="matrix-browse" data-i18n="browse">Browse skills ↓</a>
          </div>
        </div>
        <section class="matrix-console" aria-labelledby="matrix-console-title">
          <div class="matrix-console-bar">
            <h2 id="matrix-console-title" data-i18n="matrix_console">Skill terminal</h2>
            <span class="matrix-signal"><i aria-hidden="true"></i>EN / RU</span>
          </div>
          <form class="matrix-form" id="matrix-search-form" action="index.html#catalog" method="get" role="search" data-i18n-aria="matrix_find" aria-label="Find a skill">
            <label for="matrix-search" data-i18n="matrix_find">Find a skill</label>
            <div class="matrix-query">
              <span aria-hidden="true">$</span>
              <input type="search" name="q" id="matrix-search" data-i18n-ph="matrix_placeholder" placeholder="e.g. pytest, docker, RAG" maxlength="120" autocomplete="off">
              <button type="submit" data-i18n="matrix_go">Search</button>
            </div>
            <noscript><p><a href="#catalog">Browse the offline catalog · Каталог без JavaScript</a></p></noscript>
          </form>
          <div class="matrix-console-foot">
            <p><strong>{meta["total_skills"]}</strong> <span data-i18n="st_skills">Skills</span> <span aria-hidden="true">/</span> <strong>{len(meta["domains"])}</strong> <span data-i18n="st_dom">Domains</span></p>
            {'<a href="skills/pytest.html" class="matrix-first-skill"><span data-i18n="matrix_first">Try a tested lesson</span> <code>pytest</code><span aria-hidden="true"> ↗</span></a>' if any(s["name"] == "pytest" for s in skills) else ''}
          </div>
        </section>
      </div>
      <div class="matrix-directory">
        <div class="hero-destinations">
          <span data-i18n="learn_explore">Explore</span>
          <a href="roadmaps.html" data-i18n="rm_t">IT Roadmaps</a>
          {academy_library}
          {'<a href="academy/library.html#verification" data-academy-entry="academy/library.ru.html#verification" data-i18n="matrix_verification">Verification log</a>' if has_academy else ''}
          <a href="guides.html"><span data-i18n="nav_guides">Guides</span> · {guides_n} maps →</a>
          {'<a href="skills/margins.html">In the Margins</a>' if any(s["name"] == "margins" for s in skills) else ''}
          <a href="{REPO}/blob/main/README.md#install-from-a-reviewed-git-revision" data-i18n="matrix_sdk">SDK install</a>
          <a href="hire.html" data-i18n="hire_cta">Hire me →</a>
        </div>
        <details class="matrix-compat">
          <summary data-i18n="matrix_models">Model compatibility</summary>
          <div class="hero-models">{models_badges} <a class="model-badge" href="{REPO}/blob/main/.claude/MODELS.md" data-i18n="model_guide">Compatibility notes ↗</a></div>
        </details>
      </div>
    </header>

    <section class="how reveal tab-panel" id="how" data-panel="how" aria-label="How it works">
      <h2><span data-i18n="how_t">How it works</span> <span class="h-sub" data-i18n="how_s">— 3 steps, 30 seconds</span></h2>
      <div class="how-grid">
        <div class="how-card"><span class="how-num">01</span><h3 data-i18n="f1t">Find</h3><p data-i18n="f1d">Search by task, domain or tag. Every card shows quality, blocks and RU badge.</p></div>
        <div class="how-card"><span class="how-num">02</span><h3 data-i18n="f2t">Copy</h3><p data-i18n="f2d">One click copies the skill path or install command for your agent.</p></div>
        <div class="how-card"><span class="how-num">03</span><h3 data-i18n="f3t">Ship</h3><p data-i18n="f3d" data-i18n-html>Paste <code>SKILL.md</code> into context. Validate with <code>agent-skills validate</code>.</p></div>
      </div>
    </section>

    <section class="stats" aria-label="Library statistics">
      <div class="stat"><span class="stat-num" data-count="{meta["total_skills"]}">{meta["total_skills"]}</span><span class="stat-label" data-i18n="st_skills">Skills</span></div>
      <div class="stat"><span class="stat-num" data-count="{meta["total_ru"]}">{meta["total_ru"]}</span><span class="stat-label" data-i18n="st_ru">Russian</span></div>
      <div class="stat"><span class="stat-num" data-count="{len(meta["domains"])}">{len(meta["domains"])}</span><span class="stat-label" data-i18n="st_dom">Domains</span></div>
      <div class="stat"><span class="stat-num">{guides_n}</span><span class="stat-label" data-i18n="nav_guides">Guides</span></div>
    </section>

    <nav class="tabs reveal in" aria-label="Site sections" data-i18n-aria="section_nav">
      <button class="tab-btn active" data-tab="catalog" type="button" aria-pressed="true" onclick="showTab('catalog')"><span data-i18n="nav_catalog">Catalog</span><span class="tab-count">{meta["total_skills"]}</span></button>
      <button class="tab-btn" data-tab="roadmaps" type="button" aria-pressed="false" onclick="showTab('roadmaps')"><span data-i18n="nav_roadmaps">Roadmaps</span><span class="tab-count live">{rm_live}/{rm_live + rm_soon}</span></button>
      <button class="tab-btn" data-tab="guides" type="button" aria-pressed="false" onclick="showTab('guides')"><span data-i18n="nav_guides">Guides</span><span class="tab-count">{guides_n}</span></button>
      <button class="tab-btn" data-tab="stats" type="button" aria-pressed="false" onclick="showTab('stats')"><span data-i18n="nav_stats">Stats</span></button>
      <button class="tab-btn" data-tab="how" type="button" aria-pressed="false" onclick="showTab('how')"><span data-i18n="nav_how">How it works</span></button>
      <button class="tab-btn" data-tab="install" type="button" aria-pressed="false" onclick="showTab('install')"><span data-i18n="tab_install">Install</span></button>
    </nav>

    <section class="install reveal tab-panel" id="install" data-panel="install">
      <div class="install-header"><h2><span data-i18n="inst_t">Install a skill</span> <span class="h-sub" data-i18n="inst_s">— export a portable file</span></h2></div>
      <p class="install-prereq"><span data-i18n="install_prereq">First,</span> <a href="{REPO}/blob/main/README.md#install-from-a-reviewed-git-revision" data-readme-en="{REPO}/blob/main/README.md#install-from-a-reviewed-git-revision" data-readme-ru="{REPO}/blob/main/README.ru.md#установка-навыков" data-i18n="install_sdk">set up the SDK from a reviewed revision</a>.</p>
      <div class="search-row install-choices">
        <label><span data-i18n="install_skill">Skill</span> <select id="install-skill" class="sort">{install_options}</select></label>
        <label><span data-i18n="install_language">Language</span>
          <select id="install-language" class="sort"><option value="en">English</option><option value="ru">Русский</option></select>
        </label>
      </div>
      <div class="agent-tabs" role="group" aria-label="Target agent" data-i18n-aria="target_agent">
        <button class="agent-tab active" aria-pressed="true" onclick="showAgent('claude', this)">Claude Code</button>
        <button class="agent-tab" aria-pressed="false" onclick="showAgent('opencode', this)">OpenCode</button>
        <button class="agent-tab" aria-pressed="false" onclick="showAgent('cursor', this)">Cursor</button>
        <button class="agent-tab" aria-pressed="false" onclick="showAgent('windsurf', this)">Windsurf</button>
      </div>
      <div class="install-box">
        <code id="agent-cmd">{esc(sample_command)}</code>
        <button class="copy-btn" onclick="copyText(document.getElementById('agent-cmd').textContent)" data-i18n="copy">copy</button>
      </div>
      <p class="install-prereq"><span data-i18n="install_copy">After inspecting the exported skill, copy its directory into the project skills folder:</span>
        <code id="install-destination">.claude/skills/{esc(sample_skill)}/</code>
        <span data-i18n="install_no_replace">The export does not modify your agent settings.</span></p>
      <div class="install-links">
        <a href="skills_catalog.json" download>Download catalog (JSON)</a> ·
        <a href="skills_catalog.schema.json" download>JSON Schema</a> ·
        <a href="roadmaps.html"><span data-i18n="rm_t">IT Roadmaps</span> {rm_cta_pill()}</a> ·
        <a href="{REPO}">GitHub</a>
      </div>
    </section>

    <section class="dashboard reveal tab-panel" id="stats" data-panel="stats">
      <h2><span data-i18n="stat_t">Distribution by domain</span> <span class="h-sub" data-i18n="stat_s">— click a pill to filter ↓</span></h2>
      <div class="dash-list">
        {"".join(dash_rows)}
      </div>
    </section>

    <section class="roadmaps-teaser reveal tab-panel" id="roadmaps" data-panel="roadmaps">
      <div class="rm-head">
        <h2><span data-i18n="rm_t">IT Roadmaps</span> <span class="soon-pill big" data-i18n="rm_s" data-live="{rm_live}" data-total="{rm_soon}">{rm_soon_hero(rm_live, rm_soon)}</span></h2>
        <p data-i18n="rm_d">Choose a project by level, or preview a direction before opening it.</p>
        <nav class="journey-jumps" aria-label="Roadmap levels" data-i18n-aria="journey_levels">
          <a class="rm-chip" data-journey-link href="roadmaps.html#level-start">{rm_pair("First project", "Первый проект")}</a>
          <a class="rm-chip" data-journey-link href="roadmaps.html#level-build">{rm_pair("Build on the basics", "Есть база")}</a>
          <a class="rm-chip" data-journey-link href="roadmaps.html#level-advance">{rm_pair("Work on harder cases", "Для опытных")}</a>
        </nav>
      </div>
      <div class="rm-tabs" role="group" aria-label="Roadmap tracks">{rm_tabs_html}</div>
      <p id="catalog-roadmap-status" role="status" hidden></p>
      <div class="rm-detail" id="rm-detail">
        <div class="rm-detail-head">
          <h2 id="rm-name">{esc(tracks[0]["icon"])} {rm_pair(tracks[0]["name"], tracks[0].get("name_ru"))}</h2>
          {rm_status_pill(tracks[0].get("status", "soon"), big=True)}
        </div>
        <p class="rm-tagline" id="rm-tagline" style="color:var(--muted);font-size:.85rem;margin-top:.4rem">{rm_pair(tracks[0]["tagline"], tracks[0].get("tagline_ru"))}</p>
        <div class="rm-detail-actions" id="rm-actions">{_index_rm_links(tracks[0])}</div>
        <div class="rm-timeline" id="rm-stages">{stages0}</div>
      </div>
      <a class="btn-primary shine" href="roadmaps.html" data-i18n="rm_b">Open roadmaps →</a>
    </section>

    <section class="guides-panel reveal tab-panel" id="guides" data-panel="guides">
      <h2><span data-i18n="nav_guides">Guides</span> <span class="h-sub">— {guides_n} full-text maps</span></h2>
      <div class="search-row">
        <input type="search" id="guide-search" class="search" data-i18n-ph="guides_search_ph" placeholder="Search maps by title or track…" aria-label="Search guides" autocomplete="off" oninput="filterGuides(this.value)">
      </div>
      {guides_sections_html}
    </section>

    <section class="search-section reveal tab-panel active" id="catalog" data-panel="catalog" tabindex="-1">
      <h2><span data-i18n="cat_t">Catalog</span> <span class="h-sub" data-i18n="cat_s" data-total="{meta["total_skills"]}" data-ru="{meta["total_ru"]}">— {meta["total_skills"]} skills, {meta["total_ru"]} with RU</span></h2>
      <div class="search-row">
        <input type="search" id="search" class="search" data-i18n-ph="search_ph" placeholder="Search skills by name, domain, or tag…" aria-label="Search skills" data-i18n-aria="search_aria" autocomplete="off" oninput="onSearch(this.value)">
        <select id="sort" class="sort" onchange="applyFilter()" aria-label="Sort skills" data-i18n-aria="sort_aria">
          <option value="domain" data-i18n="sort_domain">Sort: domain</option>
          <option value="name" data-i18n="sort_name">Sort: name</option>
          <option value="score" selected data-i18n="sort_score">Sort: structure (high→low)</option>
        </select>
      </div>
      <div id="doc-results" hidden>
          <span class="cv-label" data-i18n="docs_results">Docs &amp; maps</span>
          <div id="doc-links">
          {doc_anchor}
          </div>
        </div>
      <div class="result-count" id="result-count" data-i18n="count_t" data-v="{meta["total_skills"]}" data-t="{meta["total_skills"]}">{meta["total_skills"]} of {meta["total_skills"]} shown</div>
      <div class="pills" id="pills">
        <button class="pill active" data-domain="all" onclick="filterByDomain(this.getAttribute('data-domain'), this)">all<span class="pill-count">{meta["total_skills"]}</span></button>
        {"".join(domain_pills)}
      </div>
    </section>

    <section class="results tab-panel active" data-panel="catalog">
      <nav class="result-pager" id="catalog-pager" aria-label="Catalog pages" data-i18n-aria="cat_pages" hidden>
        <button type="button" class="btn btn-outline" id="catalog-prev" data-i18n="prev_page">Previous</button>
        <span id="catalog-page" role="status"></span>
        <button type="button" class="btn btn-outline" id="catalog-next" data-i18n="next_page">Next</button>
      </nav>
      <div class="cards" id="cards">
        {"".join(cards)}
      </div>
      <div class="empty" id="empty" role="status" hidden data-i18n="empty_t">No skills match your search.</div>
    </section>

    <footer>
      <p data-i18n="foot_t" data-i18n-html data-n="{meta["total_skills"]}" data-d="{len(meta["domains"])}">{meta["total_skills"]} skills · {len(meta["domains"])} domains</p>
      <p class="project-credit"><a href="https://github.com/ssrjkk" rel="author">by ssrjkk</a></p>
      <p class="shortcuts" data-i18n="keys" data-i18n-html>In search: <kbd>Esc</kbd> clears the query.</p>
      <p><a href="{REPO}">GitHub</a> · <a href="{REPO}/issues">Report Issue</a> · <a href="{REPO}/discussions">Discussions</a> · <a href="feed.xml">RSS</a> · <a href="https://t.me/ssrjkk_bot">Telegram</a></p>
    </footer>
""" + """
  <button class="back-top" id="back-top" onclick="window.scrollTo({top:0,behavior:'smooth'})" aria-label="Back to top" data-i18n-aria="back_top" hidden>↑</button>
  <div class="toast" id="toast" role="status" aria-live="polite"></div>
  <script>
  var catalogCards = Array.from(document.querySelectorAll('#cards > .card'));
  var catalogSearchRows = catalogCards.map(function(card) {
    var desc = card.querySelector('.card-desc');
    return {
      card: card,
      slug: card.dataset.name,
      domain: card.dataset.domain,
      fields: searchFields(card.dataset.name, card.dataset.domain, card.dataset.tags, desc ? desc.textContent : '', '')
    };
  });
  var catalogDocRows = Array.from(document.querySelectorAll('#doc-results .doc-hit')).map(function(link) {
    return {link: link, searchable: normalizeSearch(link.dataset.search)};
  });

  var catalogPage = 0;
  var catalogPageSize = 24;
  var catalogState = '';
  var activeDomain = 'all';
  var searchIndex = null;
  var AGENT_ROOTS = {
    claude: '.claude/skills',
    opencode: '.opencode/skills',
    cursor: '.cursor/skills',
    windsurf: '.windsurf/skills'
  };
  var installAgent = 'claude';
  var installSkill = document.getElementById('install-skill');
  var installLanguage = document.getElementById('install-language');
  function refreshInstall() {
    if (!installSkill || !installLanguage) return;
    var slug = installSkill.value;
    var locale = installLanguage.value;
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug) || !['en', 'ru'].includes(locale)) return;
    document.getElementById('agent-cmd').textContent =
      'agent-skills export --name ' + slug + ' --target portable-' + slug + '-' + locale + ' --language ' + locale;
    document.getElementById('install-destination').textContent = AGENT_ROOTS[installAgent] + '/' + slug + '/';
  }
  if (installSkill && installLanguage) {
    var chosen = new URLSearchParams(location.search).get('skill');
    if (Array.from(installSkill.options).some(function(option) { return option.value === chosen; })) installSkill.value = chosen;
    installSkill.addEventListener('change', refreshInstall);
    installLanguage.addEventListener('change', refreshInstall);
    refreshInstall();
  }
  var RM_TRACKS = """ + json_for_script([
        {"slug": t["slug"], "name": t["name"], "icon": t["icon"], "status": t.get("status", "soon")}
        for t in tracks
    ]) + """;
  var catalogRoadmapRequest = null;
  var catalogRoadmapSelection = 0;
  var catalogRoadmapData = null;
  function loadCatalogRoadmaps() {
    if (!catalogRoadmapRequest) {
      catalogRoadmapRequest = fetch('roadmaps.json').then(function(r) {
        if (!r.ok) throw new Error('Roadmap preview unavailable');
        return r.json();
      }).then(function(x) {
        if (!Array.isArray(x.tracks)) throw new Error('Invalid roadmap data');
        catalogRoadmapData = x.tracks;
        return catalogRoadmapData;
      }).catch(function(err) {
        catalogRoadmapRequest = null;
        throw err;
      });
    }
    return catalogRoadmapRequest;
  }

  function showAgent(name, btn) {
    if (!Object.prototype.hasOwnProperty.call(AGENT_ROOTS, name)) return;
    installAgent = name;
    refreshInstall();
    document.querySelectorAll('.agent-tab').forEach(function(b) {
      b.classList.toggle('active', b === btn);
      b.setAttribute('aria-pressed', String(b === btn));
    });
  }
  var searchRequest = null;
  function loadSearchIndex() {
    if (searchIndex || searchRequest) return;
    searchRequest = fetch('search-index.json').then(function(r) {
      if (!r.ok) throw new Error('Search index unavailable');
      return r.json();
    }).then(function(data) {
      var index = Object.create(null);
      data.forEach(function(e) {
        if (e && typeof e.name === 'string' && (!e.kind || e.kind === 'skill')) {
          index[e.name] = normalizeSearch((e.content || '') + ' ' + (e.content_ru || ''));
        }
      });
      searchIndex = index;
    }).catch(function() {
      // Name/domain/tag matching works independently; a later input retries.
    }).finally(function() {
      searchRequest = null;
      if (document.getElementById('search').value.trim()) applyFilter();
    });
  }
  function filterByDomain(domain, btn) {
    activeDomain = domain;
    document.querySelectorAll('.pill').forEach(function(b) { b.classList.remove('active'); });
    btn.classList.add('active');
    applyFilter();
  }
  function normalizeSearch(value) {
    return String(value || '').normalize('NFKC').toLowerCase().replace(/ё/g, 'е')
      .replace(/[^\\p{L}\\p{N}+#]+/gu, ' ').trim();
  }
  function searchTerms(value) {
    return Array.from(new Set(normalizeSearch(value).split(' ').filter(function(term) {
      return /[\\p{L}\\p{N}]/u.test(term);
    })));
  }
  function searchFields(name, domain, tags, desc, content) {
    return {
      name: normalizeSearch(name), domain: normalizeSearch(domain), tags: normalizeSearch(tags),
      desc: normalizeSearch(desc), content: normalizeSearch(content)
    };
  }
  function scoreTerms(terms, fields, content) {
    if (!terms.length) return 0;
    var sum = 0;
    for (var term of terms) {
      var score = fields.name.indexOf(term) === 0 ? 50 : fields.name.includes(term) ? 30 : 0;
      if (fields.domain.includes(term)) score += 5;
      if (fields.tags.includes(term)) score += 20;
      if (fields.desc.includes(term)) score += 15;
      if (content.includes(term)) score += 10;
      if (!score) return 0; // AND across metadata and the loaded bilingual text.
      sum += score;
    }
    return sum;
  }
  function scoreSkill(q, name, domain, tags, desc, content) {
    var fields = searchFields(name, domain, tags, desc, content);
    return scoreTerms(searchTerms(q), fields, fields.content);
  }
  function onSearch(q) {
    if (searchTerms(q).length) loadSearchIndex();
    applyFilter();
  }
  function applyFilter() {
    var q = document.getElementById('search').value.trim();
    var terms = searchTerms(q);
    var sort = document.getElementById('sort').value;
    var grid = document.getElementById('cards');
    var state = JSON.stringify([terms.slice().sort(), Boolean(q), sort, activeDomain]);
    if (state !== catalogState) catalogPage = 0;
    catalogState = state;
    var scored = [];
    catalogSearchRows.forEach(function(row) {
      if (activeDomain !== 'all' && row.domain !== activeDomain) return;
      var content = (searchIndex && searchIndex[row.slug]) || '';
      var score = scoreTerms(terms, row.fields, content);
      if (!q || score > 0) scored.push({card: row.card, rel: score});
    });
    scored.sort(function(a, b) {
      if (q && a.rel !== b.rel) return b.rel - a.rel;
      if (sort === 'score') return Number(b.card.dataset.score) - Number(a.card.dataset.score);
      if (sort === 'name') return a.card.dataset.name.localeCompare(b.card.dataset.name);
      return a.card.dataset.domain.localeCompare(b.card.dataset.domain);
    });
    var visible = scored.length;
    var pages = Math.max(1, Math.ceil(visible / catalogPageSize));
    catalogPage = Math.min(catalogPage, pages - 1);
    var start = catalogPage * catalogPageSize;
    var next = scored.slice(start, start + catalogPageSize).map(function(row) { return row.card; });
    if (grid.children.length !== next.length || next.some(function(card, i) { return card !== grid.children[i]; })) {
      grid.replaceChildren.apply(grid, next);
    }
    var pager = document.getElementById('catalog-pager');
    pager.hidden = pages < 2;
    document.getElementById('catalog-prev').disabled = catalogPage === 0;
    document.getElementById('catalog-next').disabled = catalogPage + 1 >= pages;
    document.getElementById('catalog-page').textContent = (catalogPage + 1) + ' / ' + pages;
    var empty = document.getElementById('empty');
    var dictionary = (typeof I18N !== 'undefined' && (I18N[lang()] || I18N.en)) || {
      empty_t: 'No skills match your search.', search_pending: 'Checking full-text matches…'
    };
    empty.hidden = visible !== 0;
    empty.textContent = searchRequest && terms.length ? dictionary.search_pending : dictionary.empty_t;
    var docBox = document.getElementById('doc-results');
    if (docBox) {
      var docHits = 0;
      catalogDocRows.forEach(function(row) {
        var show = terms.length && terms.every(function(term) { return row.searchable.includes(term); });
        row.link.style.display = show ? '' : 'none';
        if (show) docHits++;
      });
      docBox.hidden = !(q && docHits);
    }
    var cnt = document.getElementById('result-count');
    if (cnt) {
      var D = (typeof I18N !== 'undefined' && (I18N[lang()] || I18N.en)) || {count_t: '{v} matches · {t} skills'};
      var total = catalogCards.length;
      cnt.textContent = (D.count_t || '{v} matches · {t} skills').split('{v}').join(visible).split('{t}').join(total);
      cnt.dataset.v = visible;
      cnt.dataset.t = total;
    }
  }
  if (document.getElementById('catalog-pager')) {
    ['catalog-prev', 'catalog-next'].forEach(function(id, index) {
      document.getElementById(id).addEventListener('click', function() {
        catalogPage += index ? 1 : -1;
        applyFilter();
        var first = document.querySelector('#cards a[href]');
        if (first) first.focus();
      });
    });
    applyFilter();
  }
  document.getElementById('search')?.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && e.currentTarget.value) {
      e.preventDefault();
      e.currentTarget.value = '';
      e.currentTarget.dispatchEvent(new Event('input'));
      var url = new URL(location.href);
      url.searchParams.delete('q');
      history.replaceState(null, '', url);
    }
  });
  // tabs: one screen instead of a long ribbon (deep-linkable via hash)
  var TAB_NAMES = ['catalog', 'roadmaps', 'guides', 'stats', 'how', 'install'];
  function showTab(name, keepScroll) {
    if (TAB_NAMES.indexOf(name) < 0) name = 'catalog';
    document.querySelectorAll('.tab-btn').forEach(function(b) {
      var on = b.getAttribute('data-tab') === name;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', String(on));
    });
    document.querySelectorAll('.tab-panel').forEach(function(p) {
      var on = p.getAttribute('data-panel') === name;
      p.classList.toggle('active', on);
      if (on) {
        if (p.classList.contains('reveal')) p.classList.add('in');
        p.querySelectorAll('.reveal').forEach(function(el) { el.classList.add('in'); });
      }
    });
    if (location.hash !== '#' + name) history.replaceState(null, '', '#' + name);
    if (!keepScroll) window.scrollTo({top: 0, behavior: 'smooth'});
  }
  function focusCatalogSearch() {
    var input = document.getElementById('search');
    input.focus({preventScroll: true});
    input.scrollIntoView({block: 'center', behavior: 'instant'});
  }
  function runMatrixSearch(query, remember) {
    var input = document.getElementById('search');
    var q = query.trim().slice(0, 120);
    showTab('catalog', true);
    input.value = q;
    if (searchTerms(q).length) loadSearchIndex();
    filterByDomain('all', document.querySelector('.pill[data-domain="all"]'));
    if (remember) {
      var url = new URL(location.href);
      if (q) url.searchParams.set('q', q);
      else url.searchParams.delete('q');
      history.replaceState(null, '', url);
    }
    focusCatalogSearch();
  }
  ['#matrix-browse', '.skip-link'].forEach(function(selector) {
    var go = document.querySelector(selector);
    if (go) go.addEventListener('click', function(e) {
      e.preventDefault();
      showTab('catalog', true);
      focusCatalogSearch();
    });
  });
  var mobileNav = document.querySelector('.matrix-nav-menu');
  if (mobileNav) {
    mobileNav.querySelectorAll('a').forEach(function(a) {
      a.addEventListener('click', function(e) {
        mobileNav.open = false;
        if (a.getAttribute('href') === 'index.html#catalog') {
          e.preventDefault();
          showTab('catalog', true);
          focusCatalogSearch();
        }
      });
    });
    mobileNav.addEventListener('keydown', function(e) {
      if (e.key === 'Escape' && mobileNav.open) {
        mobileNav.open = false;
        mobileNav.querySelector('summary').focus();
      }
    });
  }
  var matrixForm = document.getElementById('matrix-search-form');
  if (matrixForm) matrixForm.addEventListener('submit', function(e) {
    e.preventDefault();
    runMatrixSearch(document.getElementById('matrix-search').value, true);
  });
  var initialQuery = matrixForm && new URLSearchParams(location.search).get('q');
  if (initialQuery && location.hash === '#catalog') runMatrixSearch(initialQuery, false);
  // --- roadmaps explorer (embedded from the roadmaps page) ---
  function escH(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function(c) {
      return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&#34;', "'": '&#39;'}[c];
    });
  }
  function rmPair(en, ru) {
    var h = en == null ? '' : escH(en);
    if (!ru) return h;
    return '<span data-slang-body="en">' + h + '</span>'
      + '<span data-slang-body="ru" hidden>' + escH(ru) + '</span>';
  }
  function rmStageHTML(s) {
    if (s.checkpoint) {
      var c = s.checkpoint;
      return '<div class="rm-stage"><h3>' + rmPair(c.title.en, c.title.ru) + '</h3><p>'
        + rmPair(c.deliverable.en, c.deliverable.ru) + '</p></div>';
    }
    var pill = s.status === 'live' ? '<span class="live-pill">live</span>' : '<span class="soon-pill">soon</span>';
    var items = (s.items || []).map(function(i) { return '<li>' + escH(i) + '</li>'; }).join('');
    var lists;
    if (s.items_ru) {
      var ru = s.items_ru.map(function(i) { return '<li>' + escH(i) + '</li>'; }).join('');
      lists = '<ul data-slang-body="en">' + items + '</ul>'
        + '<ul data-slang-body="ru" hidden>' + ru + '</ul>';
    } else {
      lists = '<ul>' + items + '</ul>';
    }
    return '<div class="rm-stage"><h3>▸ ' + rmPair(s.title, s.title_ru) + ' ' + pill + '</h3>' + lists + '</div>';
  }
  function refreshTrack() {
    var btn = document.querySelector('.rm-tab.active');
    if (btn && catalogRoadmapData) {
      var t = catalogRoadmapData.find(function(x) { return x.slug === btn.dataset.track; });
      if (t) renderCatalogTrack(t);
    }
    if (typeof showSkillLang === 'function') showSkillLang(lang());
  }
  function showTrack(slug, btn) {
    var request = ++catalogRoadmapSelection;
    var status = document.getElementById('catalog-roadmap-status');
    status.textContent = lang() === 'ru' ? 'Загружаем роадмап…' : 'Loading roadmap…';
    status.hidden = false;
    loadCatalogRoadmaps().then(function(data) {
      if (request !== catalogRoadmapSelection) return;
      var t = data.find(function(x) { return x.slug === slug; });
      if (!t || !Array.isArray(t.stages)) throw new Error('Unknown roadmap');
      renderCatalogTrack(t);
      document.querySelectorAll('.rm-tab').forEach(function(b) { b.classList.toggle('active', b === btn); b.setAttribute('aria-pressed', String(b === btn)); });
      showSkillLang(lang());
      status.hidden = true;
    }).catch(function() {
      if (request !== catalogRoadmapSelection) return;
      status.textContent = lang() === 'ru'
        ? 'Не удалось загрузить превью. Повторите попытку или откройте все роадмапы.'
        : 'Could not load the preview. Retry or open all roadmaps.';
    });
  }
  function renderCatalogTrack(t) {
    document.getElementById('rm-name').innerHTML = escH(t.icon) + ' ' + rmPair(t.name, t.name_ru);
    var project = t.journey && t.journey.project;
    document.getElementById('rm-tagline').innerHTML = project ? rmPair(project.en, project.ru) : rmPair(t.tagline, t.tagline_ru);
    var box = document.getElementById('rm-stages');
    box.innerHTML = '';
    t.stages.forEach(function(s) {
      var d = document.createElement('div');
      d.innerHTML = rmStageHTML(s);
      box.appendChild(d.firstChild);
    });
    var L = (typeof I18N !== 'undefined' && (I18N[lang()] || I18N.en)) || {open_map: 'Open full map', rel_skills: 'Related skills'};
    var actions = document.getElementById('rm-actions');
    actions.textContent = '';
    function addTrackAction(path, slug, label) {
      var link = document.createElement('a');
      link.className = 'btn-ghost';
      link.href = path + encodeURIComponent(slug) + '.html';
      link.textContent = label;
      actions.appendChild(link);
    }
    addTrackAction('roadmaps/', t.slug, L.open_map);
    if (t.catalog_domain) addTrackAction('domains/', t.catalog_domain, L.rel_skills);

  }
  // --- guides filter (guides tab) ---
  function filterGuides(q) {
    q = (q || '').toLowerCase();
    var heads = document.querySelectorAll('#guides .tier-head');
    Array.prototype.forEach.call(heads, function(sec) {
      var visible = 0;
      Array.prototype.forEach.call(sec.querySelectorAll('.guide-card'), function(c) {
        var hay = c.getAttribute('data-title') || '';
        var show = !q || hay.indexOf(q) >= 0;
        c.style.display = show ? '' : 'none';
        if (show) visible++;
      });
      sec.style.display = visible ? '' : 'none';
    });
  }
  </script>
  <script src="site.js" defer></script>
  </div>
</body>
</html>"""

    (output_dir / "index.html").write_text(html_doc, encoding="utf-8")
    print(f"Index written to {output_dir / 'index.html'}")
    return html_doc


_SKILL_EXAMPLE_URL = re.compile(r"\./examples/(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)*")


def _skill_example_links(body: str, source: Path, category: str, name: str) -> dict[str, str]:
    """Resolve local exercise links against their own skill, not the Pages URL."""
    base = source.parent.resolve()
    results: dict[str, str] = {}
    for token in _MD_INLINE.finditer(body):
        url = token.group("url")
        if not url or not _SKILL_EXAMPLE_URL.fullmatch(url):
            continue
        relative = url.removeprefix("./")
        target = (base / relative).resolve()
        if target.is_relative_to(base / "examples") and target.is_file():
            results[url] = f"{REPO}/blob/main/.claude/skills/{category}/{name}/{relative}"
    return results


def _write_skill_page(s: dict, domain_skills: list, metrics: dict, skills_dir: Path) -> None:
    name = s["name"]
    cat = s["category"]
    color = DOMAIN_COLORS.get(cat, "#64748b")
    m = metrics[name]
    en_path = Path(s["path"])
    body = ""
    if en_path.exists():
        text = en_path.read_text(encoding="utf-8")
        # strip frontmatter
        parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
        if len(parts) >= 3:
            body = parts[2].strip()

    ru_body = ""
    ru_path = en_path.parent / "SKILL.ru.md"
    if ru_path.exists():
        try:
            ru_text = ru_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"warning: cannot read {ru_path}: {e}", file=sys.stderr)
            ru_text = ""
        if ru_text:
            ru_parts = re.split(r"^---\s*$", ru_text, maxsplit=2, flags=re.MULTILINE)
            if len(ru_parts) >= 3:
                ru_body = ru_parts[2].strip()

    link_targets = _skill_example_links(body + "\n" + ru_body, en_path, cat, name)
    if ru_body.strip():
        lang_tabs = (
            '<div class="lang-tabs" role="group" aria-label="Lesson language" data-i18n-aria="lesson_language">'
            '<button class="lang-tab active" data-slang="en" aria-pressed="true" '
            'onclick="showSkillLang(\'en\')">EN</button>'
            '<button class="lang-tab" data-slang="ru" aria-pressed="false" '
            'onclick="showSkillLang(\'ru\')">РУ</button></div>'
        )
        en_open = '<div class="skill-page-body" data-slang-body="en" lang="en">'
        ru_body_div = f'<div class="skill-page-body" data-slang-body="ru" lang="ru" hidden>{render_skill_body(ru_body, link_targets)}</div>'
    else:
        lang_tabs = ""
        en_open = '<div class="skill-page-body" lang="en">'
        ru_body_div = ""

    tags_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in s.get("tags", []))
    models_html = "".join(f'<span class="model-badge">{esc(mod)}</span>' for mod in s.get("models", []))
    prev_name = None
    next_name = None
    for i, ds in enumerate(domain_skills):
        if ds["name"] == name:
            if i > 0:
                prev_name = domain_skills[i - 1]["name"]
            if i < len(domain_skills) - 1:
                next_name = domain_skills[i + 1]["name"]

    nav_html = ""
    if prev_name or next_name:
        nav_html = '<div class="page-nav">'
        if prev_name:
            nav_html += f'<a class="page-nav-link" href="{esc(prev_name)}.html">← {esc(prev_name)}</a>'
        else:
            nav_html += '<span></span>'
        if next_name:
            nav_html += f'<a class="page-nav-link" href="{esc(next_name)}.html">{esc(next_name)} →</a>'
        nav_html += "</div>"

        # render markdown-ish body: code fences, headings, lists, paragraphs
    rendered = render_skill_body(body, link_targets)

    install_link = (
        '          <a class="btn-ghost" href="../index.html?skill=pytest#install" data-i18n="install_this">Export pytest</a>\n'
        if name == "pytest" else ""
    )
    html_doc = page_head(
        f"{name} — Agent Skills Library",
        s["description"],
        BASE + f"skills/{name}.html",
    ) + f"""
    <article class="skill-page">
      <div class="skill-page-head">
        <div class="skill-page-badges">
          <span class="domain-chip" style="background:{color}1a;color:{color};border-color:{color}44">{esc(cat)}</span>
          {tags_html}
        </div>
        <h1 class="skill-page-title">{esc(name)}</h1>
        <p class="skill-page-desc">{esc(s["description"])}</p>
        <div class="skill-page-meta">
          <span><span data-i18n="quality" title="Automated structure check, not a technical review">Structure</span> <strong>{m["score"]}%</strong></span>
          <span><span data-i18n="blocks">Code blocks</span> <strong>{m["blocks"]}</strong></span>
          <span><span data-i18n="sections">Sections</span> <strong>{m["sections"]}</strong></span>
          <span><span data-i18n="lines">Lines</span> <strong>{m["lines"]}</strong></span>
          <span><span data-i18n="ru_tr">RU translation</span> <strong>{'yes' if s.get('has_ru') else 'no'}</strong></span>
        </div>
        <div class="skill-page-actions">
          <button class="copy-btn" onclick="copyBtn(this,this.getAttribute('data-path'))" data-path=".claude/skills/{esc(cat)}/{esc(name)}" data-i18n="copy_path">copy path</button>
          <a class="btn-ghost" href="{REPO}/tree/main/.claude/skills/{esc(cat)}/{esc(name)}" data-i18n="view_source">view source</a>
{install_link}        </div>
      </div>
      <div class="skill-page-models"><span data-i18n="models">Models:</span> {models_html}</div>
      {nav_html}
      {lang_tabs}
      {en_open}
        {rendered}
      </div>
      {ru_body_div}
      {nav_html}
    </article>
""" + page_foot()
    (skills_dir / f"{name}.html").write_text(html_doc, encoding="utf-8")


def build_skill_pages(catalog_path: Path, output_dir: Path, jobs: int | None = None) -> int:
    _meta, skills, metrics = load_all(catalog_path, jobs=jobs)
    skills_dir = output_dir / "skills"
    skills_dir.mkdir(parents=True, exist_ok=True)
    by_category: dict[str, list] = {}
    for s in skills:
        by_category.setdefault(s.get("category", ""), []).append(s)

    # One output file per skill: embarrassingly parallel, which keeps
    # 1000+ skill builds I/O-bound instead of serial. A single broken
    # skill must never abort the whole site (graceful degradation).
    def _safe(s: dict) -> tuple[str, str | None]:
        try:
            domain_skills = sorted(by_category.get(s.get("category", ""), []), key=lambda x: x["name"])
            _write_skill_page(s, domain_skills, metrics, skills_dir)
            return s["name"], None
        except (OSError, UnicodeDecodeError, KeyError) as e:
            return s.get("name", "?"), str(e)

    workers = jobs or min(8, os.cpu_count() or 4)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(_safe, skills))

    count, errors = 0, []
    for name, err in results:
        if err is None:
            count += 1
        else:
            errors.append(f"{name}: {err}")
    for e in errors:
        print(f"warning: skill page failed, skipped: {e}", file=sys.stderr)
    print(f"Wrote {count} skill pages to {skills_dir} ({len(errors)} failed)")
    return count


def render_skill_body(body: str, example_links: dict[str, str] | None = None) -> str:
    """Render readable lessons while keeping markup and snippets inert by default."""
    out: list[str] = []
    fence: str | None = None
    fence_lines: list[str] = []
    list_mode: str | None = None

    def close_list() -> None:
        nonlocal list_mode
        if list_mode is not None:
            out.append(f"</{list_mode}>")
            list_mode = None

    def emit_code() -> None:
        code = esc("\n".join(fence_lines))
        out.append(
            f'<div class="codeblock"><pre class="code"><code>{code}</code></pre>'
            f'<button class="copy-btn code-copy" type="button" data-i18n="copy" '
            f'onclick="copyText(this.parentNode.querySelector(\'code\').textContent)">copy</button></div>'
        )

    for line in body.splitlines():
        stripped = line.strip()
        matched_fence = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
        if fence is not None:
            if matched_fence and matched_fence[1][0] == fence[0] and len(matched_fence[1]) >= len(fence) and not matched_fence[2].strip():
                emit_code()
                fence = None
            else:
                fence_lines.append(line)
            continue
        if matched_fence:
            close_list()
            fence = matched_fence[1]
            fence_lines = []
            continue
        if not stripped:
            close_list()
            continue

        heading = re.match(r"^(#{1,6}) (.+)$", stripped)
        ordered = re.match(r"^([0-9]{1,9})\. (.+)$", stripped)
        if heading:
            close_list()
            level = len(heading[1])
            out.append(f"<h{level}>{md_inline(heading[2], example_links)}</h{level}>")
        elif stripped.startswith("- "):
            if list_mode != "ul":
                close_list()
                out.append("<ul>")
                list_mode = "ul"
            out.append(f"<li>{md_inline(stripped[2:], example_links)}</li>")
        elif ordered:
            if list_mode != "ol":
                close_list()
                ordinal = int(ordered[1])
                out.append("<ol>" if ordinal == 1 else f'<ol start="{ordinal}">')
                list_mode = "ol"
            out.append(f"<li>{md_inline(ordered[2], example_links)}</li>")
        elif stripped.startswith(">"):
            close_list()
            out.append(f'<blockquote>{md_inline(stripped.lstrip("> "), example_links)}</blockquote>')
        else:
            close_list()
            out.append(f"<p>{md_inline(stripped, example_links)}</p>")
    close_list()
    if fence is not None:
        emit_code()
    return "\n".join(out)


def build_domain_pages(catalog_path: Path, output_dir: Path) -> int:
    _meta, skills, metrics = load_all(catalog_path)
    domains_dir = output_dir / "domains"
    domains_dir.mkdir(parents=True, exist_ok=True)
    by_category: dict[str, list] = {}
    for s in skills:
        by_category.setdefault(s["category"], []).append(s)

    count = 0
    for domain, domain_skills in sorted(by_category.items()):
        color = DOMAIN_COLORS.get(domain, "#64748b")
        rows = []
        for s in sorted(domain_skills, key=lambda x: x["name"]):
            m = metrics[s["name"]]
            rows.append(
                f'<a class="domain-skill" href="../skills/{esc(s["name"])}.html">'
                f'<span class="domain-skill-name">{esc(s["name"])}</span>'
                f'<span class="domain-skill-score">{m["score"]}%</span></a>'
            )
        html_doc = page_head(
            f"{domain} skills — Agent Skills Library",
            f"{len(domain_skills)} skills in the {domain} domain.",
            BASE + f"domains/{domain}.html",
        ) + f"""
    <article class="domain-page">
      <div class="domain-page-head">
        <span class="domain-chip" style="background:{color}1a;color:{color};border-color:{color}44">{esc(domain)}</span>
        <h1>{esc(domain)} skills</h1>
        <p>{len(domain_skills)} skills · {sum(1 for x in domain_skills if x.get('has_ru'))} with RU</p>
      </div>
      <div class="domain-list">
        {"".join(rows)}
      </div>
      <p class="back-link"><a href="../index.html" data-i18n="back_catalog">← Back to catalog</a></p>
    </article>
""" + page_foot()
        (domains_dir / f"{domain}.html").write_text(html_doc, encoding="utf-8")
        count += 1
    print(f"Wrote {count} domain pages to {domains_dir}")
    return count


def minify_css(css: str) -> str:
    """Collapse the generated stylesheet without changing rendering.

    Quoted strings (content:"> ", font names) are shielded first, then
    comments and redundant whitespace are stripped outside of them.
    """
    parts = re.split(r'("[^"]*"|\'[^\']*\')', css)
    for i in range(0, len(parts), 2):
        p = re.sub(r"/\*.*?\*/", "", parts[i], flags=re.DOTALL)
        p = re.sub(r"\s+", " ", p)
        p = re.sub(r"\s*([{}:;,>+])\s*", r"\1", p)
        parts[i] = p
    return "".join(parts).strip()


def build_style_css(output_dir: Path) -> None:
    css = """@font-face{font-family:'Plex Terminal';font-style:normal;font-weight:600;font-display:swap;
  src:url('./fonts/ibm-plex-mono-latin-600-normal.woff2') format('woff2');
  unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Plex Terminal';font-style:normal;font-weight:600;font-display:swap;
  src:url('./fonts/ibm-plex-mono-cyrillic-600-normal.woff2') format('woff2');
  unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
:root{
  --bg:#080b0a;--bg2:#101512;--card:#131a16;--card-hover:#17231b;
  --text:#e1f5e6;--muted:#9dae9f;--accent:#53f783;--accent2:#82ffba;
  --border:rgba(83,247,131,.14);--radius:4px;
  --display:'Plex Terminal',ui-monospace,Consolas,monospace;
  --font:'JetBrains Mono','Consolas','Menlo',monospace;
  --mono:'JetBrains Mono','Consolas','Menlo',monospace;
  --reading:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;
  --grid:linear-gradient(rgba(83,247,131,.03) 1px,transparent 1px),linear-gradient(90deg,rgba(83,247,131,.03) 1px,transparent 1px);
  --accent-grad:linear-gradient(135deg,#53f783,#82ffba);--on-accent:#080b0a;
  --nav-surface:rgba(8,11,10,.85);--menu-shadow:0 8px 32px rgba(0,0,0,.35);
  --glow:0 0 22px rgba(83,247,131,.22);
}
html,body{color-scheme:dark}
html[data-site-theme="light"],body[data-theme="light"],html[data-site-theme="light"] body{
  color-scheme:light;
  --glow:none;--grid:none;
  --bg:#f5f8f6;--bg2:#ebf1ed;--card:#ffffff;--card-hover:#e2eee6;
  --text:#14291c;--muted:#43574a;--accent:#116333;--accent2:#17604d;--on-accent:#ffffff;
  --nav-surface:#ebf1ed;--menu-shadow:0 3px 12px rgba(32,58,39,.10);
  --accent-grad:linear-gradient(135deg,#116333,#17604d);
  --border:#afc4b6;
}
html{background:var(--bg)}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
::selection{background:var(--accent);color:var(--on-accent)}
::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-thumb{background:rgba(83,247,131,.25);border-radius:8px}
::-webkit-scrollbar-thumb:hover{background:rgba(83,247,131,.4)}
::-webkit-scrollbar-track{background:transparent}
:is(body[data-theme="light"],html[data-site-theme="light"] body) ::-webkit-scrollbar-thumb{background:rgba(20,104,50,.3)}
body{
  font-family:var(--font);background:var(--bg);color:var(--text);line-height:1.6;min-height:100vh;overflow-x:hidden;
  -webkit-font-smoothing:antialiased;font-size:15px;
}
.bg-glow{
  position:fixed;inset:0;z-index:-1;pointer-events:none;
  background:
    radial-gradient(560px 380px at 15% -10%,rgba(83,247,131,.07),transparent 65%),
    radial-gradient(800px 500px at 90% 0%,rgba(130,255,186,.05),transparent 60%);
}
html:has(.catalog-system-fonts){scroll-behavior:auto}
.catalog-system-fonts .tab-panel.active{animation:none}
.catalog-system-fonts{--font:ui-monospace,Consolas,"Liberation Mono",monospace;--mono:var(--font);--reading:system-ui,sans-serif}
.nav{position:sticky;top:0;z-index:50;background:var(--nav-surface);backdrop-filter:blur(8px);border-bottom:1px solid var(--border)}
.nav-inner{max-width:1180px;margin:0 auto;padding:.7rem 1.5rem;display:flex;align-items:center;justify-content:space-between;gap:.75rem;flex-wrap:wrap}
.nav-brand{display:flex;flex:0 0 auto;align-items:center;gap:.6rem;text-decoration:none;color:var(--text)}
.nav-logo{width:30px;height:30px;display:block;flex:none}
.nav-logo svg{display:block;width:100%;height:100%;filter:drop-shadow(0 0 6px rgba(83,247,131,.35));transition:transform .2s ease}
.nav-logo rect{fill:#101512;stroke:#53f783}
.nav-logo polyline{stroke:#53f783}
.nav-logo polyline:nth-of-type(2){stroke:#82ffba}
.nav-brand:hover .nav-logo svg{transform:rotate(-8deg) scale(1.08)}
.nav-name{font-family:var(--display);font-weight:600;letter-spacing:.02em}
.nav-right{display:flex;align-items:center;flex-wrap:wrap;min-width:0;gap:.5rem clamp(.5rem,.9vw,1rem)}
.nav-link{color:var(--muted);text-decoration:none;white-space:nowrap;font-size:.85rem;transition:color .15s}
.nav-link:hover{color:var(--accent)}
.nav-link::before{content:"> ";color:var(--accent);opacity:.7}
.theme-toggle{background:var(--card);border:1px solid var(--border);color:var(--text);border-radius:var(--radius);width:32px;height:32px;cursor:pointer;font-size:1rem}
.theme-toggle:hover{border-color:var(--accent)}
.lang-toggle{background:var(--card);border:1px solid var(--border);color:var(--accent);border-radius:var(--radius);height:32px;min-width:40px;padding:0 .5rem;cursor:pointer;font-size:.72rem;font-weight:800;font-family:var(--mono)}
.lang-toggle:hover{border-color:var(--accent);transform:translateY(-1px)}
.lang-tabs{display:flex;gap:.4rem;margin:0 0 1rem}
.lang-tab{padding:.35rem .9rem;background:var(--card);border:1px solid var(--border);color:var(--muted);cursor:pointer;font-family:var(--mono);font-size:.72rem;font-weight:700;border-radius:20px;transition:all .15s}
.lang-tab:hover{color:var(--text);border-color:var(--accent)}
.lang-tab.active{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}
.back-top{position:fixed;right:1.2rem;bottom:1.4rem;z-index:60;width:42px;height:42px;border-radius:50%;border:1px solid var(--accent);background:var(--card);color:var(--accent);font-size:1.1rem;cursor:pointer;transition:transform .15s,opacity .2s}
.back-top:hover{transform:translateY(-3px)}
.back-top[hidden]{display:none}
.result-count{margin-top:.6rem;font-size:.72rem;color:var(--muted);font-family:var(--mono)}
.shortcuts{margin-top:.9rem;font-size:.72rem;color:var(--muted)}
.shortcuts kbd{border:1px solid var(--border);background:var(--card);padding:.05rem .4rem;border-radius:4px;font-family:var(--mono);font-size:.66rem;color:var(--text)}
.copy-btn.copied{background:var(--accent2);color:var(--on-accent)}
.card-top-right{display:inline-flex;align-items:center;gap:.4rem}
.card-copy{background:transparent;border:1px solid var(--border);color:var(--muted);border-radius:4px;width:24px;height:24px;font-size:.7rem;cursor:pointer;line-height:1;transition:all .15s;display:inline-flex;align-items:center;justify-content:center}
.card-copy:hover{color:var(--accent);border-color:var(--accent);transform:scale(1.1)}
.card-copy.copied{color:var(--accent);border-color:var(--accent)}

.card-link{color:inherit;text-decoration:none}
.card-link::after{content:"";position:absolute;inset:0}
.card-link:focus-visible::after{outline:2px solid var(--accent);outline-offset:-2px}
.card-copy{position:relative;z-index:1;min-width:28px;min-height:28px}
.install-prereq{margin-bottom:.6rem}
.install-choices{margin:0 0 .7rem}
.install-choices label{display:flex;align-items:center;gap:.4rem;flex-wrap:wrap}
.install-choices select{min-height:44px;padding:.4rem .55rem}
.install-prereq code,#agent-cmd{overflow-wrap:anywhere}
.install-prereq a{color:var(--accent);text-underline-offset:.14em}
.copy-manual{max-width:calc(100vw - 2rem);width:32rem;margin:auto;padding:1rem;background:var(--card);color:var(--text);border:1px solid var(--accent);border-radius:var(--radius)}
.copy-manual::backdrop{background:rgba(0,0,0,.56)}
.copy-manual textarea{display:block;width:100%;margin:.6rem 0;padding:.45rem;background:var(--bg);color:var(--text);font-family:var(--mono)}

.skip-link{position:absolute;left:1rem;top:-3rem;z-index:100;background:var(--accent);color:var(--on-accent);font-family:var(--mono);font-size:.78rem;font-weight:700;padding:.5rem 1rem;border-radius:var(--radius);text-decoration:none;transition:top .15s}
.skip-link:focus{top:.6rem}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.search:focus-visible,.sort:focus-visible{outline:2px solid var(--accent);outline-offset:1px;border-color:var(--accent)}
.container{max-width:1180px;margin:0 auto;padding:2.5rem 1.5rem 4rem}
.hero{text-align:center;padding:2rem 0 1rem}
.hero-badge{
  display:inline-block;padding:.35rem .9rem;font-size:.72rem;
  border:1px solid var(--accent);color:var(--accent);
  letter-spacing:.1em;margin-bottom:1.2rem;text-transform:uppercase;background:rgba(83,247,131,.05);
}
.hero h1{font-family:var(--display);font-size:clamp(2rem,5vw,3.4rem);font-weight:600;letter-spacing:-.01em;line-height:1.15}
.hero h1 .gradient{color:var(--accent)}
.hero-badge::before{content:">_";color:var(--accent);font-family:var(--display);margin-inline-end:.55em}
.hero-sub{max-width:62ch;margin:.9rem auto 1.2rem;color:var(--text);font:400 1rem/1.6 var(--reading)}
.hero-models{display:flex;flex-wrap:wrap;gap:.4rem;justify-content:center}
.model-badge{
  padding:.18rem .6rem;font-size:.72rem;border:1px solid var(--border);color:var(--muted);background:var(--card);
}
.hero-cta{display:flex;gap:.8rem;justify-content:center;margin-top:1.6rem;flex-wrap:wrap}
.hero-destinations{display:flex;align-items:center;flex-wrap:wrap;justify-content:center;gap:.2rem .8rem;margin:.7rem 0 .85rem;font:600 .8rem/1.45 var(--reading)}
.hero-destinations span{color:var(--muted);font-weight:500}
.hero-destinations a{display:inline-flex;align-items:center;min-height:36px;color:var(--accent);text-underline-offset:.23em}
.hero-cta .btn-primary,.hero-cta .btn-ghost{min-height:44px;display:inline-flex;align-items:center;border-radius:.35rem}

/* Matrix console by ssrjkk: a useful search, not a looping terminal. */
.matrix-hero{padding:clamp(2rem,5vw,4.25rem) 0 1.1rem;text-align:start}
.matrix-grid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:clamp(1.4rem,4vw,3.3rem);align-items:center}
.matrix-intro{min-width:0}
.matrix-kicker{display:flex;align-items:center;gap:.65rem;color:var(--accent);font:600 .75rem/1.55 var(--display);letter-spacing:.055em}
.matrix-kicker span:first-child{color:var(--muted);white-space:nowrap}
.matrix-hero h1{font-size:clamp(2.45rem,6vw,4.8rem);letter-spacing:-.055em;line-height:1.02;margin:.78rem 0 1.05rem;max-width:13ch}
.matrix-hero h1 .gradient{display:block;background:none;color:var(--accent)}
.matrix-hero .hero-sub{margin:0;max-width:39ch;font-size:clamp(1rem,1.5vw,1.16rem);color:var(--text)}
.matrix-hero .hero-cta{justify-content:flex-start;margin-top:1.25rem;gap:.55rem}
.matrix-console{min-width:0;border:1px solid var(--border);border-top:2px solid var(--accent);background:var(--bg2);position:relative;box-shadow:var(--menu-shadow)}
.matrix-console::before{content:"";position:absolute;inset:0;opacity:.72;pointer-events:none;background-image:var(--grid);background-size:22px 22px}
.matrix-console>*{position:relative}
.matrix-console-bar,.matrix-console-foot{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:.22rem .9rem;padding:.62rem .95rem;color:var(--muted);font:600 .72rem/1.5 var(--display)}
.matrix-console-bar{border-bottom:1px solid var(--border);min-height:44px}
.matrix-console-bar h2{font:inherit;letter-spacing:.085em;text-transform:uppercase;color:var(--text)}
.matrix-signal{white-space:nowrap;display:inline-flex;align-items:center;gap:.45em}
.matrix-signal i{border-radius:50%;background:var(--accent);width:.47em;height:.47em}
.matrix-form{padding:1.08rem .95rem 1.22rem}
.matrix-form label{display:block;color:var(--text);font:600 clamp(1.03rem,1.7vw,1.35rem)/1.3 var(--reading);margin-bottom:.7rem}
.matrix-query{display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;gap:.55rem;padding:3px 3px 3px .62rem;background:var(--card);border:1px solid var(--border)}
.matrix-query:focus-within{border-color:var(--accent)}
.matrix-query>span{color:var(--accent)}
.matrix-query input{min-width:0;width:100%;min-height:44px;border:0;background:transparent;color:var(--text);font:400 1rem/1.35 var(--reading)}
.matrix-query input::placeholder{color:var(--muted);opacity:1}
.matrix-query button{min-height:44px;border:0;padding:.35rem .72rem;background:var(--accent);color:var(--on-accent);font:700 .84rem/1.2 var(--reading);cursor:pointer}
.matrix-query input:focus-visible,.matrix-query button:focus-visible,.matrix-first-skill:focus-visible,.matrix-compat summary:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.matrix-console-foot{border-top:1px solid var(--border);min-height:49px}
.matrix-console-foot strong,.matrix-first-skill{color:var(--accent)}
.matrix-first-skill{min-height:44px;display:inline-flex;align-items:center;gap:.42em;text-underline-offset:.23em}
.matrix-directory{display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:.15rem 1rem;border-top:1px solid var(--border);margin-top:clamp(1.5rem,3vw,2.55rem)}
.matrix-directory .hero-destinations{justify-content:flex-start;margin:0;min-height:46px}
.matrix-compat{max-width:100%;font:.8rem/1.5 var(--reading);color:var(--muted)}
.matrix-compat[open]{flex-basis:100%}
.matrix-compat summary{cursor:pointer;padding:.78rem 0;min-height:44px}
.matrix-compat .hero-models{justify-content:flex-start;margin:0 0 .65rem}
@media(max-width:750px){.matrix-grid{grid-template-columns:minmax(0,1fr)}.matrix-hero h1{font-size:clamp(2.35rem,10vw,4.4rem)}}
@media(max-width:370px){.matrix-console-bar,.matrix-console-foot,.matrix-form{padding-inline:.65rem}.matrix-query button{padding-inline:.56rem}}

.hero-chips{display:flex;gap:.5rem;justify-content:center;flex-wrap:wrap;margin-top:1.2rem}
.glass-chip{padding:.35rem .85rem;border:1px solid var(--border);background:color-mix(in srgb,var(--card) 70%,transparent);backdrop-filter:blur(8px);border-radius:20px;font-size:.72rem;color:var(--muted);font-family:var(--mono)}
.glass-chip strong{color:var(--accent);font-weight:700}
.hire-contacts{display:flex;gap:.5rem;flex-wrap:wrap;justify-content:center;margin:1.2rem 0 2.2rem;max-width:100%}
#doc-results{margin:.8rem 0 0;border:1px solid var(--border);border-radius:var(--radius);background:var(--card);padding:.7rem .9rem}
#doc-results .cv-label{display:block;margin-bottom:.4rem}
.doc-hit{display:inline-block;margin:.15rem .3rem .15rem 0;padding:.3rem .6rem;border:1px solid var(--border);border-radius:16px;background:var(--bg2);color:var(--text);text-decoration:none;font-size:.74rem;font-family:var(--mono);transition:border-color .15s,color .15s}
.doc-hit:hover{border-color:var(--accent);color:var(--accent)}
.hire-contacts .glass-chip{overflow-wrap:anywhere}
a.glass-chip{color:var(--text);text-decoration:none;transition:border-color .15s,color .15s,transform .15s}
a.glass-chip:hover{border-color:var(--accent);color:var(--accent);transform:translateY(-1px)}
.btn-primary{
  padding:.6rem 1.3rem;border:none;cursor:pointer;text-decoration:none;font-weight:600;font-size:.88rem;color:var(--on-accent);
  background:var(--accent-grad);box-shadow:var(--glow);transition:opacity .15s,transform .15s;display:inline-block;border-radius:var(--radius);
}
.btn-primary:hover{opacity:.92;transform:translateY(-1px)}
.btn-ghost{
  padding:.6rem 1.3rem;border:1px solid var(--border);cursor:pointer;text-decoration:none;font-weight:600;font-size:.88rem;color:var(--text);
  background:var(--card);transition:border-color .15s;display:inline-block;border-radius:var(--radius);
}
.btn-ghost:hover{border-color:var(--accent)}
/* terminal hero prompt */
.term-box{
  max-width:640px;margin:1.8rem auto 0;text-align:left;background:var(--bg2);border:1px solid var(--border);
  border-radius:var(--radius);overflow:hidden;
}
.term-bar{display:flex;align-items:center;gap:.4rem;padding:.4rem .8rem;border-bottom:1px solid var(--border);background:rgba(0,0,0,.2)}
.term-dot{width:10px;height:10px;border-radius:50%}
.term-dot.r{background:#ff5f56}.term-dot.y{background:#ffbd2e}.term-dot.g{background:#27c93f}
.term-title{margin-left:.4rem;font-size:.72rem;color:var(--muted)}
.term-body{padding:1rem;font-size:.85rem;line-height:1.7;min-height:150px}
.term-body .ln{color:var(--muted)}
.term-body .cmd{color:var(--accent)}
.term-body .ok{color:var(--accent2)}
.cursor{display:inline-block;width:9px;height:1.1em;background:var(--accent);vertical-align:text-bottom;animation:blink 1s step-start infinite}
@keyframes blink{50%{opacity:0}}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:.8rem;margin:2rem 0}
.stat{
  background:var(--card);border:1px solid var(--border);padding:1.2rem .8rem;text-align:center;transition:border-color .2s;
}
.stat:hover{border-color:var(--accent)}
.stat-num{display:block;font-size:1.8rem;font-weight:700;color:var(--accent);letter-spacing:-.01em}
.stat-label{color:var(--muted);font-size:.72rem;text-transform:uppercase;letter-spacing:.1em}
.install{margin:1.5rem 0}
.install-header h2{font-size:1.1rem;margin-bottom:.8rem;letter-spacing:.02em}
.install-box{
  display:flex;align-items:center;gap:.7rem;background:var(--bg2);
  border:1px solid var(--border);padding:.7rem .9rem;flex-wrap:wrap;border-radius:var(--radius);
}
.install-box code{color:var(--accent);font-size:.8rem;font-family:var(--mono);flex:1;min-width:200px;overflow-x:auto}
.copy-btn{
  background:var(--accent);color:var(--on-accent);border:none;padding:.4rem .9rem;cursor:pointer;font-size:.74rem;font-weight:700;border-radius:var(--radius);
}
.copy-btn:hover{opacity:.85}
.install-links{margin-top:.6rem;font-size:.78rem;color:var(--muted)}
.install-links a{color:var(--accent);text-decoration:none}
.install-links a:hover{text-decoration:underline}
.dashboard{margin:2.5rem 0}
.dashboard h2{font-size:1.15rem;margin-bottom:1rem;letter-spacing:.02em}
.dash-list{display:flex;flex-direction:column;gap:.4rem}
.dash-row{display:grid;grid-template-columns:110px 1fr 40px;gap:.8rem;align-items:center}
.dash-name{font-family:var(--mono);font-size:.78rem;color:var(--muted);text-transform:capitalize}
.dash-bar{height:14px;background:rgba(0,0,0,.3);border:1px solid var(--border);overflow:hidden}
.dash-fill{height:100%;transition:width .6s ease;min-width:4px}
.dash-count{font-family:var(--mono);font-size:.78rem;text-align:right;color:var(--muted)}
.search-section{margin:2rem 0 1.5rem}
.search-row{display:flex;gap:.6rem;flex-wrap:wrap}
.search{
  flex:1;min-width:200px;padding:.85rem 1rem;font-size:.9rem;color:var(--text);
  background:var(--bg2);border:1px solid var(--border);outline:none;font-family:var(--mono);border-radius:var(--radius);
}
.search:focus{border-color:var(--accent)}
.sort{
  padding:.85rem .9rem;font-size:.8rem;color:var(--text);
  background:var(--bg2);border:1px solid var(--border);outline:none;cursor:pointer;font-family:var(--mono);border-radius:var(--radius);
}
.sort:hover{border-color:var(--accent)}
.pills{display:flex;flex-wrap:wrap;gap:.4rem;margin-top:.9rem}
.pill{
  display:inline-flex;align-items:center;gap:.4rem;padding:.32rem .7rem;border:1px solid var(--border);
  background:var(--card);color:var(--text);cursor:pointer;font-size:.75rem;font-weight:500;font-family:var(--mono);transition:all .12s;
}
.pill:hover{border-color:var(--dc,#53f783);transform:translateY(-1px)}
.pill.active{background:var(--dc,#53f783);border-color:var(--dc,#53f783);color:#080b0a}
.pill-count{font-size:.62rem;opacity:.7;background:rgba(0,0,0,.2);padding:.05rem .45rem}
.pill.active .pill-count{background:rgba(0,0,0,.12);color:#080b0a;opacity:1}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:.8rem}
.card{
  position:relative;background:var(--card);border:1px solid var(--border);
  padding:1rem 1.1rem;transition:border-color .15s,transform .15s;text-decoration:none;color:inherit;display:block;border-radius:var(--radius);
  content-visibility:auto;contain-intrinsic-size:auto 240px;
}
.card::before{content:"";position:absolute;inset:0 0 auto 0;height:2px;background:var(--accent-grad);opacity:0;transition:opacity .2s;border-radius:var(--radius) var(--radius) 0 0}
.card:hover{transform:translateY(-3px);border-color:var(--accent);box-shadow:var(--glow)}
.card:hover::before{opacity:.8}
.card-top{display:flex;align-items:center;justify-content:space-between;gap:.5rem}
.card-name{font-family:var(--mono);font-weight:700;font-size:.9rem;color:var(--accent);min-width:0;overflow-wrap:anywhere}
.card-name::before{content:"$ ";opacity:.5}
.card-desc{color:var(--text);font:400 .875rem/1.55 var(--reading);margin:.5rem 0}
.card-code{
  background:var(--bg2);border:1px solid var(--border);padding:.5rem .7rem;margin:0 0 .5rem;font-family:var(--mono);font-size:.66rem;line-height:1.4;white-space:pre-wrap;overflow-wrap:anywhere;color:#a4d3b1;
}
.card-score{margin:.2rem 0 .4rem}
.score-row{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:.3rem;font-size:.74rem}
.score-row span{color:var(--muted);text-transform:uppercase;letter-spacing:.07em;font-size:.6rem}
.score-row strong{color:var(--accent);font-family:var(--mono)}
.bar{height:4px;background:rgba(0,0,0,.3);overflow:hidden}
.bar-fill{height:100%;transition:width .4s ease}
.card-meta{display:flex;gap:.4rem;flex-wrap:wrap;margin-bottom:.5rem;font-size:.62rem;color:var(--muted)}
.card-meta span{border:1px solid var(--border);padding:.1rem .4rem;font-family:var(--mono)}
.card-tags{display:flex;flex-wrap:wrap;gap:.3rem;margin-bottom:.6rem}
.tag{
  font-size:.62rem;padding:.1rem .45rem;color:var(--muted);border:1px solid var(--border);
}
.card-domain{font-size:.64rem;font-weight:700;text-transform:uppercase;letter-spacing:.09em;color:var(--text);border-inline-start:2px solid var(--domain-accent,var(--ac-line));padding-inline-start:.35rem}
.empty{text-align:center;color:var(--muted);padding:3rem 0;font-size:1rem}
footer{margin-top:3rem;text-align:center;color:var(--muted);font-size:.78rem}
footer p{margin:.3rem 0}
footer a{color:var(--accent);text-decoration:none}
footer a:hover{text-decoration:underline}
.project-credit{font-family:var(--display)}
.result-pager{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:.85rem;margin:1.25rem 0}
.result-pager button{min-height:44px;min-width:44px}
.result-pager button:disabled{cursor:not-allowed;opacity:.65}
.result-pager[hidden]{display:none}
.toast{
  position:fixed;bottom:2rem;left:50%;transform:translateX(-50%) translateY(20px);
  background:var(--bg2);border:1px solid var(--accent);color:var(--text);
  padding:.6rem 1.2rem;font-size:.78rem;opacity:0;pointer-events:none;
  transition:opacity .25s,transform .25s;z-index:100;max-width:90vw;font-family:var(--mono);
}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
.skill-page{max-width:900px;margin:0 auto}
.skill-page-head{padding:1.5rem 0 1rem}
.skill-page-badges{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center}
.domain-chip{
  display:inline-block;padding:.22rem .7rem;font-size:.7rem;font-weight:600;text-transform:uppercase;letter-spacing:.07em;border:1px solid;
}
.skill-page-title{font-size:1.9rem;font-weight:700;letter-spacing:-.01em;margin:.8rem 0 .4rem}
.skill-page-desc{color:var(--text);font:400 1rem/1.6 var(--reading);max-width:68ch}
.skill-page-meta{display:flex;flex-wrap:wrap;gap:1rem;margin:1rem 0;font-size:.78rem;color:var(--muted);overflow-wrap:anywhere}
.skill-page-meta strong{color:var(--accent);font-family:var(--mono)}
.skill-page-actions{display:flex;gap:.7rem;margin:1rem 0}
.skill-page-models{display:flex;gap:.4rem;flex-wrap:wrap;margin:0 0 1.5rem;align-items:center}
.page-nav{display:flex;justify-content:space-between;gap:1rem;margin:1.2rem 0}
.page-nav-link{color:var(--accent);text-decoration:none;font-size:.82rem}
.page-nav-link:hover{text-decoration:underline}
.guide-page-nav .page-nav-link{min-width:0;overflow-wrap:anywhere}
.guide-page-nav > a:last-child{text-align:right}
.skill-page-body{font-family:var(--reading);line-height:1.65;overflow-wrap:anywhere}
.skill-page-body code,.skill-page-body pre,.skill-page-body kbd{font-family:var(--mono)}
.skill-page-body h1{font-size:1.4rem;margin:1.4rem 0 .6rem}
.skill-page-body h2{font-size:1.15rem;margin:1.3rem 0 .5rem;letter-spacing:.01em}
.skill-page-body h3{font-size:1rem;margin:1.1rem 0 .5rem}
.skill-page-body p{margin:.55rem 0;color:var(--text);font-size:1rem}
.skill-page-body ul,.skill-page-body ol{margin:.5rem 0 .5rem 1.5rem}
.skill-page-body a{color:var(--accent);text-underline-offset:.18em}
#main-content{scroll-margin-top:75px}
@media(max-width:760px){#main-content{scroll-margin-top:160px}}
.skill-page-body li{margin:.25rem 0;font-size:1rem}
.skill-page-body blockquote{border-left:2px solid var(--accent);padding-left:.9rem;color:var(--muted);margin:.8rem 0}
.skill-page-body .ordered{margin:.3rem 0;color:var(--text);font-size:1rem}
.codeblock{position:relative;margin:1rem 0;background:var(--bg2);border:1px solid var(--border);overflow:hidden;border-radius:var(--radius)}
.code{display:block;padding:.9rem;overflow-x:auto;font-family:var(--mono);font-size:.74rem;line-height:1.5;color:var(--text)}
.code-copy{position:absolute;top:.4rem;right:.4rem;font-size:.62rem;padding:.2rem .5rem}
.domain-page{max-width:900px;margin:0 auto}
.domain-page-head{padding:1.5rem 0 1rem}
.domain-page-head h1{font-size:1.8rem;font-weight:700;margin:.7rem 0 .3rem}
.domain-page-head p{color:var(--muted)}
.domain-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:.6rem;margin:1.5rem 0}
.domain-skill{
  display:flex;justify-content:space-between;align-items:center;gap:.6rem;padding:.7rem .9rem;
  background:var(--card);border:1px solid var(--border);text-decoration:none;color:inherit;transition:border-color .15s;
}
.domain-skill:hover{border-color:var(--accent)}
.domain-skill-name{font-family:var(--mono);font-size:.8rem}
.domain-skill-score{font-family:var(--mono);font-size:.72rem;color:var(--accent)}
.back-link{margin-top:1.5rem}
.back-link a{color:var(--accent);text-decoration:none}
.back-link a:hover{text-decoration:underline}
@media (max-width:1000px){
  .nav-inner{flex-wrap:wrap;gap:.75rem}
  .nav-right{width:100%;min-width:0;flex-wrap:wrap;gap:.5rem 1rem}
}
@media (max-width:600px){
  .container{padding:1.4rem 1rem 2.5rem}
  .cards{grid-template-columns:minmax(0,1fr)}
  .install-box{flex-direction:column;align-items:stretch}
  .dash-row{grid-template-columns:80px 1fr 34px}
  .skill-page-title{font-size:1.4rem}
}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .hero-badge{color:#146832;background:rgba(20,104,50,.08)}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .card-name{color:#146832}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .card-name::before{opacity:.4}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .card-code{color:#2a5a3a}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .term-box{background:#edf3ef}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .term-body{color:#14321f}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .term-body .ln{color:#4a6a52}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .install-box{background:#edf3ef}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .bar{background:rgba(20,80,40,.12)}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .dash-bar{background:rgba(20,80,40,.1)}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .codeblock{background:#edf3ef}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .pill-count{background:var(--bg2);color:var(--text);opacity:1}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .bg-glow{
  background:
    radial-gradient(700px 500px at 15% -10%,rgba(20,104,50,.06),transparent 60%),
    radial-gradient(800px 500px at 90% 0%,rgba(0,127,106,.05),transparent 60%);
}
/* ===== animations + expressiveness upgrade ===== */
.orb{position:absolute;border-radius:50%;filter:blur(70px);opacity:.5;animation:drift 14s ease-in-out infinite alternate}
.orb-a{width:420px;height:420px;left:-120px;top:-140px;background:radial-gradient(circle,rgba(83,247,131,.22),transparent 70%)}
.orb-b{width:520px;height:520px;right:-160px;top:-100px;background:radial-gradient(circle,rgba(130,255,186,.16),transparent 70%);animation-delay:-5s}
.orb-c{width:360px;height:360px;left:40%;top:40%;background:radial-gradient(circle,rgba(139,92,246,.14),transparent 70%);animation-delay:-9s}
@keyframes drift{from{transform:translate(0,0) scale(1)}to{transform:translate(60px,40px) scale(1.12)}}
.hero h1 .gradient{background:linear-gradient(90deg,var(--accent),var(--accent2),var(--accent));background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent;animation:gradShift 6s linear infinite}
@keyframes gradShift{to{background-position:200% center}}
.pulse{animation:pulseB 2.6s ease-in-out infinite}
@keyframes pulseB{0%,100%{box-shadow:0 0 0 0 rgba(83,247,131,.35)}50%{box-shadow:0 0 0 8px rgba(83,247,131,0)}}
.shine{position:relative;overflow:hidden}
.shine::after{content:"";position:absolute;top:0;left:-60%;width:40%;height:100%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.5),transparent);transform:skewX(-20deg);animation:shineMove 3.2s ease-in-out infinite}
@keyframes shineMove{0%{left:-60%}60%,100%{left:130%}}
.reveal{opacity:0;transform:translateY(18px);transition:opacity .6s ease,transform .6s ease}
.reveal.in{opacity:1;transform:none}
.term-line{animation:fadeSlide .4s ease}
@keyframes fadeSlide{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}
.h-sub{color:var(--muted);font-weight:400;font-size:.82rem}
.how{margin:2.2rem 0}
.how h2,.roadmaps-teaser h2,.search-section h2{font-size:1.25rem;margin-bottom:1rem;letter-spacing:.02em}
.how-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:.8rem}
.how-card{background:var(--card);border:1px solid var(--border);padding:1.1rem 1.2rem;border-radius:var(--radius);transition:transform .18s,border-color .18s;position:relative;overflow:hidden}
.how-card:hover{transform:translateY(-4px) scale(1.01);border-color:var(--accent)}
.how-card::before{content:"";position:absolute;inset:0 0 auto 0;height:2px;background:linear-gradient(90deg,var(--accent),var(--accent2));opacity:.7}
.how-num{font-family:var(--mono);color:var(--accent);font-size:.75rem;letter-spacing:.15em}
.how-card h3{margin:.3rem 0 .3rem;font-size:1rem}
.how-card p{color:var(--muted);font-size:.82rem}
.how-card code{color:var(--accent);font-size:.75rem}
.agent-tabs{display:flex;gap:.4rem;flex-wrap:wrap;margin-bottom:.7rem}
.agent-tab{padding:.4rem .9rem;background:var(--card);border:1px solid var(--border);color:var(--muted);cursor:pointer;font-family:var(--mono);font-size:.75rem;border-radius:20px;transition:all .15s}
.agent-tab:hover{color:var(--text);border-color:var(--accent);transform:translateY(-1px)}
.agent-tab.active{background:var(--accent);color:var(--on-accent);border-color:var(--accent);font-weight:700}
.tabs{display:flex;gap:.35rem;justify-content:center;flex-wrap:wrap;margin:1.8rem auto 1.4rem;position:sticky;top:57px;z-index:40;width:fit-content;max-width:96vw;background:color-mix(in srgb,var(--bg2) 78%,transparent);backdrop-filter:blur(14px);padding:.45rem;border:1px solid var(--border);border-radius:14px;box-shadow:var(--menu-shadow)}
.tab-btn{display:inline-flex;align-items:center;gap:.45rem;padding:.55rem 1.15rem;background:transparent;border:1px solid transparent;color:var(--muted);cursor:pointer;font-family:var(--mono);font-size:.8rem;font-weight:600;border-radius:9px;transition:color .15s,background .2s,transform .15s,box-shadow .2s;position:relative}
.tab-btn::after{content:"";position:absolute;left:20%;right:20%;bottom:-6px;height:2px;border-radius:2px;background:var(--accent-grad);opacity:0;transition:opacity .2s}
.tab-btn:hover{color:var(--text);transform:translateY(-1px)}
.tab-btn.active{background:linear-gradient(135deg,rgba(83,247,131,.16),rgba(130,255,186,.12));color:var(--accent);border-color:rgba(83,247,131,.35);box-shadow:var(--glow)}
.tab-btn.active::after{opacity:1}
.tab-count{font-size:.6rem;font-weight:800;padding:.08rem .4rem;border-radius:10px;background:rgba(0,0,0,.25);color:var(--muted);font-family:var(--mono)}
.tab-count.live{background:rgba(83,247,131,.15);color:var(--accent)}
.tab-btn.active .tab-count{background:rgba(83,247,131,.22);color:var(--accent)}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .tab-btn.active{background:linear-gradient(135deg,rgba(20,104,50,.14),rgba(0,127,106,.1));border-color:rgba(20,104,50,.4)}
.tab-btn.active .soon-pill{background:#080b0a;color:var(--accent);animation:none}
.tab-panel{display:none}
.tab-panel.active{display:block;animation:fadeSlide .35s ease}
.soon-pill{display:inline-block;background:#f59e0b;color:#080b0a;font-size:.6rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;padding:.1rem .45rem;border-radius:20px;margin-left:.4rem;vertical-align:middle;animation:pulseB 2s infinite}
.soon-pill.big{font-size:.68rem;padding:.2rem .7rem}
.soon-dot{background:#f59e0b;color:#080b0a;font-size:.55rem;font-weight:800;border-radius:10px;padding:.05rem .35rem;margin-left:.35rem;text-transform:uppercase;letter-spacing:.06em}
.nav-hot{border:1px solid rgba(245,158,11,.5);border-radius:20px;padding:.15rem .6rem !important}
.nav-hot::before{display:none}
.roadmaps-teaser{margin:2.5rem 0;padding:1.6rem;border:1px solid var(--border);background:linear-gradient(180deg,rgba(83,247,131,.05),transparent);border-radius:8px;text-align:center}
.rm-head p{color:var(--muted);font-size:.85rem;margin:.4rem 0 1rem}
.rm-strip{display:flex;flex-wrap:wrap;gap:.5rem;justify-content:center;margin:1rem 0 1.3rem}
.rm-chip{display:inline-flex;align-items:center;gap:.45rem;padding:.45rem .85rem;background:var(--card);border:1px solid var(--border);border-radius:24px;color:var(--text);text-decoration:none;font-size:.78rem;font-family:var(--mono);animation:fadeSlide .5s ease backwards;transition:transform .15s,border-color .15s}
.rm-chip:hover{transform:translateY(-2px) scale(1.03);border-color:var(--accent)}
.rm-chip.more{border-style:dashed;color:var(--muted)}
.rm-ico{font-size:.9rem}
/* roadmaps page */
.rm-page{max-width:1000px;margin:0 auto}
.rm-hero{text-align:center;padding:1rem 0 1.5rem}
.rm-hero h1{font-size:clamp(1.6rem,4vw,2.4rem)}
.rm-hero p{color:var(--muted);max-width:640px;margin:.6rem auto}
.rm-tabs{display:flex;flex-wrap:wrap;gap:.45rem;justify-content:center;margin:1.2rem 0}
.rm-tab{padding:.45rem .95rem;border:1px solid var(--border);background:var(--card);color:var(--text);border-radius:24px;cursor:pointer;font-family:var(--mono);font-size:.76rem;transition:all .15s}
.rm-tab:hover{border-color:var(--dc,#53f783);transform:translateY(-1px)}
.rm-tab.active{background:var(--dc,#53f783);color:#080b0a;border-color:var(--dc,#53f783);font-weight:700}
.rm-detail{margin-top:1.2rem;border:1px solid var(--border);border-radius:8px;background:var(--card);padding:1.4rem;animation:fadeSlide .35s ease}
.rm-detail-head{display:flex;align-items:center;gap:.8rem;flex-wrap:wrap}
.rm-detail-head h2{font-size:1.3rem}
.rm-tag{font-size:.7rem;color:var(--muted);border:1px solid var(--border);padding:.15rem .6rem;border-radius:20px}
.rm-timeline{display:grid;grid-template-columns:minmax(0,1fr);gap:.7rem;margin-top:1.1rem}
.rm-stage{min-width:0;border:1px dashed var(--border);border-left:3px solid var(--accent);border-radius:6px;padding:.8rem 1rem;background:var(--bg2)}
.rm-stage h3{font-size:.85rem;display:flex;align-items:baseline;gap:.5rem;flex-wrap:wrap}
.rm-stage p{color:var(--text);font:400 .875rem/1.55 var(--reading);margin-top:.25rem;overflow-wrap:anywhere}
.rm-note{margin-top:1rem;color:var(--muted);font-size:.78rem;text-align:center}
.roadmaps-teaser .rm-detail{text-align:left}
.roadmaps-teaser .rm-stage li{text-align:left}
.live-pill{display:inline-block;background:var(--accent);color:var(--on-accent);font-size:.6rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;padding:.1rem .45rem;border-radius:20px;margin-left:.4rem;vertical-align:middle}
.live-pill.big{font-size:.68rem;padding:.2rem .7rem}
.rm-detail-actions{display:flex;gap:.6rem;flex-wrap:wrap;margin-top:1rem}
.rm-stage ul{margin:.45rem 0 .1rem 1.1rem;color:var(--muted);font-size:.78rem}
.rm-stage li{margin:.2rem 0;font:400 .875rem/1.55 var(--reading)}
body:has(.rm-page) > .nav{position:static}
.rm-stage[id]{scroll-margin-top:1rem}
.rm-detail-actions + .rm-timeline{margin-top:.8rem}
.rm-learning{margin-top:.75rem;padding-top:.7rem;border-top:1px solid var(--border);overflow-wrap:anywhere}
.rm-learning h4{font-size:.875rem;color:var(--text);margin:0 0 .35rem}
.rm-learning li,.rm-learning dl{color:var(--text)}
.rm-learning a{color:inherit;text-decoration:underline;text-underline-offset:.15em}
.rm-reading-lang{border:1px solid var(--border);border-radius:.25rem;padding:.03rem .3rem;font-size:.72rem}
.rm-learning dl{display:grid;gap:.45rem;margin:.6rem 0 0;font:400 .875rem/1.55 var(--reading)}
.rm-learning dt{font-weight:700}
.rm-learning dd{margin:0}
.journey-intro{margin:clamp(1.2rem,4vw,3.1rem) 0 1.3rem;max-width:72ch}
.journey-kicker{font:650 .76rem/1.3 var(--mono);color:var(--accent);letter-spacing:.09em;margin:0 0 .55rem}
.journey-intro h1{font-size:clamp(2rem,5.8vw,4.4rem);line-height:1.03;letter-spacing:-.065em;margin:.45rem 0 .8rem;max-width:18ch}
.journey-intro>p:not(.journey-kicker){font:400 1rem/1.6 var(--reading);color:var(--text);max-width:58ch}
.journey-jumps,.journey-step-nav{display:flex;flex-wrap:wrap;gap:.45rem;margin:.9rem 0 1rem}
.journey-jumps a,.journey-step-link{min-height:44px;display:inline-flex;align-items:center;line-height:1.25;max-width:100%}
.journey-level{padding:1rem 0 1.3rem;scroll-margin-top:1rem}
.journey-level>header{border-top:1px solid var(--border);padding:.95rem 0}
.journey-level h2{margin:0 0 .25rem;font-size:clamp(1.22rem,3vw,1.65rem)}
.journey-level header p{margin:0;max-width:65ch;color:var(--text);font:400 .92rem/1.5 var(--reading)}
.journey-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16.5rem),1fr));gap:.72rem}
.journey-card{scroll-margin-top:1rem;border:1px solid var(--border);border-top:2px solid var(--accent);border-radius:.45rem;background:var(--bg2);padding:.88rem;color:var(--text);text-decoration:none;display:flex;flex-direction:column;min-width:0;overflow-wrap:anywhere}
.journey-card:hover,.journey-card:focus-visible{border-color:var(--accent)}
.journey-card-meta{display:flex;justify-content:space-between;gap:.5rem;font:500 .73rem/1.4 var(--mono);color:var(--muted)}
.journey-card h3{line-height:1.2;margin:.62rem 0 .36rem;font-size:1.1rem}
.journey-card p{margin:0 0 .9rem;color:var(--text);font:400 .93rem/1.48 var(--reading)}
.journey-card-open{margin-top:auto;color:var(--accent);text-decoration:underline;text-underline-offset:.13em}
.journey-card:focus-visible,.journey-start:focus-visible,.journey-step-link:focus-visible,.journey-reading summary:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.journey-brief{border:1px solid var(--border);border-left:3px solid var(--accent);background:var(--bg2);border-radius:.45rem;margin:1rem 0;padding:clamp(.8rem,3vw,1.3rem);overflow-wrap:anywhere}
.journey-project{margin:0;font-size:clamp(1.17rem,4vw,1.8rem);line-height:1.25;color:var(--text);font-weight:680;max-width:47ch}
.journey-facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr));gap:.65rem;margin:.95rem 0}
.journey-facts>div,.journey-evidence>div{padding:.58rem .68rem;border:1px solid var(--border);border-radius:.27rem;min-width:0}
.journey-facts dt,.journey-evidence dt{font-weight:700;font-size:.8rem;color:var(--text)}
.journey-facts dd,.journey-evidence dd{margin:.2rem 0 0;font:400 .93rem/1.5 var(--reading);color:var(--text)}
.journey-first{border-color:var(--accent)!important}
.journey-start{min-height:44px;max-width:100%;white-space:normal}
.journey-step-link{gap:.48rem;text-decoration:none;color:var(--text);border:1px solid var(--border);border-radius:.27rem;padding:.34rem .55rem;overflow-wrap:anywhere}
.journey-step-link:hover{border-color:var(--accent)}
.journey-step-link>span:first-child,.journey-stage-number{font:650 .82rem/1 var(--mono);color:var(--accent)}
.rm-stage[data-checkpoint]{background:var(--bg2);border-style:solid}
.rm-stage[data-checkpoint] h3{font-size:clamp(1.12rem,2.7vw,1.5rem);line-height:1.22}
.journey-stage-marker{font:500 .71rem/1.3 var(--mono);color:var(--muted)}
.journey-steps{margin:.35rem 0 .65rem;padding-left:1.3rem;color:var(--text)}
.journey-steps li{margin:.35rem 0}
.journey-reading{margin-top:.65rem;border-top:1px solid var(--border)}
.journey-reading summary{cursor:pointer;min-height:44px;padding:.68rem 0;color:var(--accent);font-weight:600}
.journey-extensions>p{margin:.25rem 0 .65rem;max-width:58ch;font:400 .93rem/1.5 var(--reading)}
.journey-extensions ul{display:grid;gap:.35rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,18rem),1fr));list-style:none;padding:0}
.journey-extensions a{display:block;min-height:44px;padding:.45rem .62rem;border:1px solid var(--border);border-radius:.3rem;overflow-wrap:anywhere;color:var(--text)}
.journey-actions{display:flex;flex-wrap:wrap;gap:.58rem;align-items:center}
.journey-progress{margin:.58rem 0 0;font-size:.85rem;color:var(--muted)}
.journey-mark{margin-top:.5rem;min-height:44px;white-space:normal;overflow-wrap:anywhere}
.journey-mark[aria-pressed="true"]{border-color:var(--accent)}
.journey-mark[hidden],.journey-progress[hidden]{display:none}

@media(min-width:760px){.rm-learning dl{grid-template-columns:repeat(2,minmax(0,1fr));gap:.65rem 1.2rem}}

.rm-related{margin-top:1.2rem}
.rm-related h3{font-size:.85rem;margin-bottom:.5rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}
.rm-chips{display:flex;flex-wrap:wrap;gap:.45rem}
.ru-badge{display:inline-block;background:var(--accent2);color:var(--on-accent);font-size:.6rem;font-weight:800;padding:.1rem .4rem;border-radius:3px;letter-spacing:.05em}
@media (max-width:600px){.rm-detail{padding:1rem}.how-grid{grid-template-columns:1fr}}
.live-dot{background:var(--accent);color:var(--on-accent);font-size:.55rem;font-weight:800;border-radius:10px;padding:.05rem .35rem;margin-left:.35rem;text-transform:uppercase;letter-spacing:.06em;animation:pulseB 2.4s infinite}
.nav-hot:has(.live-dot){border-color:rgba(83,247,131,.55)}
.tier-head{margin:2.2rem 0 .9rem}
.tier-head h2{font-size:1.15rem;letter-spacing:.02em;border-bottom:1px solid var(--border);padding-bottom:.5rem}
.guide-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:.8rem;margin-top:1rem}
.guide-card{display:flex;flex-direction:column;gap:.4rem;background:var(--card);border:1px solid var(--border);padding:1rem 1.1rem;text-decoration:none;color:inherit;transition:border-color .15s,transform .15s;border-radius:var(--radius)}
.guide-card{position:relative}
.guide-card::after{content:"→";position:absolute;right:1rem;top:1rem;opacity:0;transform:translateX(-6px);transition:all .2s;color:var(--accent);font-family:var(--mono)}
.guide-card:hover::after{opacity:1;transform:none}
.guide-card:hover{transform:translateY(-3px);border-color:var(--accent);box-shadow:var(--glow)}
.guide-num{font-family:var(--mono);font-weight:700;font-size:.72rem;letter-spacing:.12em;background:var(--accent-grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.guide-card-title{font:700 .95rem/1.35 var(--reading);overflow-wrap:anywhere}
.guide-card-excerpt{color:var(--text);font:400 .875rem/1.55 var(--reading);overflow-wrap:anywhere}
.guide-card-meta{display:flex;gap:.4rem;flex-wrap:wrap;align-items:center;margin-top:auto;padding-top:.4rem}
.guide-words{font-size:.66rem;color:var(--muted);font-family:var(--mono)}
.prompt-block{margin:1.1rem 0;border:1px solid var(--border);border-radius:var(--radius);background:var(--bg2);overflow:hidden;min-width:0}
.prompt-head{padding:.45rem .7rem;border-bottom:1px solid var(--border);background:rgba(83,247,131,.06);font-size:.72rem;color:var(--muted);font-family:var(--mono)}
.prompt-head code{color:var(--accent)}
.prompt-block .skill-page-body{padding:.6rem .9rem}
.cv-label{margin-top:.7rem;font-size:.66rem;color:var(--muted);text-transform:uppercase;letter-spacing:.09em}
.guide-page{max-width:900px;margin:0 auto}
.guide-body h2{border-bottom:1px solid var(--border);padding-bottom:.3rem}
.md-table{overflow-x:auto;margin:1rem 0;border:1px solid var(--border);background:var(--bg2);border-radius:var(--radius)}
.md-table table{border-collapse:collapse;width:100%;font-size:.78rem}
.md-table th,.md-table td{border:1px solid var(--border);padding:.4rem .6rem;text-align:left;vertical-align:top}
.md-table th{background:rgba(83,247,131,.08);color:var(--accent);font-family:var(--mono);font-size:.72rem}
ul.task-list{list-style:none;margin-left:.2rem}
ul.task-list li.task{display:flex;align-items:baseline;gap:.5rem}
ul.task-list input[type=checkbox]{accent-color:var(--accent);flex:none}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .md-table{background:#edf3ef}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .md-table th{background:rgba(20,104,50,.1);color:#146832}
@media (max-width:600px){.guide-grid{grid-template-columns:1fr}}
/* Keep the catalog palette without continuously repainting the first screen. */
.catalog-system-fonts .orb{display:none}
.catalog-system-fonts .hero h1 .gradient,.catalog-system-fonts .hero .pulse,.catalog-system-fonts .hero .shine::after{animation:none}
.catalog-system-fonts .nav,.catalog-system-fonts .glass-chip,.catalog-system-fonts .tabs{backdrop-filter:none}
.catalog-system-fonts .search-section.reveal,.catalog-system-fonts .hero.reveal{opacity:1;transform:none}
/* Opaque light surfaces and calm interaction states. */
:is(body[data-theme="light"],html[data-site-theme="light"] body) .bg-glow,:is(body[data-theme="light"],html[data-site-theme="light"] body) .orb{display:none}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .shine::after{display:none}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .pulse,:is(body[data-theme="light"],html[data-site-theme="light"] body) .hero h1 .gradient,:is(body[data-theme="light"],html[data-site-theme="light"] body) .cursor{animation:none}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .hero h1 .gradient{background:none;color:var(--accent)}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .nav-logo svg{filter:none}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .nav,:is(body[data-theme="light"],html[data-site-theme="light"] body) .tabs,:is(body[data-theme="light"],html[data-site-theme="light"] body) .glass-chip{backdrop-filter:none}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .tabs,:is(body[data-theme="light"],html[data-site-theme="light"] body) .term-bar,:is(body[data-theme="light"],html[data-site-theme="light"] body) .glass-chip{background:var(--bg2)}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .tab-count,:is(body[data-theme="light"],html[data-site-theme="light"] body) .soon-pill,:is(body[data-theme="light"],html[data-site-theme="light"] body) .tab-btn.active .soon-pill{background:#dceee2;color:var(--accent)}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .pill.active{background:#dceee2;color:var(--text);border-color:var(--accent)}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .pill.active .pill-count{color:var(--text)}
@media(max-width:1000px){
  .catalog-system-fonts .nav{position:static}
  .catalog-system-fonts .tabs{top:0;background:var(--bg2)}
}
.matrix-nav-menu{display:none}
@media(max-width:760px){
  .catalog-system-fonts .nav-inner{position:relative;gap:.35rem}
  .catalog-system-fonts .nav-right{width:auto;flex-wrap:nowrap;gap:.3rem}
  .catalog-system-fonts .nav-right>a{display:none}
  .catalog-system-fonts .nav-right>button{width:40px;min-width:40px;min-height:44px;padding-inline:0}
  .matrix-nav-menu{display:block}
  .matrix-nav-menu summary{list-style:none;min-width:44px;min-height:44px;display:grid;place-items:center;background:var(--card);border:1px solid var(--border);color:var(--accent);cursor:pointer}
  .matrix-nav-menu summary::-webkit-details-marker{display:none}
  .matrix-nav-menu summary:focus-visible,.matrix-nav-panel a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
  .matrix-nav-panel{position:absolute;top:100%;inset-inline:1rem;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.25rem;padding:.6rem;background:var(--bg2);border:1px solid var(--border);box-shadow:var(--menu-shadow)}
  .catalog-system-fonts .matrix-nav-panel .nav-link{display:flex;align-items:center;min-height:44px;padding-inline:.3rem;line-height:1.25;overflow-wrap:anywhere}
}
@media(max-width:560px){
  .catalog-system-fonts .nav-inner{padding:.5rem 1rem}
  .hero-cta .btn-primary,.hero-cta .btn-ghost{min-height:44px}
  .catalog-system-fonts .nav-link{min-height:33px;align-items:center;font-size:.79rem}
  .catalog-system-fonts .tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));width:100%;max-width:none;gap:.2rem}
  .catalog-system-fonts .tab-btn{min-height:44px;padding:.3rem .35rem;justify-content:center;text-align:center;font-size:.69rem}
  .catalog-system-fonts .tab-btn::after{bottom:0}
}
.domain-chip[style]{color:var(--text)!important}
.skill-page-body .code{white-space:pre-wrap;overflow-wrap:anywhere}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .rm-detail,:is(body[data-theme="light"],html[data-site-theme="light"] body) .rm-chip,:is(body[data-theme="light"],html[data-site-theme="light"] body) .tab-panel,:is(body[data-theme="light"],html[data-site-theme="light"] body) .live-dot,:is(body[data-theme="light"],html[data-site-theme="light"] body) .soon-pill{animation:none}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .roadmaps-teaser{background:var(--card)}
:is(body[data-theme="light"],html[data-site-theme="light"] body) .rm-tab.active{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{animation:none !important;transition:none !important}.reveal{opacity:1;transform:none}}
"""
    raw_len = len(css)
    css = minify_css(css)
    (output_dir / "style.css").write_text(css, encoding="utf-8")
    print(f"Stylesheet written to {output_dir / 'style.css'} ({raw_len} -> {len(css)} bytes)")


def build_site_js(output_dir: Path) -> None:
    src = Path(__file__).resolve().parent.parent / "assets" / "site.js"
    dst = output_dir / "site.js"
    dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"Shared script written to {dst}")


def build_search_index(catalog_path: Path, output_dir: Path, source_dir: Path | None = None) -> None:
    root = source_dir or Path(__file__).resolve().parent.parent
    _meta, skills, _metrics = load_all(catalog_path)
    index = []
    for s in sorted(skills, key=lambda x: x["name"]):
        ru_path = Path(s["path"]).parent / "SKILL.ru.md"
        ru_blob = skill_search_text(ru_path) if ru_path.exists() else ""
        index.append({
            "kind": "skill",
            "name": s["name"],
            "category": s["category"],
            "content": skill_search_text(Path(s["path"]))[:1500],
            "content_ru": ru_blob[:1500],
        })
    # docs entries: guides, prompts, conveyors - searchable on the portal
    prompt_owner: dict[str, str] = {}
    conveyors = load_conveyors(source_dir)
    for c in conveyors:
        for stage in c["stages"]:
            for slug in stage.get("prompts", []):
                prompt_owner.setdefault(slug, c["slug"])
    for g in searchable_guides(root):
        index.append({
            "kind": "doc", "name": g["slug"], "category": "guide",
            "title": "🗺️ " + g["title"],
            "path": f"guides/{g['slug']}.html",
            "content": md_search_blob(root / "roadmaps" / "guides" / f"{g['slug']}.md", 1200),
        })
    for slug, owner in sorted(prompt_owner.items()):
        index.append({
            "kind": "doc", "name": slug, "category": "prompt",
            "title": "📝 " + slug,
            "path": f"conveyors/{owner}.html",
            "content": md_search_blob(root / "prompts" / f"{slug}.md", 1200)
            + " " + md_search_blob(root / "prompts" / f"{slug}.ru.md", 600),
        })
    for c in conveyors:
        blob = " ".join(
            [c["name"], c.get("tagline", "")]
            + [st.get("title", "") + " " + st.get("goal", "") for st in c["stages"]]
        ).lower()
        index.append({
            "kind": "doc", "name": c["slug"], "category": "conveyor",
            "title": "🏭 " + c["name"],
            "path": f"conveyors/{c['slug']}.html",
            "content": blob[:1200],
        })
    out = output_dir / "search-index.json"
    out.write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    print(f"Search index written to {out} ({len(index)} entries)")


def load_roadmap_tracks(source_dir: Path | None = None) -> list[dict]:
    """Load roadmap tracks from roadmaps/*.json (repo root by default).

    Maps live in their own source files, fully independent from the skills
    catalog. Falls back to the built-in ROADMAP_TRACKS seed when the
    directory is absent (e.g. isolated test builds).
    """
    root = source_dir or Path(__file__).resolve().parent.parent
    tracks_dir = root / "roadmaps"
    tracks: list[dict] = []
    if tracks_dir.is_dir():
        for path in sorted(tracks_dir.glob("*.json")):
            try:
                tracks.append(json.loads(path.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                continue
    if tracks:
        return tracks
    # Graceful degradation: corrupt or empty roadmaps/ still yields a site.
    print("warning: no usable roadmap tracks, using built-in seed", file=sys.stderr)
    return [
        {
            "slug": t["slug"], "name": t["name"], "icon": t["icon"],
            "tagline": t["tagline"], "status": t["status"], "eta": t["eta"],
            "catalog_domain": None, "related_skills": [],
            "stages": [{"title": s, "items": ["Map drops soon"], "status": "soon"} for s in t["stages"]],
        }
        for t in ROADMAP_TRACKS
    ]


def rm_status_pill(status: str, big: bool = False) -> str:
    cls = "live-pill" if status == "live" else "soon-pill"
    if big:
        cls += " big"
    return f'<span class="{cls}">{esc(status)}</span>'


def rm_pair(en: str, ru: str | None) -> str:
    """EN text always visible; RU mirror hidden until showSkillLang flips it."""
    if not ru:
        return esc(en)
    return (
        f'<span lang="en" data-slang-body="en">{esc(en)}</span>'
        f'<span lang="ru" data-slang-body="ru" hidden>{esc(ru)}</span>'
    )


def rm_heading(t: dict) -> str:
    return f'{esc(t["icon"])} {rm_pair(t["name"], t.get("name_ru"))} {rm_status_pill(t.get("status", "soon"), big=True)}'


def rm_tagline_html(t: dict) -> str:
    return rm_pair(t["tagline"], t.get("tagline_ru"))


def rm_stage_readings_html(learning: object) -> str:
    """Render two labelled source links without relying on JavaScript."""
    if not isinstance(learning, dict):
        return ""
    readings = []
    for key, en, ru in (("source", "Primary source", "Первоисточник"), ("guide", "Guide", "Гайд")):
        item = learning.get(key)
        if not isinstance(item, dict):
            return ""
        url, title, language = item.get("url"), item.get("title"), item.get("language")
        if (not isinstance(url, str) or not url.startswith("https://")
                or not isinstance(title, str) or language not in ("en", "ru")):
            return ""
        readings.append(
            f'<li>{rm_pair(en, ru)}: <a href="{esc(url)}" hreflang="{language}" rel="noopener">'
            f'<span lang="{language}">{esc(title)}</span></a> <span class="rm-reading-lang">{language.upper()}</span></li>'
        )

    return '<ul>' + "".join(readings) + "</ul>"


def rm_stage_learning_html(learning: object) -> str:
    readings = rm_stage_readings_html(learning)
    if not readings or not isinstance(learning, dict):
        return ""
    steps = []
    for key, en, ru in (("task", "Practice", "Практика"), ("acceptance", "Evidence", "Как проверить")):
        pair = learning.get(key)
        if not isinstance(pair, dict) or not all(isinstance(pair.get(lang), str) for lang in ("en", "ru")):
            return ""
        steps.append(f'<div><dt>{rm_pair(en, ru)}</dt><dd>{rm_pair(pair["en"], pair["ru"])}</dd></div>')
    return ('<section class="rm-learning"><h4>' + rm_pair("Read, practice, verify", "Изучить, сделать, проверить")
            + '</h4>' + readings + '<dl>' + "".join(steps) + '</dl></section>')


def rm_text_pair(pair: dict) -> str:
    return rm_pair(pair["en"], pair.get("ru"))


def rm_checkpoint_html(stage: dict, number: int) -> str:
    checkpoint = stage["checkpoint"]
    learning = stage["learning"]
    title = rm_text_pair(checkpoint["title"])
    heading = rm_pair("Do the work", "Что сделать")
    evidence = rm_pair("What to save", "Что сохранить")
    proof = rm_pair("How to check", "Как проверить результат")
    context = rm_pair("Reading and concepts", "Почитать по ходу")
    steps = "".join(f"<li>{rm_text_pair(step)}</li>" for step in checkpoint["steps"])
    topics = "".join(f"<li>{rm_pair(en, ru)}</li>"
                     for en, ru in zip(stage["items"], stage.get("items_ru", []), strict=False))
    marker = rm_pair("Optional", "По желанию") if checkpoint["optional"] else rm_pair("Core step", "Основной этап")
    core = "false" if checkpoint["optional"] else "true"
    return (
        f'<div class="rm-stage" id="stage-{number}" data-checkpoint="{number}" data-journey-core="{core}">'
        f'<h3><span class="journey-stage-number">{number:02d}</span>{title}'
        f'<span class="journey-stage-marker">{marker}</span></h3>'
        f'<section class="rm-learning" aria-labelledby="plan-{number}">'
        f'<h4 id="plan-{number}">{heading}</h4><ol class="journey-steps">{steps}</ol>'
        f'<dl class="journey-evidence"><div><dt>{evidence}</dt><dd>{rm_text_pair(checkpoint["deliverable"])}</dd></div>'
        f'<div><dt>{proof}</dt><dd>{rm_text_pair(learning["acceptance"])}</dd></div></dl>'
        f'<details class="journey-reading"><summary>{context}</summary>{rm_stage_readings_html(learning)}'
        f'<ul>{topics}</ul></details>'
        f'<button type="button" class="btn-ghost journey-mark" data-journey-mark="{number}" aria-pressed="false" hidden></button>'
        f'</section></div>'
    )


def rm_journey_intro(track: dict) -> str:
    from scripts.roadmap_journeys import LEVELS

    j = track.get("journey")
    if not j:
        return ""
    label = LEVELS[j["level"]]
    chips = "".join(
        f'<a href="#stage-{i}" class="journey-step-link"><span aria-hidden="true">{i:02d}</span>'
        f'{rm_text_pair(stage["checkpoint"]["title"])}</a>'
        for i, stage in enumerate(track["stages"], 1)
    )
    first = rm_pair("Start step 1", "Начать первый этап")
    quick_link = ""
    if track["slug"] == "qa":
        quick_link = (f'<a class="btn-ghost journey-start" href="../academy/qa.html" data-academy-entry="../academy/qa.ru.html">'
                      f'{rm_pair("Open the checkout exercise", "Открыть упражнение с заказом")} →</a>')
    return (
        f'<div class="journey-brief"><p class="journey-kicker">{rm_pair(label["en"], label["ru"])}'
        f'</p><p class="journey-project">{rm_text_pair(j["project"])}</p>'
        f'<dl class="journey-facts">'
        f'<div><dt>{rm_pair("Before you start", "Что нужно знать")}</dt><dd>{rm_text_pair(j["ready"])}</dd></div>'
        f'<div class="journey-first"><dt>{rm_pair("Your first task", "Первая задача")}</dt><dd>{rm_text_pair(j["first"])}</dd></div>'
        f'<div><dt>{rm_pair("What you will have", "Что получится")}</dt><dd>{rm_text_pair(j["result"])}</dd></div></dl>'
        f'<div class="journey-actions"><a class="btn-primary journey-start" data-journey-continue href="#stage-1">{first} '
        f'<span aria-hidden="true">→</span></a>{quick_link}</div>'
        f'<p class="journey-progress" role="status" data-journey-progress hidden></p></div>'
        f'<nav class="journey-step-nav" aria-label="Project steps" data-i18n-aria="journey_steps">{chips}</nav>'
    )


def rm_stage_html(stage: dict, *, stage_number: int | None = None) -> str:
    """Bilingual stage block: EN always; the *_ru mirror is hidden until
    site.js showSkillLang() flips it (auto-applied per reader language)."""
    if stage_number is not None and stage.get("checkpoint"):
        return rm_checkpoint_html(stage, stage_number)
    title = esc(stage.get("title", ""))
    title_ru = stage.get("title_ru")
    if title_ru:
        title = (
            f'<span data-slang-body="en">{title}</span>'
            f'<span data-slang-body="ru" hidden>{esc(title_ru)}</span>'
        )
    anchor = f' id="stage-{stage_number}"' if stage_number is not None else ""
    parts = [f'<div class="rm-stage"{anchor}><h3>▸ ', title, " ", rm_status_pill(stage.get("status", "soon")), "</h3>"]
    items = "".join(f"<li>{esc(i)}</li>" for i in stage.get("items", []))
    if stage.get("items_ru"):
        parts.append(f'<ul data-slang-body="en">{items}</ul>')
        ru_items = "".join(f"<li>{esc(i)}</li>" for i in stage["items_ru"])
        parts.append(f'<ul data-slang-body="ru" hidden>{ru_items}</ul>')
    else:
        parts.append(f"<ul>{items}</ul>")
    if stage_number is not None:
        parts.append(rm_stage_learning_html(stage.get("learning")))
    parts.append("</div>")
    return "".join(parts)


def build_roadmaps(output_dir: Path, source_dir: Path | None = None) -> list[dict]:
    """Build the roadmaps overview, one page per track, and compiled JSON.

    Source: roadmaps/<slug>.json (hand-edited, standalone).
    To plug a real map, replace that track's stages/items and set status
    to live — no template changes needed.
    """
    tracks = load_roadmap_tracks(source_dir)
    live_n, soon_n = rm_statuses(tracks)
    _remember_rm_state(tracks)
    guides = load_guides(source_dir)
    (output_dir / "roadmaps.json").write_text(json.dumps({"tracks": tracks}, indent=2, ensure_ascii=False), encoding="utf-8")

    from scripts.roadmap_journeys import LEVELS

    grouped = {key: [] for key in LEVELS}
    for t in tracks:
        journey = t.get("journey", {})
        key = journey.get("level", "build")
        project = journey.get("project") or {"en": t["tagline"], "ru": t.get("tagline_ru")}
        core = sum(not stage.get("checkpoint", {}).get("optional") for stage in t["stages"])
        extra = len(t["stages"]) - core
        project_summary = rm_pair(project["en"], project.get("ru"))
        core_name = rm_pair("core steps", "основных этапов")
        extra_name = rm_pair("optional", "дополнительно")
        extra_html = f' <span>· {extra} {extra_name}</span>' if extra else ""
        title = rm_pair(t["name"], t.get("name_ru"))
        grouped[key].append(
            f'<a id="{esc(t["slug"])}" class="journey-card" data-journey-link href="roadmaps/{esc(t["slug"])}.html">'
            f'<span class="journey-card-meta"><span>{esc(t["icon"])}</span><span>{core} {core_name}{extra_html}</span></span>'
            f'<h3>{title}</h3><p>{project_summary}</p>'
            f'<span class="journey-card-open">{rm_pair("Open project", "Открыть проект")} <span aria-hidden="true">→</span></span></a>'
        )

    jumps = []
    sections = []
    for key, level in LEVELS.items():
        if not grouped[key]:
            continue
        title = rm_pair(level["en"], level["ru"])
        subtitle = rm_pair(level["en_detail"], level["ru_detail"])
        jumps.append(f'<a class="rm-chip" href="#level-{key}">{title}</a>')
        sections.append(
            f'<section class="journey-level" id="level-{key}" aria-labelledby="title-{key}">'
            f'<header><h2 id="title-{key}">{title}</h2><p>{subtitle}</p></header>'
            f'<div class="journey-grid">{"".join(grouped[key])}</div></section>'
        )

    deep_links = []
    for slug in ("frontend", "backend", "qa", "data", "database", "ai", "devops", "engineering", "mobile"):
        target = next((t for t in tracks if t["slug"] == slug and t.get("journey", {}).get("level") != "advance"), None)
        if not target:
            continue
        for i, stage in enumerate(target["stages"], 1):
            checkpoint = stage.get("checkpoint", {})
            if checkpoint.get("optional"):
                title = rm_text_pair(checkpoint["title"])
                name = rm_pair(target["name"], target.get("name_ru"))
                deep_links.append(f'<li><a data-journey-link href="roadmaps/{esc(slug)}.html#stage-{i}">{name}: {title}</a></li>')
                break
    extensions = ""
    if deep_links:
        extensions = (f'<section class="journey-level journey-extensions"><h2>'
                      f'{rm_pair("Already comfortable with the basics?", "База уже есть?")}</h2><p>'
                      f'{rm_pair("Open these extensions directly if you have the project to build on.", "Если уже есть свой проект, можно сразу перейти к этим углублениям.")}</p>'
                      f'<ul>{"".join(deep_links)}</ul></section>')
    html_doc = page_head(
        "Programming roadmaps — build a project at your level",
        f"Choose among {live_n} programming projects by current skill level, evidence and optional extensions.",
        BASE + "roadmaps.html",
        css_path="style.css",
        nav_index="index.html",
    ) + f"""
    <main class="rm-page journey-index">
      <header class="journey-intro">
        <p class="journey-kicker">{rm_pair("PROJECT ROADMAPS", "МАРШРУТЫ С ПРОЕКТОМ")} · {len(tracks)}</p>
        <h1>{rm_pair("What do you want to build?", "Что хочешь собрать?")}</h1>
        <p>{rm_pair(
            "Pick a project and a starting level. Every step has work to do, a result to save and a way to check it.",
            "Выбери проект и уровень. На каждом этапе есть задача, результат, который нужно сохранить, и способ его проверить.",
        )}</p>
        <nav class="journey-jumps" aria-label="Roadmap levels" data-i18n-aria="journey_levels">{"".join(jumps)}</nav>
      </header>
      {"".join(sections)}
      {extensions}
    </main>
""" + page_foot(js_path="site.js")
    (output_dir / "roadmaps.html").write_text(html_doc, encoding="utf-8")

    rm_dir = output_dir / "roadmaps"
    rm_dir.mkdir(parents=True, exist_ok=True)
    for i, t in enumerate(tracks):
        prev_slug = tracks[i - 1]["slug"] if i > 0 else None
        next_slug = tracks[i + 1]["slug"] if i < len(tracks) - 1 else None
        nav = '<div class="page-nav">'
        nav += f'<a class="page-nav-link" href="{esc(prev_slug)}.html">← {esc(prev_slug)}</a>' if prev_slug else "<span></span>"
        nav += f'<a class="page-nav-link" href="{esc(next_slug)}.html">{esc(next_slug)} →</a>' if next_slug else "<span></span>"
        nav += "</div>"
        rel = ""
        related_skills = [n for n in t.get("related_skills", [])
                          if t["slug"] != "backend" or n not in {"fastapi", "rest-api-design"}]
        if related_skills:
            rel = '<div class="rm-related"><h3>Related skills</h3><div class="rm-chips">' + "".join(
                f'<a class="rm-chip" href="../skills/{esc(n)}.html">{esc(n)}</a>' for n in related_skills
            ) + "</div></div>"
        elif t.get("catalog_domain"):
            rel = (f'<div class="rm-related"><a class="btn-ghost" href="../domains/{esc(t["catalog_domain"])}.html">'
                   f'<span data-i18n="rel_skills">Related skills →</span></a></div>')
        companion_map = {"database": 10, "data": 19}.get(t["slug"])
        track_maps = [g for g in guides if g.get("track") == t["slug"]
                      or (companion_map is not None and g["number"] == companion_map)]
        maps_html = ""
        if track_maps:

            def _map_chip(g: dict) -> str:
                num = f"{g['number']:02d}"
                href = f"../guides/{esc(g['slug'])}.html"
                label = rm_pair("Map " + num + (" (Russian)" if g["number"] == companion_map else ""), "Карта " + num)
                return f'<a class="rm-chip" href="{href}">{label}</a>'

            chips = "".join(_map_chip(g) for g in track_maps)
            maps_html = (
                '<div class="rm-related"><h3>'
                + rm_pair("Full maps", "Полные мапы")
                + '</h3><div class="rm-chips">' + chips + "</div></div>"
            )
        academy_link = ""
        practice_routes = {
            "qa": (
                ("qa-path", "Start here: checkout QA course", "Начать: курс по QA оформления заказа"),
                ("qa-lab", "Then try the local lab", "Затем запустить локальную лабораторию"),
                ("qa-capstone", "Finish with a portfolio project", "Закончить проектом для портфолио"),
            ),
            "ai": (
                ("ml-eval", "Start: MAE by hand", "Начать: посчитать MAE вручную"),
                ("ml-evaluation-lab", "Then: find data leakage", "Потом: найти утечку данных"),
                ("ml-threshold-capstone", "Finish: choose a decision threshold", "Финал: выбрать порог решения"),
            ),
        }
        if t["slug"] in practice_routes:
            links = [
                f'<a class="rm-chip" href="../academy/{slug}.html" '
                f'data-academy-entry="../academy/{slug}.ru.html">{rm_pair(en, ru)}</a>'
                for slug, en, ru in practice_routes[t["slug"]]
                if all((output_dir / "academy" / (slug + suffix + ".html")).is_file()
                       for suffix in ("", ".ru"))
            ]
            if links:
                academy_link = ('<div class="rm-related"><h2>'
                                + rm_pair("Practice the route", "Практика по маршруту")
                                + '</h2><div class="rm-chips">' + "".join(links) + '</div></div>')
        elif t["slug"] == "backend":
            exercises = (
                ("fastapi", "Run the FastAPI example", "Запустить пример FastAPI"),
                ("rest-api-design", "Check the HTTP contract", "Проверить HTTP-контракт"),
            )
            links = [
                f'<a class="rm-chip" href="../skills/{slug}.html">{rm_pair(en, ru)}</a>'
                for slug, en, ru in exercises if (output_dir / "skills" / f"{slug}.html").is_file()
            ]
            if links:
                academy_link = ('<div class="rm-related"><h2>'
                                + rm_pair("First API checkpoints", "Первые проверки API")
                                + '</h2><div class="rm-chips">' + "".join(links) + '</div></div>')
        color = DOMAIN_COLORS.get(t["slug"], "#64748b")
        journey_attr = f' data-journey-route="{esc(t["slug"])}"' if t.get("journey") else ""
        page = page_head(
            f'{t["name"]} roadmap — Agent Skills Library',
            t["tagline"],
            BASE + f'roadmaps/{t["slug"]}.html',
        ) + f"""
    <main class="rm-page"{journey_attr}>
      <p class="back-link"><a href="../roadmaps.html" data-journey-link data-i18n="back_roadmaps">← All roadmaps</a></p>
      <header class="rm-hero">
        <span class="domain-chip" style="background:{color}1a;color:{color};border-color:{color}44">{esc(t["slug"])}</span>
        <h1>{rm_heading(t)}</h1>
        {"<p>" + rm_tagline_html(t) + "</p>" if not t.get("journey") else ""}
      </header>
      {rm_journey_intro(t)}
      {academy_link}
      <div class="rm-timeline">{"".join(rm_stage_html(s, stage_number=i) for i, s in enumerate(t["stages"], 1))}</div>
      {maps_html}
      {rel}
      {nav}
      <p class="rm-note"><span data-i18n="src">Source:</span> <code>roadmaps/{esc(t["slug"])}.json</code> · ETA: {esc(t.get("eta", "soon"))}</p>
    </main>
""" + page_foot()
        (rm_dir / f'{t["slug"]}.html').write_text("\n".join(line.rstrip() for line in page.split("\n")), encoding="utf-8")

    print(f"Roadmaps written: overview + {len(tracks)} track pages + roadmaps.json")
    return tracks


def build_guides(output_dir: Path, source_dir: Path | None = None) -> int:
    """Render roadmaps/guides/*.md into the site: an overview grouped by
    competency tier plus one full-text page per map, cross-linked with the
    roadmap tracks. Bilingual labels reuse the data-slang-body mechanism."""
    _remember_rm_state(load_roadmap_tracks(source_dir))
    guides = load_guides(source_dir)
    guides_dir = output_dir / GUIDES_SUBDIR
    guides_dir.mkdir(parents=True, exist_ok=True)
    gsrc = (source_dir or Path(__file__).resolve().parent.parent) / "roadmaps" / GUIDES_SUBDIR

    learning_guides = searchable_guides(source_dir)
    sections = []
    for tier_key, tier_en, tier_ru in GUIDE_TIERS:
        tier_guides = [g for g in learning_guides if g["tier"] == tier_key]
        if not tier_guides:
            continue
        cards = "".join(guide_card_html(g) for g in tier_guides)
        sections.append(
            f'<section class="tier-head"><h2>{rm_tier_label(tier_en, tier_ru)}</h2>'
            f'<div class="guide-grid">{cards}</div></section>'
        )

    overview = page_head(
        "IT Maps Library — full-text DevOps/SRE guides",
        f"{len(learning_guides)} authored guides on Linux, Kubernetes, CI/CD, SRE and AI infrastructure.",
        BASE + "guides.html",
        css_path="style.css",
        nav_index="index.html",
    ) + f"""
    <div class="rm-page">
      <header class="rm-hero reveal in">
        <div class="hero-badge pulse">{rm_tier_label(f"{len(learning_guides)} guides", f"Гайдов: {len(learning_guides)}")}</div>
        <h1>{rm_tier_label("The Maps Library", "Библиотека мап")}</h1>
        <p>{rm_tier_label(
            "Read focused guides on DevOps, SRE and AI infrastructure. Language badges describe the guide, not the site menu.",
            "Гайды по DevOps, SRE и AI-инфраструктуре. Метка языка относится к тексту гайда, а не к меню сайта.",
        )}</p>
      </header>
      {"".join(sections)}
      <p class="back-link"><a href="roadmaps.html" data-i18n="back_roadmaps">← All roadmaps</a></p>
    </div>
""" + page_foot(js_path="site.js")
    (output_dir / "guides.html").write_text(overview, encoding="utf-8")

    count = 0
    for i, g in enumerate(guides):
        prev_g = guides[i - 1] if i > 0 else None
        next_g = guides[i + 1] if i < len(guides) - 1 else None
        portfolio = g["slug"].casefold().startswith("resume")
        if not portfolio and next_g and next_g["slug"].casefold().startswith("resume"):
            next_g = None
        nav = '<div class="page-nav guide-page-nav">'
        for neighbor, prefix, suffix in ((prev_g, "← ", ""), (next_g, "", " →")):
            if neighbor:
                lang_attrs = "" if portfolio else f' lang="{neighbor["language"]}" hreflang="{neighbor["language"]}"'
                nav += (f'<a class="page-nav-link" href="{esc(neighbor["slug"])}.html"{lang_attrs}>'
                        f'{prefix}{esc(neighbor["title"])}{suffix}</a>')
            else:
                nav += "<span></span>"
        nav += "</div>"
        lang = g["language"]
        authored_lang = "" if portfolio else f' lang="{lang}"'
        language_badge = "" if portfolio else (
            '<span class="rm-chip">' + rm_tier_label(
                "Guide in Russian" if lang == "ru" else "Guide in English",
                "Гайд на русском" if lang == "ru" else "Гайд на английском",
            ) + '</span>'
        )
        try:
            md_text = (gsrc / f'{g["slug"]}.md').read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"warning: cannot read guide body {g['slug']}: {e}", file=sys.stderr)
            continue
        body_lines = md_text.splitlines()
        drop = next((k for k, ln in enumerate(body_lines) if ln.startswith("# ")), None)
        if drop is not None:
            body_lines = body_lines[:drop] + body_lines[drop + 1 :]
        rendered = render_guide_markdown("\n".join(body_lines))
        track_link = (
            f'<a class="rm-chip" href="../roadmaps/{esc(g["track"])}.html">{esc(g["track"])} track →</a>'
            if g["track"]
            else ""
        )
        tier = next(t for t in GUIDE_TIERS if t[0] == g["tier"])
        ld = json_for_script({
            "@context": "https://schema.org",
            "@type": "TechArticle",
            "headline": g["title"],
            "description": g["excerpt"] or g["title"],
            "url": BASE + f"guides/{g['slug']}.html",
            "inLanguage": "ru" if portfolio else lang,
            "isPartOf": {"name": "Agent Skills Library — IT Maps", "url": BASE + "guides.html"},
            "keywords": "DevOps, SRE, Platform Engineering, Kubernetes, roadmap",
        })
        page = page_head(
            f'{g["title"]} — IT Maps',
            g["excerpt"] or g["title"],
            BASE + f'guides/{g["slug"]}.html',
            extra=f'<script type="application/ld+json">{ld}</script>',
            lang_attr="ru" if portfolio else lang,
        ) + f"""
    <article class="guide-page">
      <p class="back-link"><a href="../guides.html" data-i18n="back_guides">← All guides</a></p>
      <header class="rm-hero">
        <div class="skill-page-badges">
          <span class="domain-chip">{rm_tier_label(tier[1], tier[2])}</span>
          {track_link}{language_badge}
        </div>
        <h1 class="skill-page-title"{authored_lang}>{esc(g["title"])}</h1>
        <div class="skill-page-meta">
          <span><span class="guide-words" data-i18n="words_n" data-n="{g["words"]}">~{g["words"]} words</span></span>
          <span><span data-i18n="src">Source:</span> <code>roadmaps/{GUIDES_SUBDIR}/{esc(g["slug"])}.md</code></span>
          <a href="{REPO}/tree/main/roadmaps/{GUIDES_SUBDIR}/{esc(g["slug"])}.md" data-i18n="view_source">view source</a>
        </div>
      </header>
      {nav}
      <div class="skill-page-body guide-body"{authored_lang}>
        {rendered}
      </div>
      {nav}
    </article>
""" + page_foot()
        (guides_dir / f'{g["slug"]}.html').write_text(page, encoding="utf-8")
        count += 1

    print(f"Guides written: overview + {count} map pages")
    return count


# Open-to-work profile data (career mode). Hand-edit here; the page is
# regenerated on every `make docs` and indexed for recruiters.
HIRE = {
    "name": "Ситников Сергей Алексеевич",
    "title_en": "Senior Fullstack & Systems Engineer · AI/ML & Autonomous Agents · DevOps/SRE",
    "title_ru": "Senior Fullstack и системный инженер · AI/ML и автономные агенты · DevOps/SRE",
    "location_en": "Saint Petersburg · Full-time / Hybrid / Remote · Relocation: Moscow, Cyprus, Serbia, Belarus, Latvia",
    "location_ru": "Санкт-Петербург · Полная занятость / Гибрид / Удалённо · Релокация: Москва, Кипр, Сербия, Беларусь, Латвия",
    "employment_en": "Employment: TF RF (staff) or B2B contract (registered sole proprietor, IP, since Oct 2026)",
    "employment_ru": "Оформление: ТК РФ или B2B (действующее ИП с октября 2026)",
    "telegram": "https://t.me/ssrjkk",
    "github": "https://github.com/ssrjkk",
    "portfolio": "https://ssrjkk.github.io/agent-skills/",
    "resume_map": "guides/Resume_Sergey_Sitnikov_DevOps_2026.html",
    "chips_en": [
        ("5.5", "years of engineering"),
        ("23", "production repositories"),
        ("9", "published packages"),
        ("1,600+", "automated tests"),
        ("2y 9m", "SDET at amoCRM"),
    ],
    "tracks": [
        (
            "Senior Fullstack & Systems Engineer",
            "Fullstack и системный инженер",
            "Python/Go/TypeScript services, Kafka, PostgreSQL, CQRS, DDD - 23 production systems, 9 published packages.",
            "Сервисы на Python/Go/TypeScript, Kafka, PostgreSQL, CQRS, DDD - 23 доведённых до продакшена системы, 9 опубликованных пакетов.",
        ),
        (
            "AI / ML & Autonomous Agents Engineer",
            "AI / ML и автономные агенты",
            "RAG microservices, MCP, multi-agent pipelines, LLM routing, formal verification with Z3, on-chain AI attestation.",
            "RAG-микросервисы, MCP, мультиагентные пайплайны, роутинг LLM, формальная верификация через Z3, ончейн-аттестация ИИ.",
        ),
        (
            "Senior Backend / SDET Architect",
            "Senior Backend / SDET архитектор",
            "Quality infrastructure: pytest + Playwright frameworks, regression 8x faster, Kafka/CQRS test design, CI gates.",
            "Инфраструктура качества: фреймворки pytest и Playwright, регресс в 8 раз быстрее, тест-дизайн Kafka/CQRS, CI-гейты.",
        ),
    ],
    # claim -> live artifact (every row must link to something a recruiter can open)
    "evidence": [
        (
            "This portal: 120 validated skills, 20 live roadmaps, CI-gated deploys",
            "Этот портал: 120 валидированных скиллов, 20 live-роадмапов, деплой через CI-гейты",
            "https://ssrjkk.github.io/agent-skills/",
        ),
        (
            "Python SDK + CLI on PyPI (pip install agent-skills-library)",
            "Python SDK и CLI на PyPI (pip install agent-skills-library)",
            "https://pypi.org/project/agent-skills-library/",
        ),
        (
            "Chaos Drill lab: 4 planted production incidents + auto-verification",
            "Chaos Drill лаборатория: 4 заложенных продакшн-инцидента с автопроверкой",
            "https://ssrjkk.github.io/agent-skills/guides/20_HandsOn_Troubleshooting_Simulator_Guide.html",
        ),
        (
            "Full-text maps library: DevOps/SRE/AI career encyclopedia",
            "Библиотека полных мап: энциклопедия DevOps/SRE/AI-карьеры",
            "https://ssrjkk.github.io/agent-skills/guides.html",
        ),
        (
            "Go microservice + full observability stack (Prometheus/Loki/Vector)",
            "Go-микросервис и полный стек наблюдаемости (Prometheus/Loki/Vector)",
            "https://github.com/ssrjkk/agent-skills/tree/main/labs/pet_project_app",
        ),
        (
            "GitOps delivery: ArgoCD ApplicationSet + Argo Rollouts canary",
            "GitOps-доставка: ArgoCD ApplicationSet и канареечные релизы Argo Rollouts",
            "https://github.com/ssrjkk/agent-skills/tree/main/labs/platform_and_sre",
        ),
    ],
}


def build_hire(output_dir: Path, source_dir: Path | None = None) -> int:
    """Open-to-work landing page: identity, three tracks, evidence grid.
    Every claim links to an artifact a recruiter can open right now."""
    _remember_rm_state(load_roadmap_tracks(source_dir))
    d = HIRE

    def duo(en: str, ru: str) -> str:
        return rm_tier_label(en, ru)

    chips = "".join(
        f'<span class="glass-chip"><strong>{esc(v)}</strong> {duo(l_en, l_ru)}</span>'
        for v, l_en, l_ru in [
            ("5.5", "years of engineering", "года разработки"),
            ("23", "production repositories", "продакшн-репозитория"),
            ("9", "published packages", "опубликованных пакетов"),
            ("1,600+", "automated tests", "автотестов"),
            ("2y 9m", "SDET at amoCRM", "SDET в amoCRM"),
        ]
    )

    contacts = "".join(
        f'<a class="glass-chip" href="{esc(href)}">{esc(label)}</a>'
        for label, href in [
            ("💬 Telegram @ssrjkk", d["telegram"]),
            ("🐙 github.com/ssrjkk", d["github"]),
        ]
    )

    track_cards = "".join(
        f'<div class="how-card"><span class="how-num">0{i}</span>'
        f"<h3>{duo(en_title, ru_title)}</h3>"
        f"<p>{duo(en_pitch, ru_pitch)}</p></div>"
        for i, (en_title, ru_title, en_pitch, ru_pitch) in enumerate(d["tracks"], 1)
    )

    evidence_rows = "".join(
        f'<a class="guide-card" href="{esc(url)}" rel="noopener">'
        f'<span class="guide-num">→</span>'
        f'<span class="guide-card-title">{duo(en, ru)}</span>'
        f'<span class="guide-card-excerpt">{esc(url.replace("https://", ""))}</span>'
        "</a>"
        for en, ru, url in d["evidence"]
    )

    ld = json_for_script({
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Sergey Sitnikov",
        "alternateName": d["name"],
        "jobTitle": d["title_en"],
        "address": {"@type": "PostalAddress", "addressLocality": "Saint Petersburg", "addressCountry": "RU"},
        "url": BASE + "hire.html",
        "sameAs": [d["github"], d["telegram"], d["portfolio"]],
        "knowsAbout": ["DevOps", "SRE", "Platform Engineering", "Kubernetes", "AI Agents", "RAG", "QA Automation"],
    })

    page = page_head(
        "Sergey Sitnikov — Senior Fullstack & Systems Engineer · Open to work",
        "Senior Fullstack & Systems Engineer / AI-ML / DevOps-SRE. 23 production repositories, 9 published packages, 1,600+ automated tests. Saint Petersburg, remote-friendly.",
        BASE + "hire.html",
        extra=f'<script type="application/ld+json">{ld}</script>',
        css_path="style.css",
        nav_index="index.html",
    ) + f"""
    <div class="rm-page">
      <header class="rm-hero reveal in">
        <div class="hero-badge pulse">● Open to work · 2026</div>
        <h1>{esc(d["name"])}</h1>
        <p>{duo(d["title_en"], d["title_ru"])}</p>
        <p style="color:var(--muted);font-size:.8rem;margin-top:.4rem">{duo(d["location_en"], d["location_ru"])}</p>
        <p style="color:var(--muted);font-size:.8rem">{duo(d["employment_en"], d["employment_ru"])}</p>
      </header>
      <div class="hero-chips">{chips}</div>
      <div class="hire-contacts">{contacts}</div>

      <section class="tier-head"><h2>{duo("Three career tracks", "Три карьерных трека")}</h2>
      <div class="how-grid">{track_cards}</div></section>

      <section class="tier-head"><h2>{duo("Evidence — every claim opens live", "Доказательства — каждое заявление открывается живьём")}</h2>
      <div class="guide-grid">{evidence_rows}</div></section>

      <p class="back-link"><a href="{d["resume_map"]}" data-i18n="full_resume">Full resume →</a></p>
      <p class="back-link"><a href="index.html" data-i18n="back_catalog">← Back to catalog</a></p>
    </div>
""" + page_foot(js_path="site.js")
    (output_dir / "hire.html").write_text(page, encoding="utf-8")
    print("Hire page written to", output_dir / "hire.html")
    return 0


def duo_text(en: str, ru: str) -> str:
    """Bilingual inline pair for labels: EN visible, RU behind the slang flip."""
    return rm_tier_label(en, ru)


def md_search_blob(path: Path, limit: int = 300) -> str:
    """Lower-cased searchable blob from a markdown file (fences kept: for
    prompts the fence IS the payload)."""
    try:
        text = path.read_text(encoding="utf-8").lower()
    except (OSError, UnicodeDecodeError):
        return ""
    text = text.replace("```", " ").replace("**", " ")
    text = re.sub(r"\s+", " ", text)
    return text[:limit]


def load_conveyors(source_dir: Path | None = None) -> list[dict]:
    root = source_dir or Path(__file__).resolve().parent.parent
    out = []
    for path in sorted((root / CONVEYORS_SUBDIR).glob("*.json")):
        try:
            out.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError) as e:
            print(f"warning: cannot read conveyor {path.name}: {e}", file=sys.stderr)
    return out


def build_conveyors(output_dir: Path, source_dir: Path | None = None) -> int:
    """Render conveyor pipelines: an overview plus one page per conveyor with
    stage gates, catalog skill links and the full bilingual prompt library
    inlined (EN visible, RU behind the standard slang flip)."""
    _remember_rm_state(load_roadmap_tracks(source_dir))
    conveyors = load_conveyors(source_dir)
    cdir = output_dir / CONVEYORS_SUBDIR
    cdir.mkdir(parents=True, exist_ok=True)
    csrc = (source_dir or Path(__file__).resolve().parent.parent)

    overview_cards = "".join(
        f'<a class="guide-card" href="{CONVEYORS_SUBDIR}/{esc(c["slug"])}.html">'
        f'<span class="guide-num">{esc(c["icon"])}</span>'
        f'<span class="guide-card-title">{rm_pair(c["name"], c.get("name_ru"))}</span>'
        f'<span class="guide-card-excerpt">{rm_pair(c["tagline"], c.get("tagline_ru"))}</span>'
        f'<span class="guide-card-meta">'
        f'<span class="rm-chip">{rm_pair("target", "цель")}: {rm_pair(c["target"], c.get("target_ru", ""))}</span>'
        f'<span class="guide-words">{len(c["stages"])} stages</span>'
        f'{rm_status_pill(c.get("status", "soon"))}</span>'
        "</a>"
        for c in conveyors
    )

    overview = page_head(
        "Conveyors — local release rehearsals",
        "Two staged release rehearsals with scoped checks, useful artifacts and bilingual prompts.",
        BASE + "conveyors.html",
        css_path="style.css",
        nav_index="index.html",
    ) + f"""
    <div class="rm-page">
      <header class="rm-hero reveal in">
        <div class="hero-badge pulse">Conveyors · {len(conveyors)} pipelines · stage gates + prompts</div>
        <h1>{rm_tier_label("The Product Conveyor", "Продуктовый конвейер")}</h1>
        <p>{rm_tier_label(
            "Rehearse a release locally on synthetic data. Each stage tells you what to check, what to keep as evidence and which prompts to try. Passing a rehearsal does not certify a production deployment.",
            "Отрепетируйте релиз локально на синтетических данных. На каждом этапе указано, что проверить, какие доказательства сохранить и какой промпт попробовать. Репетиция не подтверждает готовность к продакшену.",
        )}</p>
      </header>
      <div class="guide-grid">{overview_cards}</div>
      <p class="back-link"><a href="index.html" data-i18n="back_catalog">← Back to catalog</a></p>
    </div>
""" + page_foot(js_path="site.js")
    (output_dir / "conveyors.html").write_text(overview, encoding="utf-8")

    count = 0
    for i, c in enumerate(conveyors):
        prev_c = conveyors[i - 1] if i > 0 else None
        next_c = conveyors[i + 1] if i < len(conveyors) - 1 else None
        nav = '<div class="page-nav">'
        nav += f'<a class="page-nav-link" href="{esc(prev_c["slug"])}.html">← {esc(prev_c["name"])}</a>' if prev_c else "<span></span>"
        nav += f'<a class="page-nav-link" href="{esc(next_c["slug"])}.html">{esc(next_c["name"])} →</a>' if next_c else "<span></span>"
        nav += "</div>"

        stages_html = ""
        for si, stage in enumerate(c["stages"], 1):
            stage_no = f"{si:02d}"
            gates_en = stage.get("gates", [])
            gates_ru = stage.get("gates_ru") or []
            gate_items = "".join(
                f'<li>{rm_pair(g, gates_ru[k] if k < len(gates_ru) else None)}</li>'
                for k, g in enumerate(gates_en)
            )
            skills_chips = "".join(
                f'<a class="rm-chip" href="../skills/{esc(sk)}.html">{esc(sk)}</a>'
                for sk in stage.get("skills", [])
            )
            prompts_html = ""
            for slug in stage.get("prompts", []):
                try:
                    en_md = (csrc / PROMPTS_SUBDIR / f"{slug}.md").read_text(encoding="utf-8")
                    ru_md = (csrc / PROMPTS_SUBDIR / f"{slug}.ru.md").read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError) as e:
                    print(f"warning: cannot read prompt {slug}: {e}", file=sys.stderr)
                    continue
                prompts_html += (
                    f'<div class="prompt-block"><div class="prompt-head">{duo_text("Prompt", "Промпт")}: <code>{esc(slug)}</code>'
                    f'<span class="guide-words" data-i18n="words_n" data-n="{len(en_md.split())}">~{len(en_md.split())} words</span></div>'
                    f'<div class="skill-page-body" data-slang-body="en" lang="en">{render_guide_markdown(en_md)}</div>'
                    f'<div class="skill-page-body" data-slang-body="ru" lang="ru" hidden>{render_guide_markdown(ru_md)}</div></div>'
                )

            artifacts_en = stage.get("artifacts", [])
            artifacts_ru = stage.get("artifacts_ru") or []
            artifact_items = "".join(
                f"<li>{rm_pair(a, artifacts_ru[k] if k < len(artifacts_ru) else None)}</li>"
                for k, a in enumerate(artifacts_en)
            )

            goal = stage.get("goal", "")
            goal_ru = stage.get("goal_ru")
            stages_html += (
                f'<div class="rm-stage" id="{esc(stage["id"])}">'
                f'<h3>▸ <span class="guide-num">{stage_no}</span> {rm_pair(stage["title"], stage.get("title_ru"))} '
                f'{rm_status_pill(stage.get("status", c.get("status", "soon")))}</h3>'
                f'<p>{rm_pair(goal, goal_ru)}</p>'
                f'<p class="cv-label">{duo_text("What to check", "Что проверить")}</p>'
                f'<ul>{gate_items}</ul>'
                f'<p class="cv-label">{duo_text("Catalog skills", "Скиллы каталога")}</p>'
                f'<div class="rm-chips">{skills_chips}</div>'
                + (f'<p class="cv-label">{duo_text("Prompts", "Промпты")}</p>{prompts_html}' if prompts_html else "")
                + f'<p class="cv-label">{duo_text("Artifacts", "Артефакты")}</p>'
                + f"<ul>{artifact_items}</ul>"
                + "</div>"
            )

        rehearsal_path = "examples/conveyor-checks/run.py"
        rehearsal = ""
        if (csrc / rehearsal_path).is_file():
            intro = rm_pair("Run from the repository root. The fixture makes no external calls.",
                            "Запустите из корня репозитория. Пример не обращается к внешним сервисам.")
            source_link = rm_pair("Open the local example", "Открыть локальный пример")
            rehearsal = (f'<aside class="rm-detail"><h2>{rm_pair("Local smoke check", "Локальная проверка")}</h2>'
                         f'<p>{intro}</p><p><code>python3 {rehearsal_path}</code></p>'
                         f'<a href="{REPO}/blob/main/{rehearsal_path}">{source_link}</a></aside>')
        hero_pill = rm_status_pill(c.get("status", "soon"), big=True)
        page = page_head(
            f'{c["name"]} — conveyor',
            c.get("tagline", ""),
            BASE + f'conveyors/{c["slug"]}.html',
            css_path="../style.css",
            ) + f"""
    <div class="rm-page">
      <p class="back-link"><a href="../conveyors.html" data-i18n="back_conveyors">← All conveyors</a></p>
      <header class="rm-hero">
        <span class="domain-chip">{esc(c.get("target", ""))}</span>
        <h1>{esc(c["icon"])} {rm_pair(c["name"], c.get("name_ru"))} {hero_pill}</h1>
        <p>{rm_pair(c["tagline"], c.get("tagline_ru"))}</p>
      </header>
      {rehearsal}
      {nav}
      <div class="rm-timeline">{stages_html}</div>
      {nav}
      <p class="rm-note"><span data-i18n="src">Source:</span> <code>{CONVEYORS_SUBDIR}/{esc(c["slug"])}.json</code> · <a href="{REPO}/tree/main/prompts" data-i18n="view_source">prompts</a></p>
    </div>
""" + page_foot(js_path="../site.js")
        (cdir / f'{c["slug"]}.html').write_text(page, encoding="utf-8")
        count += 1

    print(f"Conveyors written: overview + {count} pipeline pages")
    return count


def build_feed(output_dir: Path, source_dir: Path | None = None) -> None:
    """Atom feed of the library: full-text maps + conveyor pipelines."""
    import datetime

    updated = datetime.date.today().isoformat() + "T00:00:00Z"
    guides = load_guides(source_dir)
    conveyors = load_conveyors(source_dir)
    entries = []
    for g in guides:
        entries.append((
            BASE + f"guides/{g['slug']}.html",
            "Map: " + g["title"],
            g.get("excerpt") or g["title"],
        ))
    for c in conveyors:
        entries.append((
            BASE + f"conveyors/{c['slug']}.html",
            "Conveyor: " + c["name"],
            c.get("tagline", ""),
        ))
    items = "".join(
        "<entry><id>" + esc(url) + "</id><title>" + esc(title) + "</title>"
        + '<link rel="alternate" href="' + esc(url) + '"/>'
        + "<updated>" + updated + "</updated><summary>" + esc(summary) + "</summary></entry>"
        for url, title, summary in entries
    )
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<feed xmlns="http://www.w3.org/2005/Atom">'
        "<title>Agent Skills Library</title>"
        '<link rel="self" href="' + BASE + 'feed.xml"/>'
        '<link rel="alternate" href="' + BASE + '"/>'
        "<updated>" + updated + "</updated><id>" + BASE + "</id>"
        + items
        + "</feed>"
    )
    (output_dir / "feed.xml").write_text(feed, encoding="utf-8")
    print(f"Atom feed written to {output_dir / 'feed.xml'}")


def build_seo_files(output_dir: Path, catalog_path: Path) -> None:
    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {BASE}sitemap.xml\n"
    )
    (output_dir / "robots.txt").write_text(robots, encoding="utf-8")

    _meta, skills, _ = load_all(catalog_path)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f"  <url><loc>{BASE}</loc><priority>1.0</priority></url>",
        f"  <url><loc>{BASE}roadmaps.html</loc><priority>0.9</priority></url>",
        f"  <url><loc>{BASE}skills_catalog.json</loc></url>",
        f"  <url><loc>{BASE}skills_catalog.schema.json</loc></url>",
    ]
    for s in sorted(skills, key=lambda x: x["name"]):
        lines.append(f"  <url><loc>{BASE}skills/{esc(s['name'])}.html</loc></url>")
    for d in sorted(_meta.get("domains", [])):
        lines.append(f"  <url><loc>{BASE}domains/{esc(d)}.html</loc></url>")
    for t in load_roadmap_tracks():
        lines.append(f"  <url><loc>{BASE}roadmaps/{esc(t['slug'])}.html</loc></url>")
    lines.append(f"  <url><loc>{BASE}hire.html</loc><priority>1.0</priority></url>")
    lines.append(f"  <url><loc>{BASE}conveyors.html</loc><priority>0.9</priority></url>")
    for c in load_conveyors():
        lines.append(f"  <url><loc>{BASE}conveyors/{esc(c['slug'])}.html</loc></url>")
    lines.append(f"  <url><loc>{BASE}guides.html</loc><priority>0.8</priority></url>")
    for g in load_guides():
        lines.append(f"  <url><loc>{BASE}guides/{esc(g['slug'])}.html</loc></url>")
    for slug in ("index", "qa", "qa-api", "qa-design", "qa-path", "qa-lab", "qa-capstone", "qualix-contract-lab", "ml-eval", "ml-evaluation-lab", "ml-threshold-capstone", "web3-receipts", "web3-finality-lab", "web3-reconciliation-capstone", "portfolio", "career-evidence", "library"):
        for name in (f"{slug}.html", f"{slug}.ru.html"):
            if (output_dir / "academy" / name).is_file():
                lines.append(f"  <url><loc>{BASE}academy/{name}</loc></url>")
    lines.append("</urlset>")
    (output_dir / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8")
    print(f"robots.txt and sitemap.xml written to {output_dir}")


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _console import ensure_utf8_console
    ensure_utf8_console()
    import argparse
    parser = argparse.ArgumentParser(description="Build documentation site")
    parser.add_argument("--catalog", default="skills_catalog.json", help="Path to catalog JSON")
    parser.add_argument("--output-dir", default="docs", help="Output directory")
    parser.add_argument("--jobs", type=int, default=None, help="Parallel workers for page builds (default: CPU count, max 8)")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    import shutil

    output_dir.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from scripts.build_academy import build_academy
    from scripts.build_library import build_library

    source_dir = Path(args.catalog).parent
    has_academy = build_academy(output_dir, source_dir)
    build_index_html(Path(args.catalog), output_dir, jobs=args.jobs)
    build_skill_pages(Path(args.catalog), output_dir, jobs=args.jobs)
    build_domain_pages(Path(args.catalog), output_dir)
    tracks = build_roadmaps(output_dir, source_dir)
    build_guides(output_dir)
    build_conveyors(output_dir)
    build_feed(output_dir, Path(args.catalog).parent)
    build_style_css(output_dir)
    shutil.copytree(Path(__file__).resolve().parent.parent / "assets" / "fonts", output_dir / "fonts", dirs_exist_ok=True)
    build_site_js(output_dir)
    build_search_index(Path(args.catalog), output_dir, source_dir=source_dir)
    if has_academy:
        skills = read_catalog(Path(args.catalog))["skills"]
        build_library(output_dir, source_dir, skills, tracks, load_guides(source_dir), load_conveyors(source_dir))
    build_seo_files(output_dir, Path(args.catalog))

    catalog_src = Path(args.catalog)
    if catalog_src.exists():
        shutil.copy2(catalog_src, output_dir / "skills_catalog.json")
    schema_src = Path(args.catalog).parent / "skills_catalog.schema.json"
    if schema_src.exists():
        shutil.copy2(schema_src, output_dir / "skills_catalog.schema.json")

    print(f"Documentation built in {output_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
