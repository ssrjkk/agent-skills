---
name: data-visualization
description: 'Create accessible static Matplotlib charts and standalone Plotly HTML. Use for honest, reproducible reporting and chart selection.'
category: data
tags: [data-viz, matplotlib, plotly, charts, dashboards, visualization]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Data Visualization

> Build an honest static chart and a standalone interactive view from the same data.

## Quick Start
Run this in a writable project directory. Use an isolated Python environment and record the versions if you need to regenerate the artifacts later.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install matplotlib plotly
```

On Windows PowerShell use `.venv\Scripts\Activate.ps1`, or run the commands with `.venv\Scripts\python.exe` directly.

## When to Use
- Compare categories or show how a measure changes across time.
- Deliver a headless static report, with an optional interactive view.
- Make a chart usable when color, hover, JavaScript or a CDN is unavailable.
- Do not use visualization alone to establish causality or statistical significance.

## Best Practices

### Choose the comparison
- Bars encode length: start the quantitative axis at zero. For a time trend, label any nonzero range or logarithmic scale clearly.
- For a rate, retain the denominator; missing is not the same as zero. Sort time values explicitly before drawing a line.
- Add units and source/period. If a data source is provisional, say so next to the chart.

### Design for fallback
- Use labels, line patterns or markers as well as color. Supply an adjacent text summary or data table for substantive charts.
- Treat tooltips as extra context, not the only place that contains values. Add useful descriptions to the page that embeds static images.
- Avoid publishing raw private data: interactive HTML can contain the original coordinates even when the UI does not display them.

## Dependencies
The static output uses Matplotlib with a non-interactive Agg backend. The interactive output uses Plotly and embeds its JavaScript, so the file is larger but can open offline. Neither example needs pandas or a browser server.

```bash
python -m pip show matplotlib plotly
```

## Examples
Both examples are independent; save each code block as its own Python file and run it in the project directory. The data are synthetic and the unit is orders.

### Static PNG
```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

regions = ['North', 'Central', 'South']
orders = [10, 25, 15]
fig, ax = plt.subplots(layout="constrained")
bars = ax.bar(regions, orders, color="#176083")
ax.set(title='Orders by region', ylabel='Orders', ylim=(0, 30))
ax.bar_label(bars)
fig.savefig("orders-by-region.png", dpi=150)
plt.close(fig)
```

### Self-contained HTML
```python
from html import escape
from pathlib import Path
import plotly.graph_objects as go

regions = ['North', 'Central', 'South']
orders = [10, 25, 15]
title = 'Orders by region'
fig = go.Figure(go.Bar(x=regions, y=orders, text=orders, textposition="outside"))
fig.update_layout(title=title, yaxis_title='Orders', yaxis_range=[0, 30])
summary = "; ".join(f"{region}: {count}" for region, count in zip(regions, orders))
chart = fig.to_html(full_html=False, include_plotlyjs=True)
document = (
    '<!doctype html><html lang="en"><meta charset="utf-8">'
    f'<title>{escape(title)}</title><main><h1>{escape(title)}</h1>'
    f'<p>{escape(summary)}</p>{chart}</main></html>'
)
Path("orders-by-region.html").write_text(document, encoding="utf-8")
```

### Verify the artifacts
A useful check is stronger than “a file exists”: the bar baseline must be zero, the summary must show the underlying counts and the interactive output must not need a remote JavaScript loader.

```bash
python static_chart.py
python interactive_chart.py
```

## Step-by-Step
1. Write the reader's question, metric, period and source.
2. Check dimensions, missing values and duplicated counts before plotting.
3. Select a chart that answers the question, then implement the static version first.
4. Add an interactive view only when it serves a separate task such as sorting or exploration.
5. Review at the intended size, without color and without hovering.
6. Export, verify the files, and document any limitations.

## Validation
- Expected counts on both charts: North 10, Central 25, South 15.
- The PNG must render with no display server. The HTML must open locally and keep its text summary.
- Axis includes zero for the bars. Units are visible in the heading or axis.
- The static image has a plain-language description or associated data table when embedded in a page.
- Timing or visual accessibility needs to be tested in the real embedding context, not assumed from a chart library.

## Troubleshooting
- If a server tries to open a window, use a non-interactive backend before importing pyplot.
- If timestamps are out of order, sort by a parsed date before drawing lines.
- If HTML size is too large, agree on your hosting policy before replacing the bundled library with a CDN.
- [Matplotlib backends](https://matplotlib.org/stable/users/explain/figure/backends.html), [Plotly HTML export](https://plotly.com/python/interactive-html-export/), [W3C complex images](https://www.w3.org/WAI/tutorials/images/complex/).
