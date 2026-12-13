# Data joins review · 2026-12-13

Both bilingual exercises now use the same three-customer fixture. Tests run the exact copyable blocks, not a rewritten equivalent.

| Lesson | Previous gap | Reproducible result |
| --- | --- | --- |
| [SQL Querying](../skills/sql-querying.html) | The quick start assumed a PostgreSQL server and pre-existing tables without identifying the dialect on the example. The left-join example put the right-side filter in the outer WHERE and then removed customers without matching orders. | SQLite returns 3 rows including the customer without activity. Independent totals reconcile to 2000 cents. Joining the raw tables instead yields 3000 for Ada instead of 1500. Moving a right-side condition to the outer WHERE drops the inactive customer. |
| [pandas](../skills/pandas.html) | The quick start needed an unsupplied CSV. Later blocks reused an undefined dataframe and converted money to floats. Advising against object-key merges was not evidence of a performance improvement. | The runnable example matches the SQLite result field for field in both languages and preserves nullable integer cents. A duplicate customer, missing or unknown fact key, and invalid amount are rejected instead of silently changing the report. |

This verifies fixture arithmetic and join behavior, not query latency, scalability or a production financial reconciliation. SQL tested with SQLite 3.53.1; pandas tested with 3.1.2 on Python 3.12. The SQLite test is part of the ordinary test suite; pandas runs when explicitly enabled:

```bash
python -m pip install -e ".[dev]"
python -m pip install pandas==3.1.2
RUN_DATA_EXAMPLES=1 python -m pytest -q tests/test_data_review_examples.py
```

On PowerShell, set `$env:RUN_DATA_EXAMPLES = "1"` first.

Primary references: [SQLite SELECT](https://www.sqlite.org/lang_select.html), [SQLite aggregates](https://www.sqlite.org/lang_aggfunc.html), [pandas merge and validation](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html), [nullable integer dtype](https://pandas.pydata.org/docs/user_guide/integer_na.html).
