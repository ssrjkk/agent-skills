---
name: loan-amortization
description: "Build a fixed-rate loan amortization schedule with exact Decimal cents: annuity payment, monthly interest and principal split, final-payment adjustment, extra payments and interest saved."
category: finance
tags: [finance, amortization, loans, mortgage, decimal, interest, schedule, repayment]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
author: ssrjkk
---

# Loan Amortization

> A fixed-rate payment never changes; what it buys changes every month. The schedule is where the interest hides and where extra payments quietly win.

## Quick Start
1. Write the principal, annual note rate (percent), term in months and any extra monthly payment as `Decimal` strings, never floats.
2. Call `monthly_payment(principal, rate, months)` for the fixed payment and `schedule(principal, rate, months, extra)` for rows of `(month, interest, principal paid, balance)`; the final month settles the remaining balance so the loan ends at exactly 0.00.
3. Compare the baseline totals with an extra-payment run, and treat the result as arithmetic for planning — loan offers are compared by APR and total cost from the lender's disclosures.

## When to Use
- Comparing fixed-rate loan or mortgage offers: monthly payment, total interest, payoff month, and what paying extra each month changes.
- Building an amortization table for a product, a spreadsheet model or a test fixture where cents must reconcile exactly.
- Auditing a lender-provided schedule: the principal column must sum to the amount borrowed, the interest column must match the rate, and the balance must end at 0.00.
- Not for adjustable or variable rates, interest-only or negative-amortization products, fees, escrow, taxes or insurance, or APR disclosure — APR folds in fees and is defined by Regulation Z. For market risk see `finance/risk-modeling`; for simulator bookkeeping see `finance/algorithmic-trading`.

## Best Practices
- **The annuity formula.** For principal `P`, monthly rate `r = annual rate / 100 / 12` and `n` months, the fixed payment is `P × r × (1 + r)^n / ((1 + r)^n − 1)`; at 0 % it is `P / n`. Each month: `interest = balance × r`, `principal = payment − interest`, `balance -= principal`. Early payments are mostly interest, late payments mostly principal.
- **Choose a rounding convention and state it.** Compute the payment from the unrounded formula and round it once, half up, to cents. Round each month's interest half up to cents and let the principal be the remainder. Lenders may round differently, use day-count conventions (actual/360) or daily balances; a few cents of difference over hundreds of months is expected, so never present your table as the lender's exact ledger.
- **Let the last payment absorb the rounding.** A payment rounded to cents almost never clears the balance on the cent in month `n`; in the final month the principal paid is the whole remaining balance, so the schedule ends at 0.00. With extra payments, settle the month the balance is reached and stop adding rows.
- **Extra payments go straight to principal.** Assuming the lender allows it and there is no prepayment penalty, every extra cent lowers the balance immediately, so every later month's interest is smaller. In the example, 200.00 a month removes 95 payments and saves 97,618.44 of interest — a number worth showing next to the payment.
- **APR is not the note rate.** The schedule uses the nominal note rate. The annual percentage rate on a loan estimate (Regulation Z, 12 CFR 1026) includes fees and is computed on the amount financed, so compare offers by APR and total paid (principal + interest + fees), not by the monthly payment alone — a longer term lowers the payment and raises the interest.
- **Keep units consistent.** Rate is annual in percent, divided by 12 for monthly rows; term is in months. For biweekly or weekly payments, build a separate schedule with the matching rate per period instead of halving the monthly payment in a monthly table.
- **Use Decimal, not float.** Binary floats cannot represent 0.01 exactly; over 360 rows the drift breaks reconciliation. Keep every amount in `Decimal` (or integer cents) from the first input and only convert at the edges.
- **Escrow is not interest.** A real mortgage payment often bundles taxes, insurance and escrow; only principal and interest belong in the amortization, and only interest counts as the cost of borrowing.
- **Check the invariants before trusting a table.** Each row: `balance = previous balance − principal`, `interest = round(previous balance × r)`, and `interest + principal = payment` (except the final row). Across rows: principal sums exactly to the amount borrowed, the final balance is 0.00, total interest is the sum of the interest column, and extra payments never increase total interest.
- **Label estimates as estimates.** A schedule ignores fees, late charges, rate changes after a fixed period and payment-date day counts. Say which rate, term and convention it assumes.

