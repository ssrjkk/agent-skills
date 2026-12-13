---
name: risk-modeling
description: "Build financial risk models: VaR, CVaR, Monte Carlo simulation, stress testing, and portfolio risk decomposition. Use for quantitative risk management."
category: finance
tags: [risk-modeling, var, cvar, monte-carlo, stress-testing, portfolio, quantitative, finance]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Risk Modeling

Compute empirical Value at Risk (VaR) and Expected Shortfall (ES) for explicit **losses**, using invented scenarios. The example is not a capital calculation, risk-limit recommendation or a forecast.

## Quick Start

Pick one horizon and one unit. Convert P&L to loss as `-P&L`; losses can be negative if the scenario made money. Do not mix percent changes with currency or compare different horizons as if they were the same.

## When to Use

- Use the exercise to reconcile empirical quantiles and compare scenario loss summaries.
- Use separate hypothetical stresses to explore exposures outside the sample. Neither metric describes every possible loss or a worst-case bound.

## Step-by-Step

1. Fix the horizon, portfolio, units, scenario construction, and confidence level before comparing results.
2. For equally weighted scenarios, define VaR here as the smallest observed loss whose empirical CDF reaches the confidence level. Other published quantile estimators can differ on the same sample.
3. Define ES as the average loss over exactly the worst `1 - confidence` probability mass. Use fractional weight for the boundary scenario when the tail does not contain an integral number of observations. Averaging all losses at or above VaR can include too much mass if the distribution has ties.
4. Use a horizon-specific data or simulation method. Square-root-of-time scaling needs a stated and validated return model; it is not a default for empirical loss tails.
5. Stress liquidity and correlation separately. A simulated covariance matrix must be symmetric positive semidefinite; simply multiplying all off-diagonal correlations can violate that property.

## Examples

Save as `tail_risk.py`, then `check_tail.py`. Python's exact rational arithmetic makes fractional scenario weights explicit.

```python
# tail_risk.py
from fractions import Fraction
from math import ceil


def empirical_tail(losses: list[int], confidence: Fraction) -> tuple[int, Fraction]:
    if not losses or not 0 < confidence < 1:
        raise ValueError("need losses and confidence strictly between 0 and 1")
    ordered = sorted(losses)
    var = ordered[ceil(confidence * len(ordered)) - 1]
    count = (1 - confidence) * len(ordered)
    remaining = count
    weighted = Fraction(0)
    for loss in reversed(ordered):
        weight = min(remaining, 1)
        weighted += weight * loss
        remaining -= weight
        if remaining == 0:
            break
    return var, weighted / count
```

```python
# check_tail.py
from fractions import Fraction
from tail_risk import empirical_tail

assert empirical_tail([-4, 0, 6, 12], Fraction(3, 4)) == (6, 12)
assert empirical_tail([12, 6, -4, 0], Fraction(5, 8)) == (6, 10)
assert empirical_tail([-2, 4, 4, 8], Fraction(1, 2)) == (4, 6)
assert empirical_tail([-4, -2], Fraction(1, 2)) == (-4, -2)

for losses, level in (([], Fraction(3, 4)), ([4], Fraction(1))):
    try:
        empirical_tail(losses, level)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid input was accepted")
```

## Validation

- Run `python check_tail.py`. It checks the sign, the declared quantile convention, fractional cutoff, ties and invalid input.
- On 10 equally weighted scenarios at 95%, the tail contains only half the probability of one observation; the result is an exercise, not a reliable estimate. Document uncertainty and compare with actual future losses only in a properly controlled evaluation.
- Regulatory models have separate methodology and validation requirements; see the applicable framework and seek specialist review before use.

## Troubleshooting

- ES is lower than VaR on a loss metric: revisit units, sign, ordering and exact tail weights.
- Risk changes unexpectedly: check portfolio exposure and whether missing indices or changed scenario alignment are driving the delta.

## References

- [Basel Committee, BIS: market risk terminology](https://www.bis.org/committees/bcbs/basel-framework/standard/mar/10/inforce/2023-01-01/published/2020-03-27)
