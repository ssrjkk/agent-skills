---
name: data-visualization
description: 'Create accessible static Matplotlib charts and standalone Plotly HTML. Use for honest, reproducible reporting and chart selection.'
category: data
tags: [data-visualization, data, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: data-visualization
author: ssrjkk
---
# Визуализация данных

> Постройте честный статический график и автономный интерактивный вариант на одних данных.

## Быстрый старт
Запускайте команды в каталоге проекта с правом записи. Используйте отдельное окружение Python и зафиксируйте версии, если артефакты нужно пересобирать позже.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install matplotlib plotly
```

В Windows PowerShell используйте `.venv\Scripts\Activate.ps1` либо запускайте команды напрямую через `.venv\Scripts\python.exe`.

## Когда использовать
- Сравнить категории или показать изменение показателя во времени.
- Подготовить статический отчёт без графического окружения и при необходимости интерактивную версию.
- Сделать график полезным без цвета, наведения, JavaScript или CDN.
- Не используйте один график как доказательство причинности или статистической значимости.

## Лучшие практики

### Выбор сравнения
- Столбики кодируют длину: начинайте количественную ось с нуля. Для временного ряда явно отмечайте ненулевой диапазон или логарифмическую шкалу.
- Для долей сохраняйте знаменатель; пропуск не равен нулю. Перед построением линии сортируйте даты.
- Добавьте единицы, источник и период. Если данные предварительные, подпишите это рядом с графиком.

### Читаемый запасной вариант
- Используйте подписи, паттерны линий или маркеры, а не только цвет. Для значимых графиков добавьте текстовое резюме или таблицу.
- Подсказки при наведении дополняют график, но не должны быть единственным источником значений. На странице со статическим изображением добавьте текстовое описание.
- Не публикуйте исходные приватные данные: интерактивный HTML может хранить координаты, которых не видно в интерфейсе.

## Зависимости
PNG использует Matplotlib с неинтерактивным Agg. Интерактивный вариант использует Plotly и включает JavaScript: файл крупнее, зато открывается без сети. Для примеров не нужны pandas и веб-сервер.

```bash
python -m pip show matplotlib plotly
```

## Примеры
Примеры независимы. Сохраните каждый блок в отдельный Python-файл и запустите в каталоге проекта. Данные синтетические, показатель измеряется в заказах.

### Статический PNG
```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

regions = ['Север', 'Центр', 'Юг']
orders = [10, 25, 15]
fig, ax = plt.subplots(layout="constrained")
bars = ax.bar(regions, orders, color="#176083")
ax.set(title='Заказы по регионам', ylabel='Заказы', ylim=(0, 30))
ax.bar_label(bars)
fig.savefig("orders-by-region.png", dpi=150)
plt.close(fig)
```

### Автономный HTML
```python
from html import escape
from pathlib import Path
import plotly.graph_objects as go

regions = ['Север', 'Центр', 'Юг']
orders = [10, 25, 15]
title = 'Заказы по регионам'
fig = go.Figure(go.Bar(x=regions, y=orders, text=orders, textposition="outside"))
fig.update_layout(title=title, yaxis_title='Заказы', yaxis_range=[0, 30])
summary = "; ".join(f"{region}: {count}" for region, count in zip(regions, orders))
chart = fig.to_html(full_html=False, include_plotlyjs=True)
document = (
    '<!doctype html><html lang="ru"><meta charset="utf-8">'
    f'<title>{escape(title)}</title><main><h1>{escape(title)}</h1>'
    f'<p>{escape(summary)}</p>{chart}</main></html>'
)
Path("orders-by-region.html").write_text(document, encoding="utf-8")
```

### Проверка файлов
Недостаточно увидеть файл на диске. Проверьте нулевое начало оси, числа в текстовом резюме и отсутствие удалённого загрузчика JavaScript.

```bash
python static_chart.py
python interactive_chart.py
```

## Пошаговый процесс
1. Сформулируйте вопрос читателя, показатель, период и источник.
2. Проверьте единицы, пропуски и дубли до построения графика.
3. Выберите подходящий график и сначала сделайте статическую версию.
4. Добавляйте интерактивность, только если она нужна для поиска или исследования.
5. Проверьте читаемость в целевом размере, без цвета и без наведения.
6. Выгрузите и проверьте файлы, опишите ограничения.

## Валидация
- Ожидаемые числа на обоих графиках: Север 10, Центр 25, Юг 15.
- PNG строится без графического сервера. HTML открывается локально и содержит текстовое резюме.
- Ось столбиков включает ноль. Единицы видны в заголовке или подписи оси.
- На странице со статическим изображением есть описание или связанная таблица.
- Скорость и доступность нужно проверять на странице встраивания, а не полагаться на выбор библиотеки.

## Решение проблем
- Если сервер пытается открыть окно, переключите backend до импорта pyplot.
- Если даты идут не по порядку, отсортируйте разобранные даты перед рисованием линии.
- Если HTML слишком велик, сначала согласуйте правила размещения, прежде чем заменить встроенную библиотеку на CDN.
- [Backend Matplotlib](https://matplotlib.org/stable/users/explain/figure/backends.html), [экспорт Plotly](https://plotly.com/python/interactive-html-export/), [описание сложных изображений W3C](https://www.w3.org/WAI/tutorials/images/complex/).
