---
name: owasp-web-security
description: "Use OWASP Top 10:2025 for risk awareness and trace concrete defensive controls to verification evidence."
category: security
tags: [owasp, security, web, injection, xss, csrf, ssrf, pentest]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-20
updated: 2026-12-13
author: ssrjkk
---
# OWASP Web Security

## When to Use

- Review a web application's preventative controls before release or when data flows change.
- Top 10 is an awareness document, not a certification checklist. Choose a risk-appropriate ASVS scope for verification.

## Dependencies

```bash
python --version
```

## Quick Start

Save as `demo.py` and use the command below.

```python
from contextlib import closing
import sqlite3

def list_titles(db: sqlite3.Connection, locale: str) -> list[str]:
    rows = db.execute(
        "SELECT title FROM guides WHERE locale = ? ORDER BY title",
        (locale,),
    )
    return [title for (title,) in rows]

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE guides (locale TEXT NOT NULL, title TEXT NOT NULL)")
    db.executemany("INSERT INTO guides VALUES (?, ?)", [
        ("en", "Getting started"), ("ru", "Начало работы"), ("en", "Reference"),
    ])
    assert list_titles(db, "en") == ["Getting started", "Reference"]
    assert list_titles(db, "ru") == ["Начало работы"]
    assert list_titles(db, "de") == []
print("Parameterized data layer OK")
```

```bash
python demo.py
```

## Examples

```text
Evidence record: requirement, component, owner, review date, positive/boundary checks, remaining risk.
Local example: library search by locale, with a bound query value.
```

## Step-by-Step

1. Map data and trust boundaries. Review server-side access controls, session handling, response rendering, sensitive data and privileged operations.
2. For persistence, bind values through the database driver and keep permitted identifiers fixed or chosen from a finite trusted map.
3. Verify standard framework safeguards for template escaping, request integrity and secure session configuration. Define outbound destinations and network policies as reviewed configuration.
4. Use reviewed dependencies, lockfiles and reproducible release artifacts. Maintain an inventory and a patch process.
5. Verify policy with normal and boundary tests; record evidence and unresolved risks instead of claiming coverage from a single code sample.

## Validation

- The SQLite example tests ordinary locale filtering, multilingual data and an empty result. It does not enroll a scanner or check a site.
- Verify actual framework, deployment and operational controls separately against versioned requirements.

## Troubleshooting

- Local test passes but deployment differs: compare configuration, identity, data permissions and dependency versions.
- A control has no evidence: mark it unverified and assign an owner rather than counting it as passed.

## Primary Sources

- [OWASP Top 10:2025](https://top10.owasp.org/)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [Python sqlite3: bind values](https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries)
