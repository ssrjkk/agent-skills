# Data Visualization skill review

December 13, 2026 UTC, English and Russian. Previously the quick start
installed libraries but generated no artifact. The interactive examples
reused a dataframe that was either missing or lacked the referenced
columns, and the histogram referred to undefined samples. The old framing
also named Altair without a runnable example.

Both editions now use the same three synthetic values (10, 25, 15 orders)
in two independent, self-contained examples: a headless Matplotlib PNG
and a standalone Plotly HTML file with a plain-text summary. The examples
keep a zero baseline for bars, expose the original values without hover,
and explicitly warn against shipping private coordinates in interactive
HTML. They do not claim to provide a complete dashboard.

Reproduced on Linux/Python 3.12 in a clean environment using Matplotlib
3.11.2 and Plotly 7.2.0:

```bash
DATA_VIZ_PYTHON=/path/to/visualization-env/bin/python \
  python -m pytest -q tests/test_data_visualization_skill.py
```

The regression extracts scripts from both actual skill files, runs them
headless, checks PNG signatures, parses the generated HTML language and
loader configuration, reads the chart baseline and confirms the localized
summary. With networking disabled, Chromium rendered all three bars and
kept the zero baseline in both editions. These are finite synthetic samples, not an assessment of user
comprehension, browser performance or full accessibility conformance.

Primary references: [Matplotlib backends](https://matplotlib.org/stable/users/explain/figure/backends.html),
[Plotly HTML export](https://plotly.com/python/interactive-html-export/),
[W3C complex images](https://www.w3.org/WAI/tutorials/images/complex/).
