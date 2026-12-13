---
name: linux-ebpf-troubleshooting
description: "Разбирайте конкуренцию за ресурсы Linux через PSI, метрики без изменений и согласованную трассировку eBPF."
category: devops
tags: [linux, ebpf, troubleshooting, sre, kubernetes, chaos-engineering, networking]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-10-28
updated: 2026-12-13
language: ru
original: linux-ebpf-troubleshooting
author: ssrjkk
---
# Диагностика Linux и eBPF

## Когда использовать

Диагностика конкуренции за ресурсы с ограниченными наблюдениями без изменений. Сначала используйте базовые метрики, потом точки трассировки.

## Зависимости

```bash
python --version
```

## Быстрый старт

Сохраните как `demo.py`, запустите `python demo.py`. Вход имитирует Linux PSI, права ядра не нужны.

```python
def average_stall(lines: str) -> dict[str, float]:
    result = {}
    for line in lines.splitlines():
        kind, *fields = line.split()
        data = dict(item.split("=", 1) for item in fields)
        result[kind] = float(data["avg10"])
    return result

sample = ("some avg10=1.25 avg60=0.48 avg300=0.09 total=10000\n"
          "full avg10=0.25 avg60=0.09 avg300=0.02 total=1200")
assert average_stall(sample) == {"some": 1.25, "full": 0.25}
print("Linux PSI fixture interpreted")
```

## Примеры

```text
Сопоставляйте одинаковые окно, нагрузку и cgroup.
PSI some: простаивает хотя бы одна задача; full: все не-бездействующие задачи простаивают из-за ресурса.
```

## Пошагово

1. Зафиксируйте время и охват симптомов. Сопоставьте частоту, ошибки и задержки приложения с использованием, насыщением и ошибками ресурсов.
2. Сравните PSI процессора, памяти и I/O с остальными метриками. Для CPU full на уровне системы смысл не определён, а новые ядра показывают ноль для совместимости; проверьте область.
3. Высокий load average сам по себе не доказывает насыщение CPU. Для выборок используйте согласованный инструмент и область.
4. Точки наблюдения подключайте с минимальными правами, ограниченным окном и условием остановки. Оцените накладные расходы и чувствительность данных.

## Проверка

Проверяется разбор avg10 для some/full. Живое ядро, первопричина, программы eBPF, создание сбоев и изменение дескрипторов не проверяются.

## Устранение неполадок

Проверьте, кто держит удалённый открытый файл, и используйте штатное переоткрытие или перезапуск службы. Не обнуляйте чужие дескрипторы.

## Первоисточники

- [Linux kernel Pressure Stall Information](https://docs.kernel.org/accounting/psi.html)
- [bpftrace language and probe guides](https://bpftrace.org/docs/latest)
