# Qualix response contract lab

These are fictional responses. No server, credentials, database or network is needed. Use Python 3.10–3.13.

1. Read the pinned contract. Before running anything, predict which fields fail in `response-regression.json`.
2. Run `python run_lab.py --response response-regression.json --evidence regression.json`. Expect exit 1 with field paths. Compare them with your predictions.
3. Copy the failing fixture to `my-response.json` and fix only the mismatches. Run `python run_lab.py --response my-response.json --evidence corrected.json`. Expect exit 0. Compare with `response-correct.json`.
4. Design a separate negative fixture, such as an object instead of an array, and explain what a green result cannot prove.

The checker validates required fields and strict types, including nested items. A Boolean is not an integer; a numeric string is not a number. It does not check formats, business rules, or the deployed API. Exit 2 means the command could not check the file or write its report. Reports do not include response contents and never overwrite files.

## Source and regeneration

Extracted unchanged schema nodes from [Qualix 1.5.1](https://github.com/ssrjkk/qualix/tree/4b095ef1109e707256c86a305596e746330f2725), `GET /api/v1/users` status 200. The upstream MIT notice is in `LICENSE.upstream`. To reproduce, prepare that checkout's locked dependencies with `uv sync --locked --no-dev --no-install-project`, then run `uv run --offline --no-sync python -m app.api.openapi` from that checkout. Pass the resulting JSON to `python extract_schema.py PATH_TO_EXPORT`. The extractor checks the exact upstream digest recorded in `contract.json`.
