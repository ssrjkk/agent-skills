# Offline ML lab: when a perfect score is wrong

[Русская версия](README.ru.md)

You need to predict **at dispatch** whether a synthetic shipment will arrive late.
Before running the lab, decide which numeric predictor would be available at that
moment. These are 80 fictional rows, not customer records.

| Column | Meaning | When it exists |
| --- | --- | --- |
| `queue_busy` | 1 if the dispatch queue is busy, otherwise 0 | At dispatch |
| `closure_flag` | 1 if the finished delivery was marked late, otherwise 0 | After delivery |
| `late` | Target label: was the delivery late? | After delivery |

## Reproduce the comparison

From this directory, with Python 3.10+ and no extra packages:

```sh
python run_lab.py --seed 7 --evidence evidence-seed-7.json
python run_lab.py --seed 23 --evidence evidence-seed-23.json
```

The script prints JSON and saves the same bytes if you pass `--evidence`.
Use new filenames for reruns. It stratifies the data into 60 training and 20
test rows. On training data only, the model learns the majority label separately
for feature values 0 and 1; ties predict 0. Both feature variants and the
training-majority baseline use the same held-out rows. Metrics include
accuracy, precision, recall, F1 and the four confusion counts. When a precision,
recall or F1 denominator is zero the script emits 0 rather than pretending it
observed a positive case.

## Interpret, do not just compare the numbers

1. Record the two accuracies and the valid model's false positives and false
   negatives. Compare it with the training-majority baseline.
2. Explain why the leaky predictor looks perfect **even though train and test do
   not overlap**. Checkout-time or dispatch-time feature availability is a
   separate requirement from a held-out split.
3. Compare the second seed. Find `test_ids_sha256` and explain what its change tells
   you, and what it does **not** tell you about real-world reliability.
4. Keep both JSON files and write a short review with your feature-availability
   decision and one weakness of this toy evaluation. A real review would verify
   feature timestamps and use a temporal holdout when predicting future events.

The record is local, unsigned evidence of a synthetic run, not a claim of
mastery or of production model quality.
