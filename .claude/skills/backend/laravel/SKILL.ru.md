---
name: laravel
description: "Build Laravel web backends with explicit JSON routes, validation, and HTTP contract checks. Use for PHP services."
category: backend
tags: [laravel, backend, russian]
models: [sonnet, opus]
version: "1.1"
language: ru
original: laravel
author: ssrjkk
---
# Laravel

> Соберите небольшой HTTP-сервис и проверьте его контракт локально.

## Быстрый старт
Команды для POSIX пропускают хуки шаблона и отдельно создают ключ приложения. При запуске сессии и кеш используют память. Учебный пример только читает и не требует миграций и БД.

```bash
php --version                      # PHP 8.3+ for Laravel 13
composer create-project laravel/laravel StockLab "^13.0" --no-scripts
cd StockLab
cp .env.example .env
php artisan package:discover
php artisan key:generate
```

## Когда использовать
- Нужен работающий пример серверной маршрутизации.
- Нужно проверять форму JSON и HTTP-коды как единый контракт.
- Прежде чем подключать внешнее хранилище или аутентификацию, нужно проверить базовый путь запроса.

## Лучшие практики
- Пример использует стандартный файл веб-маршрутов. Для настоящего API явно задайте группу маршрутов, аутентификацию и права; не отключайте защиты фреймворка.
- Валидируйте данные перед заполнением модели Eloquent. Список fillable дополняет валидацию и не выдаёт право на операцию.
- Добавляйте связи, проверенные миграции, предварительную загрузку и очереди, когда этого требует функция.

## Зависимости
Используйте актуальные исправления выбранной стабильной ветки. Установку зависимостей и компиляцию отделяйте от проверки HTTP-контракта.

## Примеры
Создайте или замените перечисленные файлы **в новом учебном проекте**. Затем запустите сервис в первом терминале.

`routes/web.php`

```php
<?php

use Illuminate\Support\Facades\Route;

Route::get('/health', fn () => response()->json(['status' => 'ok']));

Route::get('/api/stock/{sku}', function (string $sku) {
    if (strlen($sku) > 20) {
        return response()->json(['error' => 'invalid_sku'], 400);
    }

    return $sku === 'demo'
        ? response()->json(['sku' => $sku, 'available' => 3])
        : response()->json(['error' => 'not_found'], 404);
});
```

```bash
SESSION_DRIVER=array CACHE_STORE=array APP_DEBUG=false   php artisan serve --host=127.0.0.1 --port=5081 --no-reload --tries=1
```

## Пошаговый процесс
1. Создайте отдельный учебный проект.
2. Определите маршруты, успешный ответ, границу ввода и статусы ошибок.
3. Добавьте только необходимые зависимости.
4. Запустите сервис на loopback. Сверьте тело и статус ответа.
5. Остановите сервер командой Ctrl+C. Для реального сервиса отдельно проверяйте права, состояние, ресурсы и развёртывание.

## Валидация
Пока приложение работает, откройте второй терминал. Первые два запроса должны вернуть код 200 и JSON, следующие два — 400 и 404 соответственно.

```bash
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5081/health
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5081/api/stock/demo
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5081/api/stock/abcdefghijklmnopqrstuvwxyz
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5081/api/stock/missing
```

Это проверка локального HTTP-контракта. Она не проверяет миграции, аутентификацию или продакшен-деплой.

## Устранение неполадок
Если запрашивается подключение к БД, сверьте настройки сессий и кеша и убедитесь, что конфигурация нового проекта не закеширована. Не коммитьте .env и не используйте сервер разработки в продакшене.

Для маршрутов, JSON, сессий и доступа используйте feature-тесты Laravel. При необходимости проверяйте число SQL-запросов отдельно: пример не измеряет производительность Eloquent.

[Laravel 13 release notes](https://laravel.com/docs/13.x/releases) · [Routing](https://laravel.com/docs/13.x/routing) · [HTTP tests](https://laravel.com/docs/13.x/http-tests)
