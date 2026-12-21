---
name: spaced-repetition
description: "Schedule reviews with the SM-2 algorithm: ease factor, growing intervals, lapse handling, honest grading and a deterministic review plan checked by a small scheduler."
category: education
tags: [education, spaced-repetition, sm-2, flashcards, memory, scheduler, learning]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Spaced Repetition

> Memory fades on a curve; reviews should meet it just before it gets away. Grade honestly and let the intervals grow.

## Quick Start
1. Write one fact per card, question on the front and a short answer on the back; test yourself before flipping.
2. After each attempt grade recall from 0 to 5 and feed the grade to `review(card, quality, today)` from Examples; it returns the next interval, ease factor and due date.
3. Review every day: show cards whose `due` date is today or earlier, most overdue first, and add new cards slowly so the queue stays manageable.

## When to Use
- When building a flashcard app, a study planner or a spaced-review queue for vocabulary, formulas, symptoms, APIs or any durable knowledge.
- When learners cram, forget and blame motivation instead of the schedule.
- When comparing scheduling policies (fixed intervals, SM-2, FSRS) with a reproducible simulation.
- For explaining concepts from first principles see `education/explain-anything`; for where review data lives see `database/schema-migrations`.

## Best Practices
- **Retrieval before recognition.** Ask a question that forces recall, not a page to reread; keep one atomic fact per card (or a cloze deletion with enough context) and reveal the answer only after an honest attempt.
- **Grade honestly on the 0–5 scale.** 5 perfect and instant, 4 correct after a short pause, 3 correct with serious difficulty, 2 wrong but the answer feels familiar, 1 wrong but remembered on sight, 0 complete blackout. Inflating grades pushes cards to intervals you cannot sustain and brings them back as lapses.
- **SM-2 mechanics.** Ease factor starts at 2.5 with a floor of 1.3; grades 5, 4 and 3 adjust it by +0.10, 0 and −0.14; grades below 3 are lapses: repetitions reset and the interval returns to one day, the ease stays; otherwise intervals are 1 day, 6 days, then `round(previous interval × ease)`.
- **Keep the queue bounded.** Introduce new cards gradually (for example 10–20 a day) and stop adding when reviews pile up; a daily queue is all cards due on or before today, most overdue first, and it shrinks only if new cards do not outpace finished ones.
- **Handle leeches.** A card with many lapses (around 8) is badly written or too large: split it, add a cue, or suspend it instead of reviewing it forever.
- **Use dates in the learner's timezone.** Store the due date as a calendar date (not a UTC timestamp) and compute "today" in the learner's zone; an overdue card stays due until reviewed.
- **Prefer FSRS when you can.** SM-2 is a simple, explainable baseline; modern schedulers such as FSRS model stability and difficulty from review history and usually schedule with fewer reviews for the same retention. Store every grade and timestamp so history survives a scheduler change.
- **Measure retention, not streak.** Track the share of correct reviews on mature cards (for example 85–90 % target); falling retention means intervals grow too fast or grades are inflated.
- **Keep your cards portable.** Export to a plain format (Markdown, CSV, JSON) and keep it in version control or a backup; flashcards outlive the app you built them in.

## Dependencies
Python 3.10+ and the standard library (`dataclasses`, `datetime`) for the scheduler. No packages and no network.

## Examples

The SM-2 scheduler, `scheduler.py`: an immutable card, a pure `review` function and a deterministic simulation starting on 2026-01-01.

```python
from dataclasses import dataclass
from datetime import date, timedelta

MIN_EASE = 1.3


@dataclass(frozen=True)
class Card:
    ease: float = 2.5
    interval: int = 0
    reps: int = 0
    due: date | None = None


def review(card: Card, quality: int, today: date) -> Card:
    """Apply one SM-2 grade (0-5): a lapse resets the streak, recall grows the interval by the ease factor."""
    if not 0 <= quality <= 5:
        raise ValueError("quality must be between 0 and 5")
    if quality < 3:
        return Card(ease=card.ease, interval=1, reps=0, due=today + timedelta(days=1))
    ease = max(MIN_EASE, card.ease + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    reps = card.reps + 1
    if reps == 1:
        interval = 1
    elif reps == 2:
        interval = 6
    else:
        interval = round(card.interval * ease)
    return Card(ease=round(ease, 4), interval=interval, reps=reps, due=today + timedelta(days=interval))


if __name__ == "__main__":
    card = Card(due=date(2026, 1, 1))
    print("start:", card.due, "ease", f"{card.ease:.2f}")
    for quality in (4, 5, 4, 5, 2, 4, 5):
        card = review(card, quality, card.due)
        print(f"q={quality} -> reps {card.reps}, interval {card.interval}, ease {card.ease:.2f}, due {card.due}")
```

What each grade means and how SM-2 reacts:

