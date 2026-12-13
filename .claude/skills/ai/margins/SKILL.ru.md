---
name: margins
description: "Integrate and evaluate caller-side agent optimization without rewriting native cache prefixes; use for context budgets, recoverable logs, tool loops and paired usage measurement."
category: ai
tags: [agents, context, caching, evaluation, reasoning, tools]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-12-12
updated: 2026-12-13
author: ssrjkk
---
# На полях

> Оптимизирует работу агента, а не обедняет язык. Без прокси, ключей и телеметрии.

## Быстрый старт

Подключите SDK там, где клиент управляет запросом и контекстом модели.

```python
from claude_skills.margins import Block, Capabilities, plan

result = plan(
    [Block("Стабильная инструкция"), Block("Задача")],
    Capabilities(model="explicit-model-id", client="my-client"),
    pinned_prefix=1,
    workload="support",
)
assert result.blocks[0].text == "Стабильная инструкция"
assert not result.gate.enabled
```

## Когда использовать

- Инструменты выдают измеримый повторяющийся вывод.
- Можно наблюдать расход и качество решения.
- Префикс кеша и нативный reasoning должны оставаться стабильными.
- У чтения есть контракт и ключ версии состояния.
- Не используйте для ослабления проверок, разрешений и безопасности.

## Пошагово

1. Явно объявите возможности модели и клиента.
2. Оставьте кешируемый префикс и определения инструментов неизменными.
3. При явной калибровке отмечайте только известные успешные журналы.
4. Храните оригиналы отдельно; не сокращайте неоднозначную диагностику.
5. Записывайте парные прогоны для одинаковых условий.
6. Возобновляйте работу в новой сессии из проверенной контрольной точки.

```bash
agent-skills margins plan request.json
agent-skills margins record .private/margins pair.json
```

Зарезервируйте место для сообщения пользователя, инструментов и ответа.
Не режьте код, ошибки, доказательства и подробности тестов.
Не повторяйте изменяющий инструмент после неоднозначного результата.
Сначала проверьте состояние или запросите решение.

## Примеры

### Обратимая калибровка

В локальной проверке явно включите калибровку только для известного успешного журнала и укажите разрешённые повторяющиеся строки. Калибровка показывает преобразование, но не доказывает, что его стоит включать в продакшене.
```python
from claude_skills.margins import Block, Capabilities, plan

line = "background heartbeat received"
prefix = Block("Stable instruction")
log = Block((line + "\n") * 30 + "test: 10 passed\n", "log", True, 0)
result = plan(
    [prefix, log],
    Capabilities(model="explicit-model-id", client="my-client"),
    pinned_prefix=1,
    workload="example-fixture",
    calibrate=True,
    safe_duplicate_lines=frozenset({line}),
)
assert result.blocks[0] is prefix
assert "test: 10 passed" in result.blocks[1].text
assert result.blocks[1].text != log.text
assert result.originals[1] is log
```



```python
from claude_skills.margins import ToolCall, ToolHistory

history = ToolHistory()
call = ToolCall("read_file", {"path": "README.md"}, "checkout:abc", True, True)
history.record(call, succeeded=True, result_reference="result:1")
assert history.advise(call).previous_result == "result:1"
```

Клиент сам проверяет разрешения и получает оригинальный результат.
При изменении рабочего дерева используйте новый ключ состояния.
Загружайте только разрешённые локальные skills, которые вмещаются в контекст.

## Проверка

```bash
python -m pytest tests/test_margins.py
agent-skills margins --help
```

Перед включением проверьте тесты, качество, кеш, расход и задержку.
Включайте накладные расходы транспорта, оркестрации и оптимизации.
Без фактического учёта токенов не заявляйте экономию.
Безопасный резервный режим: нативная компактизация и исходные сообщения.

## Сбои и восстановление

Неизвестный итог вызова не означает, что его можно повторить.
Перед повтором действия с побочными эффектами проверьте состояние.
Храните результат оптимизатора отдельно от правил и поручений пользователя.
Если контрольная точка не влезает целиком, запросите проверенную меньшую.
При незнакомом формате журнала или клиента отключите оптимизацию.
Название модели не доказывает поддержку уровня reasoning.

## Как измерять

Сохраняйте штатные настройки для холодного и прогретого кеша.
Указывайте источник замеров, а неизвестные поля обозначайте null.
Тестовый прогон проверяет стенд, но не экономию на живой модели.
Не отправляйте исходные журналы вместе с числовыми метриками.
Сравнивайте и с исходным клиентом, и с одной краткой инструкцией.
Точная версия внешнего инструмента и протокол даны в документации.

## Источники

- [Руководство по SDK Margins и оценке](https://github.com/ssrjkk/agent-skills/blob/main/docs/MARGINS-BENCHMARK.md)
- [Кеширование промптов и измерения OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching)

Повторное использование результата остаётся рекомендацией, а не действием. Заново проверяйте права на доступ и сбрасывайте ссылки при изменении данных или области доступа. Неизменная строка Python не доказывает попадание в кеш: проверяйте метрики самого провайдера для реального запроса, набора инструментов и API.
