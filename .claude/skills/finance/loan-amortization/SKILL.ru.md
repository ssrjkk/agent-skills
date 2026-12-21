---
name: loan-amortization
description: "Стройте график погашения кредита с фиксированной ставкой в точных центах через Decimal: аннуитетный платёж, разбиение на проценты и основной долг, корректировка последнего платежа, досрочные платежи и экономия на процентах."
category: finance
tags: [finance, amortization, loans, mortgage, decimal, interest, schedule, repayment]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: loan-amortization
author: ssrjkk
---

# График погашения кредита

> Фиксированный платёж не меняется никогда; меняется то, что он покупает каждый месяц. В графике видно, где прячутся проценты и где тихо выигрывают досрочные платежи.

## Быстрый старт
1. Запишите сумму кредита, годовую номинальную ставку (в процентах), срок в месяцах и дополнительный ежемесячный платёж как строки `Decimal`, никогда не float.
2. Вызовите `monthly_payment(principal, rate, months)` для фиксированного платежа и `schedule(principal, rate, months, extra)` для строк `(month, interest, principal paid, balance)`; последний месяц закрывает остаток, поэтому кредит заканчивается ровно на 0.00.
3. Сравните итоги базового графика с прогоном с досрочными платежами и относитесь к результату как к арифметике для планирования — предложения кредиторов сравниваются по APR и полной стоимости из официальных раскрытий.

## Когда использовать
- Для сравнения предложений по кредиту или ипотеке с фиксированной ставкой: ежемесячный платёж, общие проценты, месяц закрытия и что меняет досрочный платёж.
- Для построения графика погашения для продукта, табличной модели или тестовой фикстуры, где центы должны сходиться точно.
- Для аудита графика от кредитора: столбец основного долга должен суммироваться в сумму займа, столбец процентов — соответствовать ставке, а остаток — заканчиваться на 0.00.
- Не для плавающих ставок, кредитов «только проценты» или с отрицательной амортизацией, комиссий, эскроу, налогов и страховки, а также раскрытия APR — APR включает комиссии и определяется Regulation Z. Для рыночного риска смотрите `finance/risk-modeling`; для учёта в симуляторах — `finance/algorithmic-trading`.

## Лучшие практики
- **Формула аннуитета.** Для суммы `P`, месячной ставки `r = годовая ставка / 100 / 12` и `n` месяцев фиксированный платёж равен `P × r × (1 + r)^n / ((1 + r)^n − 1)`; при 0 % — `P / n`. Каждый месяц: `interest = balance × r`, `principal = payment − interest`, `balance -= principal`. Ранние платежи — в основном проценты, поздние — в основном основной долг.
- **Выберите правило округления и заявите его.** Считайте платёж из неокруглённой формулы и округлите один раз, половина вверх, до центов. Округляйте месячные проценты половина вверх до центов, а основной долг берите как остаток. Кредиторы могут округлять иначе, использовать соглашения о числе дней (actual/360) или ежедневный остаток; разница в несколько центов за сотни месяцев ожидаема, поэтому никогда не выдавайте свою таблицу за точную выписку кредитора.
- **Пусть последний платёж поглощает округление.** Платёж, округлённый до центов, почти никогда не закрывает остаток с точностью до цента в месяце `n`; в последнем месяце основной долг равен всему оставшемуся остатку, и график заканчивается на 0.00. При досрочных платежах закрывайте кредит в месяц достижения нуля и прекращайте добавлять строки.
- **Досрочные платежи идут прямо в основной долг.** Если кредитор это разрешает и нет штрафа за досрочное погашение, каждый лишний цент сразу уменьшает остаток, поэтому проценты всех последующих месяцев меньше. В примере 200.00 в месяц убирают 95 платежей и экономят 97 618.44 процентов — эту цифру стоит показывать рядом с платежом.
- **APR — не номинальная ставка.** График использует номинальную ставку. Годовая процентная ставка (APR) в раскрытии кредита (Regulation Z, 12 CFR 1026) включает комиссии и считается от профинансированной суммы, поэтому сравнивайте предложения по APR и полной выплате (основной долг + проценты + комиссии), а не только по месячному платежу — длинный срок снижает платёж и повышает проценты.
- **Держите единицы согласованными.** Ставка годовая в процентах, делится на 12 для месячных строк; срок — в месяцах. Для двухнедельных или недельных платежей стройте отдельный график со ставкой за соответствующий период, а не делите месячный платёж пополам в месячной таблице.
- **Используйте Decimal, а не float.** Двоичные float не представляют 0.01 точно; за 360 строк дрейф ломает сверку. Держите все суммы в `Decimal` (или целых центах) с первого ввода и конвертируйте только на границах.
- **Эскроу — не проценты.** Реальный ипотечный платёж часто включает налоги, страховку и эскроу; в амортизации только основной долг и проценты, и только проценты являются стоимостью заимствования.
- **Проверяйте инварианты до доверия к таблице.** Каждая строка: `balance = предыдущий остаток − основной долг`, `interest = round(предыдущий остаток × r)` и `interest + principal = payment` (кроме последней строки). По всем строкам: основной долг в сумме точно равен сумме займа, итоговый остаток 0.00, общие проценты равны сумме столбца процентов, а досрочные платежи никогда не увеличивают общие проценты.
- **Помечайте оценки как оценки.** График игнорирует комиссии, пени, изменение ставки после фиксированного периода и число дней между датами платежей. Указывайте, какую ставку, срок и конвенцию он предполагает.

