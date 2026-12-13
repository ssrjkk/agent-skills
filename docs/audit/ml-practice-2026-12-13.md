# ML practice review · 2026-12-13

| Practice | What was verified | Limit |
| --- | --- | --- |
| [Forecast MAE](../academy/ml-eval.html) | Recomputed the errors on the three rows: MAE A = 1, MAE B = 3 orders/day. Browser checks in both languages reject missing inputs, malformed numbers, wrong arithmetic and the wrong selection, then accept the correct answer. Changed the misleading shipping headline and added a later-date holdout, baseline and error-cost caveat. | Fixed synthetic predictions; no model is trained or run. |
| [Leakage lab](../academy/ml-evaluation-lab.html) | Ran the shipped ZIP with seeds 7 and 23. At seed 7, 60 training and 20 disjoint test rows yield 1.00 accuracy for the post-delivery feature, 0.65 for the available feature, and 0.50 for the majority baseline. Same-seed runs match; changing the seed changes the test ID hash. | A holdout does not make a feature available at prediction time. Synthetic scores are not production estimates. |
| [Threshold capstone](../academy/ml-threshold-capstone.html) | Ran the shipped ZIP. The unconstrained candidate violates capacity; threshold 50 is the best feasible choice on validation. On holdout it costs 7 vs 9 for baseline 70 but requires 6 reviews against capacity 5. The runner rejects a wrong validation choice before opening holdout, overlapping rows, and overwrites. New tests cover inclusive comparison at the threshold, cost ties and the no-feasible-choice branch. | This is evaluation of one frozen policy on toy data, not a recommendation to deploy or an estimate of production impact. |

The review journal now supports explicit source sets for these three practices. It hashes the learner-facing copy, practice-specific renderer or offline assignment builder, browser/CLI runner, and any downloaded CSV inputs. Editing or deleting a constituent changes the review to stale; omitting a required input or supplying an arbitrary path is rejected. Generated files are checked separately by site/ZIP tests. No other practices are marked reviewed automatically.

Replay the archived labs after unzipping, using Python 3.10+:
```bash
# In the ml-evaluation folder:
python run_lab.py --seed 7 --evidence evidence-seed-7.json
python run_lab.py --seed 23 --evidence evidence-seed-23.json
# In the ml-threshold folder:
python run_lab.py
python run_lab.py --threshold 50 --evidence ml-threshold.json
```

Repository checks: `python -m pytest -q tests/test_academy_ml.py tests/test_academy_ml_lab.py tests/test_academy_ml_threshold.py tests/test_library_index.py`. The existing `scripts/check_responsive.py` also runs the MAE interaction in Chromium.

Primary references: [MAE definition](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html), [data leakage](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage), [threshold tuning](https://scikit-learn.org/stable/modules/classification_threshold.html).
