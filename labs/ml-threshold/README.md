# ML capstone: choose a review threshold

You have scores from a fictional delivery model. Decide which shipments to review. Scores are not calibrated probabilities, and the dataset has no real operations or personal records.

1. Run `python run_lab.py`. It reads only `validation.csv`. A shipment is flagged when its score is at least the threshold. A missed delay costs 4 units; a false alert costs 1. The team can review at most five of ten shipments. Select the minimum-cost threshold within capacity; for ties, pick the higher threshold.
2. Freeze your decision in your notes before you look at `holdout.csv`. Run `python run_lab.py --threshold YOUR_CHOICE --evidence ml-threshold.json`. Replace YOUR_CHOICE with your threshold. An incorrect validation choice exits before the holdout is read.
3. Compare the frozen choice to the threshold-70 baseline on the same holdout. Explain what the missed delays cost, how the workload changed, and whether you can deploy the new threshold as-is. Do not tune it against the holdout. Propose one follow-up experiment on new data.
4. Save a short decision memo alongside the reproducible JSON. The JSON contains input hashes, the validation table, and both holdout outcomes. Reusing an evidence path will not overwrite it.

Python 3.10–3.13, standard library only. This file provides an exercise, not a clinical, financial or operational model. The holdout is visible in the archive for reproducibility; delaying inspection is a learning convention, not access control.
