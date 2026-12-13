---
name: llm-finetuning
description: "Prepare and evaluate supervised LLM fine-tuning with conversational data, Hugging Face TRL and LoRA or QLoRA. Use for task-specific model adaptation."
category: ai
tags: [llm-finetuning, ai, russian]
models: [sonnet, opus]
version: "1.1.0"
language: ru
original: llm-finetuning
---
# Тонкая настройка LLM

Дообучение с учителем меняет поведение, но не заменяет обновляемый источник знаний. LoRA обучает небольшой набор параметров адаптера; QLoRA сочетает адаптеры с замороженной квантованной основой. Размер адаптера, расход памяти и скорость зависят от модели и окружения.

## Быстрый старт

Начните с проверки данных без внешних зависимостей. В примере у каждого одноходового диалога есть стабильный идентификатор исходного документа. Если одному источнику соответствует несколько строк, делите данные по источникам или разговорам до применения шаблона.

## Когда использовать

- Применяйте SFT, если простой промпт не обеспечивает нужный формат, стиль или поведение на повторяющихся задачах.
- Для свежих фактов и ссылок используйте поиск по источникам. Сравнивайте результат с недообученной базовой моделью.
- Проверьте лицензии весов и данных. Не экспортируйте секреты пользователей и ненужные персональные данные.

## Порядок работы

1. Зафиксируйте тестовую выборку, версии данных, основы, токенизатора, шаблона и пакетов.
2. Просмотрите примеры, обработанные родным чат-шаблоном. Проверьте EOS и обрезание после токенизации.
3. Перед LoRA проверьте названия целевых модулей и число обучаемых параметров. Для QLoRA отдельно подтвердите поддержку оборудования и бэкенда квантования.
4. Кроме loss, измеряйте целевой результат. Перед выпуском проверьте отложенные, посторонние и проблемные сценарии.
5. Загружайте адаптер на совместимую версию основы. Объединяйте веса, только если это поддерживают модель, способ квантования и среда запуска; снова оцените итоговый артефакт.

## Примеры

Сохраните как `preflight.py` и запустите `python preflight.py`. Проверка должна отклонить пересечение выборок. Возвращаемые записи используют разговорный формат `messages` для TRL без предположений о шаблоне модели.

```python
def prepare(train, validation):
    if not train or not validation:
        raise ValueError("both splits need examples")
    if {row[0] for row in train} & {row[0] for row in validation}:
        raise ValueError("source appears in both splits")

    def convert(rows):
        for source_id, prompt, answer in rows:
            if not all(s.strip() for s in (source_id, prompt, answer)):
                raise ValueError("blank field")
        return [{"messages": [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": answer},
        ]} for _, prompt, answer in rows]

    return convert(train), convert(validation)


train = [("guide-a", "Name a spring month.", "April.")]
valid = [("guide-b", "Name a summer month.", "July.")]
train_rows, valid_rows = prepare(train, valid)
assert [m["role"] for m in train_rows[0]["messages"]] == ["user", "assistant"]
assert valid_rows[0]["messages"][1]["content"] == "July."
try:
    prepare(train, train)
except ValueError as exc:
    assert str(exc) == "source appears in both splits"
else:
    raise AssertionError("split contamination was accepted")
```

В актуальном [API TRL](https://huggingface.co/docs/trl/en/sft_trainer) токенизатор задаётся через `processing_class`, длина последовательности — в `SFTConfig`. Второй фрагмент предполагает уже загруженные `model`, `tokenizer`, `train_dataset` и `eval_dataset`; локальная проверка не запускает обучение.

```python
from trl import SFTConfig, SFTTrainer

trainer = SFTTrainer(
    model=model,
    processing_class=tokenizer,
    args=SFTConfig(output_dir="./reviewed-adapter-run", max_length=1024),
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
)
```

## Проверка

- Проверьте отсутствие общих источников, порядок ролей и непустой текст. На реальных данных ищите близкие дубликаты и пересечения связанных источников.
- До длинного обучения проверьте токенизацию и маску loss на одном батче. Loss только на ответах ассистента требует совместимого шаблона и проверки маски.
- Сравните основу и адаптер на одинаковых отложенных задачах. Снижение training loss не является основанием для выпуска.

## Диагностика

- OOM: проверьте длину последовательности, батч на устройство, состояние оптимизатора и пик памяти. Накопление градиента не уменьшает память одного примера.
- Модель повторяет промпт или завершает ответ раньше: сначала проверьте шаблон, EOS и маску loss, а не коэффициент обучения.

## Источники

- [Hugging Face TRL: SFTTrainer](https://huggingface.co/docs/trl/en/sft_trainer)
- [Hugging Face PEFT: LoRA](https://huggingface.co/docs/peft/en/developer_guides/lora)
- [Hugging Face PEFT: квантование](https://huggingface.co/docs/peft/en/developer_guides/quantization)