```text
grade  meaning                                     effect in SM-2
5      perfect recall, instant answer             ease +0.10, next interval = previous interval x ease
4      correct after a short pause                 ease unchanged
3      correct with serious difficulty             ease -0.14 (factor 0.1 - 0.24), still scheduled
2      wrong, but the answer feels familiar        lapse: reps 0, interval 1 day, ease unchanged
1      wrong, remembered once the answer is shown lapse: reps 0, interval 1 day, ease unchanged
0      complete blackout                           lapse: reps 0, interval 1 day, ease unchanged
Ease starts at 2.5 and never drops below 1.3; the first two good reviews schedule 1 day and 6 days.
```

What the simulation prints — growth, a lapse, and the streak building again:

```text
start: 2026-01-01 ease 2.50
q=4 -> reps 1, interval 1, ease 2.50, due 2026-01-02
q=5 -> reps 2, interval 6, ease 2.60, due 2026-01-08
q=4 -> reps 3, interval 16, ease 2.60, due 2026-01-24
q=5 -> reps 4, interval 43, ease 2.70, due 2026-03-08
q=2 -> reps 0, interval 1, ease 2.70, due 2026-03-09
q=4 -> reps 1, interval 1, ease 2.70, due 2026-03-10
q=5 -> reps 2, interval 6, ease 2.80, due 2026-03-16
```

Rules for the queue around the scheduler:

```text
1. One atomic fact per card; test recall, then reveal.
2. Review queue = cards with due <= today in the learner's timezone, most overdue first.
3. A lapse (grade below 3) resets repetitions and returns the card after one day; ease stays.
4. New cards: add gradually (10-20 a day) and pause additions when reviews backlog.
5. Leech: about 8 lapses -> split, rewrite or suspend the card.
6. Cap very long intervals if you want a yearly check-up (for example 365 days).
7. Store every grade and timestamp so FSRS or another scheduler can reuse the history.
```

## Step-by-Step
1. Write cards: one question per fact, a short answer, a source reference and an optional cue.
2. Store per card: ease, interval in days, repetitions and due date; store per review: grade, timestamp and interval before/after.
3. Apply `review` after every attempt and persist the returned card; never reschedule by hand without recording it.
4. Build the daily queue from `due <= today`, sorted by due date ascending; show the count and allow postponing a card by a day.
5. Grade honestly, and review the grade distribution weekly: a pile of 5s with poor test results means the scale is being inflated.
6. Watch retention on mature cards and the number of leeches; rewrite, split or suspend cards that keep failing.
7. Export cards and history to a portable format; when switching to FSRS, replay the stored grades to seed the model.

## Validation
- `python scheduler.py` exits 0 and prints the eight documented lines: intervals 1, 6, 16, 43 days over the first four successful reviews, a lapse (q=2) that resets reps to 0 with a one-day interval, then 1 and 6 days again.
- `review` raises `ValueError` for grades outside 0–5, keeps ease at or above 1.3, leaves ease unchanged on a lapse and computes intervals as 1, 6, then `round(previous interval × ease)`.
- The demo is deterministic: the same starting date and grade sequence always yields the same due dates; due dates are calendar dates in the learner's timezone.
- The simulator checks scheduling math only; it does not measure learning, so validate retention targets with real review history.

## Troubleshooting
- Reviews pile up every day: too many new cards; pause additions until the due queue is near zero and lower the daily new-card limit.
- A card comes back far too often: repeated lapses lower its ease (down to 1.3) or keep it in short intervals; rewrite or split it — it is a leech.
- A card disappears for a year too early: the ease grew after a few easy recalls; use a maximum interval cap or switch to FSRS, which estimates stability per card.
- Grades are almost all 5 but the exam goes badly: recognition replaced recall; rewrite cards as questions and grade 5 only for an instant, unaided answer.
- Due dates land on the wrong day for travellers: dates were stored as UTC timestamps; store the calendar date and compute "today" in the learner's zone.
- A new scheduler loses all progress: review history was not stored; persist grades and timestamps from day one so FSRS or another algorithm can be seeded.
- Today's queue is empty but nothing is remembered: new cards were never introduced; the queue needs a steady trickle of new material, not only overdue reviews.

## Primary Sources
- [SuperMemo: the SM-2 algorithm](https://www.supermemo.com/en/blog/application-of-a-computer-to-improve-the-results-obtained-in-working-with-the-supermemo-method) · [Anki manual: deck options](https://docs.ankiweb.net/deck-options.html)
- [FSRS: free spaced repetition scheduler](https://github.com/open-spaced-repetition/fsrs4anki)
- [Wikipedia: spaced repetition](https://en.wikipedia.org/wiki/Spaced_repetition) · [Wikipedia: testing effect](https://en.wikipedia.org/wiki/Testing_effect)
