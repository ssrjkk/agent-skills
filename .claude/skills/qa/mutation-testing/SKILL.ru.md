---
name: mutation-testing
description: "Измеряйте качество тестов мутациями кода: запустите харнесс без зависимостей, разберите выживших мутантов и поднимите mutation score."
category: qa
tags: [mutation-testing, testing, qa, python, coverage, quality-gate, unittest]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: mutation-testing
author: ssrjkk
---

# Мутационное тестирование

> Покрытие строк говорит, что тест запустил код. Мутационное тестирование говорит, заметил бы тест, если бы код был неправ.

## Быстрый старт
1. Возьмите один небольшой модуль с тестами; сохраните их как `cart.py` и `test_cart.py` рядом с `mutate.py` из раздела «Примеры».
2. Запустите `python mutate.py`: он подменяет по одному оператору, перезапускает тесты на каждом мутанте и печатает каждого выжившего мутанта и mutation score.
3. Для каждого выжившего добавьте или ужесточите проверку (обычно — точную границу) либо удалите мёртвый код, затем повторяйте, пока оценка не перейдёт порог.

## Когда использовать
- Когда покрытие высокое, а баги всё равно проскакивают: проверки есть, но не сверяют значения, которые важны.
- Когда пишете тесты для денег, прав, скидок, границ дат или любой ветвистой логики, которая обязана быть верной.
- Когда ревьюите тесты в pull request: запускайте мутационное тестирование только по изменённому модулю, а не по всему репозиторию.
- Для общего проектирования тестов используйте `engineering/test-driven-development`; для браузерных сценариев — `qa/browser-automation`; для генерации входов в стиле свойств — `qa/pytest`.

