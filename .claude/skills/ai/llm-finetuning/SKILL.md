---
name: llm-finetuning
description: "Prepare and evaluate supervised LLM fine-tuning with conversational data, Hugging Face TRL and LoRA or QLoRA. Use for task-specific model adaptation."
category: ai
tags: [finetuning, lora, llama, mistral, unsloth, llm]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-05-14
updated: 2026-12-13
---
# LLM Fine-Tuning

Use supervised fine-tuning to adapt behavior, not as a live knowledge store. LoRA trains a small set of adapter parameters; QLoRA combines adapters with a quantized frozen base. Do not assume a fixed memory budget, adapter size, or training speed.

## Quick Start

Run the dependency-free data preflight first. It assumes one turn per example, each with a stable source-document ID. Split by document or conversation before templating, not by individual rows when multiple rows share a source.

## When to Use

- Consider SFT for repeatable format, style or task-behavior gaps that survive a prompt baseline.
- Use retrieval when answers depend on fresh reference facts or need citations. Compare against the untuned base before spending on training.
- Check model weights, data licenses and permissions; keep user secrets and unnecessary personal data out of training exports.

## Step-by-Step

1. Freeze a test set and pin dataset, base revision, tokenizer, template and package versions.
2. Inspect rendered chat examples with the model's tokenizer. Preserve the template's EOS requirements and inspect truncation after tokenization.
3. For a LoRA run, verify target module names on this model and inspect the number of trainable parameters. For QLoRA, check the quantization backend and device support separately.
4. Use a validation metric tied to the task in addition to loss. Check held-out behavior, unrelated tasks and failure cases before serving the adapter.
5. Load the saved adapter with a compatible base revision. Merge only if the chosen model, quantization and serving stack support it; rerun evaluation on the actual artifact.

## Examples

Save as `preflight.py`. Run `python preflight.py`; it must reject a contaminated split. The returned rows use conversational `messages` for TRL, without assuming a model template.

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

When the dataset and stack are ready, the current [TRL API](https://huggingface.co/docs/trl/en/sft_trainer) takes the tokenizer as `processing_class` and sequence length in `SFTConfig`. This separate sketch assumes already loaded `model`, `tokenizer`, `train_dataset` and `eval_dataset`; the local preflight does not run a trainer.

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

## Validation

- Check exact source isolation, role order and nonempty content. With real data also check near duplicates and contamination from related sources.
- Check one tokenized batch and loss masks before a long run. Assistant-only loss needs a compatible template; do not enable it without verifying its masks.
- Compare baseline and candidate on the same held-out tasks and record regressions; lower training loss alone does not justify release.

## Troubleshooting

- OOM: inspect token length, per-device batch, optimizer state and peak memory; gradient accumulation changes effective batch but does not make a single sample fit.
- Echoed prompts or early stopping: inspect chat formatting, EOS and loss-mask coverage before tuning learning rate.

## References

- [Hugging Face TRL: SFT Trainer](https://huggingface.co/docs/trl/en/sft_trainer)
- [Hugging Face PEFT: LoRA](https://huggingface.co/docs/peft/en/developer_guides/lora)
- [Hugging Face PEFT: Quantization](https://huggingface.co/docs/peft/en/developer_guides/quantization)
