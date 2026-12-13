---
name: django
description: 'Build tested Django HTTP endpoints with explicit input validation, JSON responses, and reproducible boundary tests. Use for Django web backends.'
category: backend
tags: [django, backend, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: django
author: ssrjkk
---
# Django

> Соберите небольшой HTTP API с воспроизводимым контрактом без продакшен-инфраструктуры.

## Быстрый старт
Работайте в новом локальном каталоге. Установите только нужный фреймворк и сохраните блок приложения и блок тестов из примера в два файла. Пример считает цену от 1 до 10 товаров по 200 копеек и ничего не записывает.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install "Django>=5.2,<5.3"
```

## Когда использовать
- Сделать предсказуемый JSON-эндпоинт и проверить границу приёма внешнего ввода.
- Обернуть бизнес-правило простым HTTP-слоем до добавления БД, воркеров и API-фреймворка.
- Зафиксировать контракт тестами неверного ввода, метода и отсутствующего маршрута.
- Добавляйте аутентификацию и хранение по задаче: в примере только чтение.

## Лучшие практики

### Граница HTTP
- Явно задайте допустимый ввод. Отклоняйте пропуски, повторы, дроби и выход за пределы вместо неявного преобразования.
- Для денег используйте целые минимальные единицы и опишите их в JSON.
- Различайте ошибки валидации, метода и маршрута. Разрешите HEAD там, где безопасен GET; операции записи не должны быть GET.
- Когда пример растёт, отделяйте бизнес-правило от HTTP-интеграции.

### Безопасность продакшена
- Учебное приложение отключает DEBUG и берёт одноразовый ключ. Для деплоя отдельно настройте allowed hosts, CSRF, секреты и HTTPS.
- Валидируйте и ограничивайте ввод на границе. Аутентификация и авторизация проверяются отдельно.
- Фиксируйте версию зависимости и проверяйте обновления. Не переносите конфигурацию примера или dev-сервер в продакшен.
- До публикации проверьте конфигурацию, отсутствие секретов в логах и работу за реальным прокси.

## Зависимости
Python 3.12 и Django 5.2 LTS. Тесты используют клиент Django без сетевого слушателя. Отдельный REST-фреймворк не нужен.

```bash
python -m django --version
```

## Примеры
Сохраните приложение как `quote_lab.py`, тесты как `test_quote.py`. Блоки полные; им не нужна внешняя база или публичный эндпоинт.

```python
import re

import django
from django.conf import settings

settings.configure(
    SECRET_KEY="local-unit-test-only-not-for-deployment",
    ROOT_URLCONF=__name__,
    ALLOWED_HOSTS=["testserver"],
    DEBUG=False,
)
django.setup()

from django.http import JsonResponse
from django.urls import path
from django.views.decorators.http import require_safe


@require_safe
def quote(request):
    values = request.GET.getlist("quantity")
    if len(values) != 1 or re.fullmatch(r"[1-9]|10", values[0]) is None:
        return JsonResponse({"error": "invalid_quantity"}, status=400)
    quantity = int(values[0])
    return JsonResponse({"quantity": quantity, "total_cents": quantity * 200})


urlpatterns = [path("api/quote/", quote)]
```

```python
import unittest

import quote_lab  # configures the isolated app before the test client is used
from django.test import Client


class QuoteContract(unittest.TestCase):
    def setUp(self):
        self.client = Client()

    def test_good_boundaries(self):
        for n in (1, 10):
            with self.subTest(n=n):
                r = self.client.get("/api/quote/", {"quantity": n})
                self.assertEqual(r.status_code, 200)
                self.assertEqual(r.json(), {"quantity": n, "total_cents": n * 200})

    def test_invalid(self):
        for query in ("", "?quantity=0", "?quantity=11", "?quantity=2.5",
                      "?quantity=2&quantity=3", "?quantity=2%0A"):
            with self.subTest(query=query):
                r = self.client.get("/api/quote/" + query)
                self.assertEqual(r.status_code, 400)
                self.assertEqual(r.json(), {"error": "invalid_quantity"})

    def test_method_and_route(self):
        base = "/api/quote/?quantity=2"
        head = self.client.head(base)
        self.assertEqual(head.status_code, 200)
        self.assertEqual(head.content, b"")
        post = self.client.post(base)
        self.assertEqual(post.status_code, 405)
        self.assertEqual(post.headers["Allow"], "GET, HEAD")
        self.assertEqual(self.client.get("/not-found/").status_code, 404)
```

```bash
python -m unittest -v test_quote
```

Ожидается: значения 1 и 10 проходят, пропуск, повтор или неверный формат дают 400, POST возвращает 405, неизвестный маршрут — 404. Проверяется HTTP-контракт, а не аутентификация, миграции или доступность продакшена.

## Пошаговый процесс
1. Запишите допустимый ввод и коды ответа.
2. Сделайте обработчик с явными ответами успеха и валидации.
3. Добавьте тесты обеих границ, неверного ввода, метода и маршрута.
4. Запустите их в чистом окружении и проверьте JSON и коды.
5. Отдельно добавьте хранение и доступ, если они нужны, с тестами соответствующих границ.
6. Перед публикацией проверьте службу через её реальную входную точку.

## Валидация
- JSON использует согласованные поля и копейки; отказ ввода не скрыт.
- Для проверки отказов не нужны сетевые секреты и общая инфраструктура.
- HEAD не возвращает тело, POST не запускает обработчик чтения.
- Это детерминированный локальный тест, не оценка производительности и не сертификация безопасности.

## Решение проблем
- 404 на известном маршруте: проверьте путь и правило завершающего слеша.
- Неожиданный 400: посмотрите форму входа, включая повторённые ключи.
- При проблеме зависимости сначала проверьте документированную версию фреймворка и рантайма.
- [Тестирование Django](https://docs.djangoproject.com/en/5.2/topics/testing/overview/), [HTTP-декораторы](https://docs.djangoproject.com/en/5.2/topics/http/decorators/), [проверки деплоя](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).
