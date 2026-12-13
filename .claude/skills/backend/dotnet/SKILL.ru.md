---
name: dotnet
description: "Build and test ASP.NET Core Minimal APIs with explicit HTTP responses. Use for .NET backend services."
category: backend
tags: [dotnet, backend, russian]
models: [sonnet, opus]
version: "1.1"
language: ru
original: dotnet
author: ssrjkk
---
# .NET / ASP.NET Core

> Соберите небольшой HTTP-сервис и проверьте его контракт локально.

## Быстрый старт
В пустом шаблоне не нужен провайдер EF Core или сервер БД. Явный URL не зависит от профиля запуска и локального сертификата разработчика.

```bash
dotnet --version                     # .NET SDK 10.x
dotnet new web -n StockLab -f net10.0
cd StockLab
```

## Когда использовать
- Нужен работающий пример серверной маршрутизации.
- Нужно проверять форму JSON и HTTP-коды как единый контракт.
- Прежде чем подключать внешнее хранилище или аутентификацию, нужно проверить базовый путь запроса.

## Лучшие практики
- Возвращайте типизированные DTO вместо сущностей EF. Добавляйте провайдер EF Core только при необходимости и проверяйте миграции на этом провайдере.
- Подключайте обработчик исключений до middleware, ошибки которых он должен перехватывать. Аутентификация должна идти перед авторизацией; не отдавайте диагностический стек клиенту.
- Регистрируйте реальные зависимости в DI. Учебный пример без хранилища не требует внешних служб.

## Зависимости
Используйте актуальные исправления выбранной стабильной ветки. Установку зависимостей и компиляцию отделяйте от проверки HTTP-контракта.

## Примеры
Создайте или замените перечисленные файлы **в новом учебном проекте**. Затем запустите сервис в первом терминале.

`Program.cs`

```csharp
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/health", () => TypedResults.Ok(new { status = "ok" }));
app.MapGet("/api/stock/{sku}", (string sku) =>
{
    if (sku.Length > 20)
        return Results.BadRequest(new { error = "invalid_sku" });

    return sku == "demo"
        ? Results.Ok(new { sku, available = 3 })
        : Results.NotFound(new { error = "not_found" });
});

app.Run();
```

```bash
dotnet run --no-launch-profile --urls http://127.0.0.1:5080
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
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5080/health
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5080/api/stock/demo
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5080/api/stock/abcdefghijklmnopqrstuvwxyz
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5080/api/stock/missing
```

Это проверка локального HTTP-контракта. Она не проверяет миграции, аутентификацию или продакшен-деплой.

## Устранение неполадок
Если порт занят, замените его и в команде запуска, и во всех запросах curl. Если приложение не находит зависимость, проверьте её регистрацию и время жизни. Для диагностики используйте логи, не включая подробные ошибки для публичных клиентов.

В существующем приложении проверяйте реальный конвейер интеграционными тестами. Если важна семантика SQL, проверяйте её на тестовой БД нужного провайдера.

[.NET support](https://learn.microsoft.com/en-us/dotnet/core/releases-and-support) · [Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis?view=aspnetcore-10.0) · [Middleware ordering](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/middleware/?view=aspnetcore-10.0)