## Dependencies
Python 3.10+ and the standard library (`decimal`) only. No packages and no network.

## Examples

The inputs, the formula and the per-month rule the script implements:

```text
inputs         principal 250000.00, annual rate 6.50 %, term 360 months, extra 200.00 per month
monthly rate   r = 0.065 / 12; payment = P * r * (1 + r)^n / ((1 + r)^n - 1), rounded half up to cents
each month     interest = round(balance * r, 2); principal = payment - interest (+ extra); balance -= principal
final month    principal = remaining balance, so the balance ends at exactly 0.00 (also when extra pays it off early)
```

The scheduler, `amortization.py`: the payment function, the schedule generator and a demo that prints the first three months, the last month, totals and the extra-payment comparison.

```python
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
ZERO = Decimal("0.00")


def money(value: Decimal) -> Decimal:
    """Round a Decimal to cents, half up (the usual statement convention)."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def monthly_payment(principal: Decimal, annual_rate: Decimal, months: int) -> Decimal:
    """Annuity payment rounded to cents; a 0 % loan divides the principal evenly."""
    if principal <= 0 or months < 1 or annual_rate < 0:
        raise ValueError("principal and rate must be >= 0, months >= 1, principal > 0")
    rate = annual_rate / Decimal(100) / Decimal(12)
    if rate == 0:
        return money(principal / months)
    growth = (Decimal(1) + rate) ** months
    return money(principal * rate * growth / (growth - Decimal(1)))


def schedule(principal: Decimal, annual_rate: Decimal, months: int, extra: Decimal = ZERO) -> list[tuple[int, Decimal, Decimal, Decimal]]:
    """Rows of (month, interest, principal paid, balance); any remaining balance is settled in the last month."""
    if extra < 0:
        raise ValueError("extra payment must be >= 0")
    payment = monthly_payment(principal, annual_rate, months)
    rate = annual_rate / Decimal(100) / Decimal(12)
    balance: Decimal = money(principal)
    rows: list[tuple[int, Decimal, Decimal, Decimal]] = []
    for month in range(1, months + 1):
        interest = money(balance * rate)
        principal_part = payment - interest + extra
        if principal_part <= 0:
            raise ValueError("payment does not cover the monthly interest")
        if principal_part >= balance or month == months:
            principal_part = balance
        balance -= principal_part
        rows.append((month, interest, principal_part, balance))
        if balance == 0:
            break
    return rows


if __name__ == "__main__":
    principal, rate, months, extra = Decimal("250000.00"), Decimal("6.5"), 360, Decimal("200.00")
    payment = monthly_payment(principal, rate, months)
    rows = schedule(principal, rate, months)
    print(f"loan: {principal} at {rate}% for {months} months, payment {payment}")
    for month, interest, paid, balance in rows[:3]:
        print(f"month {month}: interest {interest}, principal {paid}, balance {balance}")
    month, interest, paid, balance = rows[-1]
    print(f"month {month}: interest {interest}, principal {paid}, balance {balance}")
    total_interest = sum((row[1] for row in rows), ZERO)
    total_paid = sum((row[1] + row[2] for row in rows), ZERO)
    print(f"total interest: {total_interest}, total paid: {total_paid}, months: {len(rows)}")
    faster = schedule(principal, rate, months, extra)
    faster_interest = sum((row[1] for row in faster), ZERO)
    print(
        f"extra {extra}: months {len(faster)}, interest {faster_interest}, "
        f"saved {total_interest - faster_interest}, months saved {len(rows) - len(faster)}"
    )
```

What `python amortization.py` prints — a 1,580.17 payment on 250,000.00 at 6.5 %, the 0.00 final balance in month 360, and an extra 200.00 a month cutting 95 payments and 97,618.44 of interest:

```text
loan: 250000.00 at 6.5% for 360 months, payment 1580.17
month 1: interest 1354.17, principal 226.00, balance 249774.00
month 2: interest 1352.94, principal 227.23, balance 249546.77
month 3: interest 1351.71, principal 228.46, balance 249318.31
month 360: interest 8.52, principal 1572.03, balance 0.00
total interest: 318861.58, total paid: 568861.58, months: 360
extra 200.00: months 265, interest 221243.14, saved 97618.44, months saved 95
```