## Зависимости
Python 3.10+ и только стандартная библиотека (`decimal`). Без пакетов и сети.

## Примеры

Входы, формула и помесячное правило, которые реализует скрипт:

```text
inputs         principal 250000.00, annual rate 6.50 %, term 360 months, extra 200.00 per month
monthly rate   r = 0.065 / 12; payment = P * r * (1 + r)^n / ((1 + r)^n - 1), rounded half up to cents
each month     interest = round(balance * r, 2); principal = payment - interest (+ extra); balance -= principal
final month    principal = remaining balance, so the balance ends at exactly 0.00 (also when extra pays it off early)
```

Планировщик `amortization.py`: функция платежа, генератор графика и демо, печатающее первые три месяца, последний месяц, итоги и сравнение с досрочным платежом.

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

Что печатает `python amortization.py` — платёж 1580.17 на 250 000.00 под 6.5 %, остаток 0.00 в месяце 360 и досрочные 200.00 в месяц, убирающие 95 платежей и 97 618.44 процентов:

```text
loan: 250000.00 at 6.5% for 360 months, payment 1580.17
month 1: interest 1354.17, principal 226.00, balance 249774.00
month 2: interest 1352.94, principal 227.23, balance 249546.77
month 3: interest 1351.71, principal 228.46, balance 249318.31
month 360: interest 8.52, principal 1572.03, balance 0.00
total interest: 318861.58, total paid: 568861.58, months: 360
extra 200.00: months 265, interest 221243.14, saved 97618.44, months saved 95
```

Инварианты, которым удовлетворяет заслуживающий доверия график, и что они проверяют:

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

## По шагам
1. Соберите сумму займа, номинальную ставку в годовых процентах, срок в месяцах и дополнительный ежемесячный платёж; храните их как строки `Decimal`.
2. Посчитайте фиксированный платёж через `monthly_payment` и покажите его округлённым до центов; зафиксируйте правило округления.
3. Сгенерируйте строки через `schedule` и прогоните проверки инвариантов: сумма основного долга, итоговый остаток, общие проценты, полная выплата.
4. Прогоните сценарий с досрочными платежами и покажите рядом с базовым экономию месяцев и процентов.
5. Сравнивайте реальные предложения по полной выплате и APR из официальных раскрытий кредитора, а не только по месячному платежу.
6. Подавайте таблицу как оценку при заявленных допущениях; расхождение с графиком кредитора сначала объясняйте округлением и числом дней, а не ошибкой.

## Валидация
- `python amortization.py` завершается с кодом 0 и печатает семь задокументированных строк: платёж 1580.17; месяц 1 — проценты 1354.17, основной долг 226.00, остаток 249774.00; месяц 360 — проценты 8.52, основной долг 1572.03, остаток 0.00; общие проценты 318861.58 и полная выплата 568861.58; досрочные 200.00 → 265 месяцев, проценты 221243.14, экономия 97618.44, 95 месяцев.
- `monthly_payment(250000.00, 6.5, 360)` возвращает `1580.17`; кредит под 0 % возвращает `money(principal / months)`; `principal <= 0`, `months < 1`, отрицательная ставка или отрицательный досрочный платёж вызывают `ValueError`.
- Инварианты: столбец основного долга в сумме точно равен сумме займа, итоговый остаток `0.00`, строк не больше `months`, досрочные платежи никогда не увеличивают общие проценты, а кредит на 1000.00 под 12 % на 1 месяц даёт проценты 10.00 и основной долг 1000.00.
- Округление: каждая сумма квантуется до центов половина вверх; таблица — только арифметика и не претендует на воспроизведение выписки конкретного кредитора.

## Решение проблем
- График заканчивается с несколькими центами долга или отрицательным остатком: последний месяц не закрыт; пусть основной долг последнего платежа равен оставшемуся остатку.
- Ваша таблица отличается от графика кредитора на несколько центов: различаются округление или конвенция числа дней; заявите свою, убедитесь, что разница в общих процентах мала, и не гоняйтесь за центом.
- Общие проценты выглядят больше суммы займа: при длинном сроке и положительной ставке это компаундинг, а не баг — в примере на 250 000.00 набегает 318 861.58 процентов. Перепроверьте ставку и срок, прежде чем подозревать математику.
- Досрочные платежи не дают эффекта: добавка не пошла в основной долг или цикл не остановился на нулевом остатке; досрочный платёж обязан уменьшать основной долг и укорачивать число строк.
- Сравнение предложений по месячному платежу выбирает худший кредит: длинный срок снижает платёж и повышает полную стоимость; сравнивайте APR и полную выплату с комиссиями.
- Остаточный баланс вида 1e-10 или `sum(principal) != principal`: закрались float; переходите на `Decimal` или целые центы и округляйте явно.
- Платёж не покрывает месячные проценты (`ValueError`): срок или ставка переданы в других единицах (ставка долей вместо процентов или месяцы годами).

## Первоисточники
- [CFPB: What is an amortization schedule?](https://www.consumerfinance.gov/ask-cfpb/what-is-an-amortization-schedule-en-1797/)
- [CFPB: Regulation Z (12 CFR Part 1026)](https://www.consumerfinance.gov/rules-policy/regulations/1026/) · [Wikipedia: Annual percentage rate](https://en.wikipedia.org/wiki/Annual_percentage_rate)
- [Wikipedia: Amortization calculator](https://en.wikipedia.org/wiki/Amortization_calculator) · [MathWorld: Amortization](https://mathworld.wolfram.com/Amortization.html)
