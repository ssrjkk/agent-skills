# First skill: turn a bug into a repeatable check

[Browser exercise](https://ssrjkk.github.io/agent-skills/academy/qa.html) · [Практика в браузере](https://ssrjkk.github.io/agent-skills/academy/qa.ru.html) · [pytest skill EN](../../.claude/skills/qa/pytest/SKILL.md) · [pytest skill RU](../../.claude/skills/qa/pytest/SKILL.ru.md)

From a reviewed checkout, run with Python 3.10 or newer:

```sh
python examples/first-skill/run.py
```

```text
Before: 3000 RUB subtotal -> 299 RUB shipping (expected 0 RUB)
Before: 2/3 checks passed
After:  3/3 checks passed
```

The example compares the rule against the three recorded values in the
[synthetic Academy fixture](../../academy/qa.json), then checks a corrected
implementation. It uses the Python standard library and does not install
anything, call a model, access a real store, or modify your files.

- Run with `--variant observed` to see a failing command (exit 1).
- Run with `--variant fixed` to verify the corrected command (exit 0).
- Read the pytest skill for the reusable test pattern. To try an agent next,
  ask it to turn the three cases into one parameterized test, then run that
  test yourself. The output above is deterministic fixture evidence, not
  a claim about model performance.

## По-русски

Скрипт проверяет три учебных значения вокруг порога бесплатной доставки:
ниже, ровно на пороге и выше. Ровно на пороге записанный ответ ошибочен.
Исправленное правило проходит все три проверки. Английские строки вывода
показаны выше, ключи, установка и аккаунт не нужны. Для следующего шага
открой русский навык pytest и попроси агента оформить эти случаи одним
параметризованным тестом. Проверь результат запуском теста.