The invariants a trustworthy schedule satisfies, and what they check:

```text
invariant                                example value           what it proves
sum of principal column = principal      250000.00               no money invented or lost to rounding
last balance                             0.00                    the final payment absorbed the rounding
total paid = principal + interest        568861.58               the number to compare across offers
interest = sum of interest column        318861.58               the cost of borrowing, before fees
extra 200.00: months / interest saved    95 / 97618.44           extra principal cuts later interest
0 % loan: payment = principal / months   1200.00 / 12 = 100.00   twelve equal payments, zero interest
1 month at 12 %: 1000.00 -> 10.00        1010.00 payment         one row: interest 10.00, principal 1000.00
```

## Step-by-Step
1. Collect the amount borrowed, the note rate as an annual percentage, the term in months and any extra monthly payment; store them as `Decimal` strings.
2. Compute the fixed payment with `monthly_payment` and show it rounded to cents; write down the rounding convention.
3. Generate rows with `schedule` and run the invariant checks: principal sum, final balance, total interest, total paid.
4. Run the extra-payment scenario and report months saved and interest saved next to the baseline.
5. Compare real offers by total paid and the APR from the official loan estimates, not by the monthly payment alone.
6. Present the table as an estimate under stated assumptions; reconcile any difference with a lender's schedule through rounding and day-count conventions before calling it an error.

## Validation
- `python amortization.py` exits 0 and prints the seven documented lines: payment 1580.17; month 1 interest 1354.17, principal 226.00, balance 249774.00; month 360 interest 8.52, principal 1572.03, balance 0.00; total interest 318861.58 and total paid 568861.58; extra 200.00 → 265 months, interest 221243.14, saved 97618.44, 95 months saved.
- `monthly_payment(250000.00, 6.5, 360)` returns `1580.17`; a 0 % loan returns `money(principal / months)`; `principal <= 0`, `months < 1`, a negative rate or a negative extra raise `ValueError`.
- Invariants: the principal column sums to the amount borrowed exactly, the last balance is `0.00`, the schedule has at most `months` rows, extra payments never increase total interest, and a 1-month 12 % loan on 1000.00 gives interest 10.00 and principal 1000.00.
- Rounding: every amount is quantized to cents half up; the table is arithmetic only and does not claim to reproduce any particular lender's statement.

## Troubleshooting
- The schedule ends with a few cents still owed or a negative balance: the final month was not settled; let the last payment's principal equal the remaining balance.
- Your table differs from the lender's by a few cents: rounding or day-count conventions differ; state yours, check the total interest difference is small, and do not chase the cent.
- Total interest looks larger than the principal: with a long term and a positive rate that is compounding, not a bug — on the example 318,861.58 of interest accrues on 250,000.00. Recheck rate and term before suspecting the math.
- Extra payments show no benefit: the extra was not added to the principal portion or the loop did not stop at zero balance; extra must reduce principal and shorten the row count.
- Comparing offers by monthly payment picks the worst loan: longer terms lower payments and raise total cost; compare APR and total paid including fees.
- A residual balance like 1e-10 or `sum(principal) != principal`: floats crept in; switch to `Decimal` or integer cents and round explicitly.
- Payment does not cover monthly interest (`ValueError`): the term or rate was passed in different units (rate as a fraction instead of a percent, or months as years).

## Primary Sources
- [CFPB: What is an amortization schedule?](https://www.consumerfinance.gov/ask-cfpb/what-is-an-amortization-schedule-en-1797/)
- [CFPB: Regulation Z (12 CFR Part 1026)](https://www.consumerfinance.gov/rules-policy/regulations/1026/) · [Wikipedia: Annual percentage rate](https://en.wikipedia.org/wiki/Annual_percentage_rate)
- [Wikipedia: Amortization calculator](https://en.wikipedia.org/wiki/Amortization_calculator) · [MathWorld: Amortization](https://mathworld.wolfram.com/Amortization.html)