## Лучшие практики
- **Mutation score = убитые / всего × 100.** Мутант убит, если хотя бы один тест падает на нём, и выжил, если все тесты проходят. Задайте явный порог на модуль (для критичного кода начните с 70–80 %) и падайте ниже него; не гонитесь за 100 % везде.
- **Начинайте с изменённых файлов.** Прогоны по всему репозиторию медленные; сначала мутируйте модуль из pull request, а полные прогоны оставьте для ночных задач.
- **Мутируйте операторы, а не текст.** Меняйте операторы сравнения и булевой логики (`>=`→`>`, `==`→`!=`, `or`→`and`, `+`→`-`) в настоящих токенах кода; пропускайте строки, комментарии и сообщения логов, чтобы прогон не тонул в шуме (в Python `tokenize` даёт точные позиции токенов).
- **Добавляйте проверки, а не тесты.** Выживший мутант обычно значит, что тесты вызывают код, но не проверяют границу: `assertTrue(is_free_shipping(6000))` проходит и для `>= 5000`, и для `> 5000`; добавьте точный порог и значение на единицу ниже.
- **Разбирайте каждого выжившего.** Три вердикта: не хватает проверки (добавить), эквивалентный мутант (изменение не может поменять поведение — исключить и объяснить почему) или мёртвый код (удалить). Никогда не помечайте выжившего как «принято» без одной из этих причин.
- **Не ослабляйте тесты ради убийства мутантов.** Проверяйте наблюдаемое поведение, а не детали реализации, иначе рефакторинг сломает набор; имена тестов по-прежнему должны описывать правило.
- **Держите харнесс честным.** Каждый мутант запускается в свежей копии с настоящей командой тестов; синтаксическая ошибка или сбой импорта считается случайным убийством — по возможности отличайте падения от ошибок проверок.
- **Для больших кодовых баз берите зрелый инструмент.** Этот харнесс объясняет механику; в продакшене используйте PIT (Java/Kotlin), Stryker (JS/TS/C#/Scala), mutmut или cosmic-ray (Python) с инкрементальными прогонами и отчётами.

## Зависимости
Для харнесса нужен Python 3.10+; используется только стандартная библиотека (`tokenize`, `subprocess`, `tempfile`, `unittest`). Без пакетов и сети.

## Примеры

Модуль под тестом, `cart.py`:

```python
def total(prices: list[int], discount_percent: int = 0) -> int:
    if discount_percent < 0 or discount_percent > 100:
        raise ValueError("discount must be between 0 and 100")
    subtotal = sum(prices)
    if discount_percent == 0:
        return subtotal
    return subtotal - subtotal * discount_percent // 100


def is_free_shipping(subtotal: int, member: bool) -> bool:
    return subtotal >= 5000 or member
```

Первый набор тестов, `test_cart.py`, который выглядит полным, но ни разу не проверяет порог бесплатной доставки точно:

```python
import unittest
from cart import is_free_shipping, total


class CartTests(unittest.TestCase):
    def test_no_discount(self):
        self.assertEqual(total([1000, 2500]), 3500)

    def test_discount(self):
        self.assertEqual(total([2000, 3000], 10), 4500)

    def test_discount_bounds(self):
        with self.assertRaises(ValueError):
            total([100], -1)
        with self.assertRaises(ValueError):
            total([100], 101)

    def test_free_shipping(self):
        self.assertTrue(is_free_shipping(6000, False))
        self.assertFalse(is_free_shipping(100, False))
        self.assertTrue(is_free_shipping(100, True))


if __name__ == "__main__":
    unittest.main()
```

Харнесс, `mutate.py`: находит токены операторов через `tokenize`, собирает по одному мутанту на замену во временной папке, запускает тесты и печатает оценку.

```python
from pathlib import Path
import io
import subprocess
import sys
import tempfile
import tokenize

OPERATORS = {">=": ">", "<=": "<", "==": "!=", "+": "-"}
BOOLEAN = {"or": "and", "and": "or"}
THRESHOLD = 80  # percent


def mutants(source: str) -> list[tuple[int, str]]:
    """Return (line number, changed line) for each single operator swap in code, skipping strings and comments."""
    lines = source.splitlines()
    found: list[tuple[int, str]] = []
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        old = new = None
        if token.type == tokenize.OP and token.string in OPERATORS:
            old, new = token.string, OPERATORS[token.string]
        elif token.type == tokenize.NAME and token.string in BOOLEAN:
            old, new = token.string, BOOLEAN[token.string]
        if old is None:
            continue
        row, col = token.start
        line = lines[row - 1]
        end = token.end[1] if token.end[0] == row else len(line)
        found.append((row, line[:col] + new + line[end:]))
    return found


def main() -> int:
    source = Path("cart.py").read_text(encoding="utf-8")
    tests = Path("test_cart.py").read_text(encoding="utf-8")
    all_mutants = mutants(source)
    killed = 0
    for number, changed in all_mutants:
        lines = source.splitlines()
        original = lines[number - 1]
        lines[number - 1] = changed
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            (folder / "cart.py").write_text("\n".join(lines) + "\n", encoding="utf-8")
            (folder / "test_cart.py").write_text(tests, encoding="utf-8")
            result = subprocess.run([sys.executable, "test_cart.py"], cwd=folder, capture_output=True, timeout=30, check=False)
        if result.returncode != 0:
            killed += 1
        else:
            print(f"survived line {number}: {original.strip()} -> {changed.strip()}")
    score = 100 * killed // len(all_mutants) if all_mutants else 100
    print(f"mutation score: {killed}/{len(all_mutants)} = {score}% (threshold {THRESHOLD}%)")
    return 0 if score >= THRESHOLD else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

Что печатает первый запуск и как ответить на каждого выжившего:

```text
survived line 11: return subtotal >= 5000 or member -> return subtotal > 5000 or member
mutation score: 3/4 = 75% (threshold 80%)

Verdict: missing assertion. Add the exact boundary to test_free_shipping:
    self.assertTrue(is_free_shipping(5000, False))
    self.assertFalse(is_free_shipping(4999, False))
Second run: mutation score: 4/4 = 100% (threshold 80%)

Other verdicts:
equivalent mutant - the change cannot alter any observable behaviour: exclude it and write down why.
dead code         - no input reaches the mutated branch: delete the branch instead of testing it.
```

## По шагам
1. Выберите один модуль и убедитесь, что его тесты проходят до мутирования; красный набор делает каждого мутанта «убитым».
2. Запустите харнесс по каталогу модуля и запишите оценку и каждого выжившего мутанта.
3. Для каждого выжившего прочитайте изменённую строку и напишите конкретный вход, на котором поведение мутанта отличается от оригинала.
4. Добавьте или ужесточите проверку для этого входа (точная граница, выброшенная ошибка, возвращённое значение) либо классифицируйте мутанта как эквивалентный или мёртвый код.
5. Перезапустите харнесс, затем обычный набор тестов, чтобы убедиться, что новые проверки проходят на исходном коде.
6. Поднимайте порог, только когда оценка стабильна; записывайте оценку и список эквивалентных мутантов в pull request.
7. Для продакшен-кода переходите на инкрементальный инструмент мутаций и запускайте его по изменённым файлам в CI и ночью по всему пакету.

## Валидация
- `python mutate.py` завершается с кодом 1 и `mutation score: 3/4 = 75%` на первом наборе и печатает выжившего мутанта `>=` → `>` в строке 11.
- После добавления `is_free_shipping(5000, False)` и `is_free_shipping(4999, False)` в `test_free_shipping` та же команда печатает `mutation score: 4/4 = 100%` и завершается с кодом 0.
- Обычный `python test_cart.py` проходит и до, и после мутационного тестирования, а операторы внутри строк и комментариев никогда не мутируются.
- Харнесс мутирует один оператор за запуск, использует свежий временный каталог для каждого мутанта и не изменяет рабочие файлы.
- Это небольшой обучающий харнесс, а не полноценный фреймворк мутаций: он знает пять операторов и один запускатель тестов и не умеет определять эквивалентных мутантов.

## Решение проблем
- Выживают все мутанты: тесты не запускаются против мутированной копии; проверьте, что `test_cart.py` импортирует `cart` из временной папки (она же рабочий каталог) и что команда тестов возвращает ненулевой код при падении.
- Убиваются все мутанты, включая бессмысленные: возможно, мутированный файл синтаксически некорректен; не ломайте отступы (заменяйте только диапазон токена) и посмотрите на падение, чтобы отличить синтаксическую ошибку от проваленной проверки.
- Выживший мутант пришёл из строки или лога: харнесс сматчил текст, а не токен; используйте позиции токенов `tokenize`, как в примере.
- Прогон медленный на большом модуле: мутируйте только изменённые функции, запускайте тесты параллельно или переходите на инкрементальный инструмент; полные прогоны оставьте для ночного CI.
- Выживший мутант эквивалентен: задокументируйте его в списке исключений с причиной и одной строкой доказательства; никогда не глушите целый модуль.

## Первоисточники
- [PIT mutation testing (JVM): concepts and operators](https://pitest.org/) · [PIT: quick start](https://pitest.org/quickstart/)
- [Stryker Mutator: mutant states and metrics](https://stryker-mutator.io/docs/mutation-testing-elements/mutant-states-and-metrics/) · [Stryker: JavaScript/TypeScript](https://stryker-mutator.io/docs/stryker-js/introduction/)
- [mutmut (Python mutation testing)](https://mutmut.readthedocs.io/en/latest/) · [cosmic-ray (Python)](https://cosmic-ray.readthedocs.io/en/latest/)
- [Wikipedia: Mutation testing](https://en.wikipedia.org/wiki/Mutation_testing)
