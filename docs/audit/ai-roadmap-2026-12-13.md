# AI/ML roadmap: curriculum review

Reviewed December 13, 2026 UTC. Scope: all eight stages and both languages of the
[AI/ML roadmap](../roadmaps/ai.html). The former time ranges did not say what
the fast path covered; the replacement starts with three concrete CPU-only
exercises and states what evidence ends each stage. This is not a promise
of training time or employment.

| Stage | Evidence and corrections |
| --- | --- |
| 0. Data | Record the row grain, split inputs and time of feature availability; reproduce a profile and one suspicious join in a clean environment. |
| A. Math | Connect absolute or squared loss to the decision; reproduce one MAE and one gradient update rather than memorizing a list. |
| B. Classical ML | Keep transformations inside folds, use temporal or grouped splits where needed, choose a threshold on validation, then keep the holdout untouched until the final evaluation. [Leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage), [decision threshold tuning](https://scikit-learn.org/stable/modules/classification_threshold.html). |
| C. Deep learning | Compare one trainable model against a small baseline, with pinned environment and split. Seeds alone do not guarantee bit-for-bit reproducibility across hardware and releases. [PyTorch reproducibility](https://docs.pytorch.org/docs/stable/notes/randomness.html). |
| D. LLM applications | Verify retrieval and answer quality separately; isolate authorization and tool permissions. Evaluate failures by slice and compare any automated judge against human evidence rather than assuming a fixed sample size is sufficient. |
| E. MLOps | Distinguish data drift from confirmed quality degradation; measure with labels and record a rollback rule. Removed a fixed serving/export-tool prescription. |
| F. Specialization | Pick one problem and one baseline, with a realistic failure case and an explicit acceptance criterion. |
| G. Infrastructure | Removed fixed shared-memory sizing and implied autoscaling performance. Benchmark cold start, time to first token, concurrency and memory for the specific configuration. [Kubernetes DRA](https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/), [vLLM metrics](https://docs.vllm.ai/en/stable/usage/metrics/). |

## Local replay

The browser regression opens the English and Russian roadmaps at 1440/320 px,
checks all eight exit criteria, toggles the language, and follows all three
practice links in both languages. The practice suites were replayed:
`python -m pytest -q tests/test_academy_ml.py tests/test_academy_ml_lab.py tests/test_academy_ml_threshold.py`.
The [individual proof and limits for each exercise](ml-practice-2026-12-13.md)
are recorded separately. The threshold exercise deliberately shows a candidate
that is cheaper on holdout but exceeds the review capacity; lower cost alone
is not a release decision.

The curriculum was reviewed; it was not followed through every project.
No GPU, cloud service, paid endpoint, training outcome or production performance
was tested for this roadmap.
