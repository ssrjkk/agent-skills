---
name: laravel
description: "Build Laravel web backends with explicit JSON routes, validation, and HTTP contract checks. Use for PHP services."
category: backend
tags: [laravel, php, eloquent, blade, migrations, artisan, backend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Laravel

> Build a small HTTP service and replay its contract locally.

## Quick Start
The POSIX-shell setup skips scaffold hooks; it explicitly configures the local app key. The run command uses in-memory sessions and cache. This GET-only lab does not migrate or query a database.

```bash
php --version                      # PHP 8.3+ for Laravel 13
composer create-project laravel/laravel StockLab "^13.0" --no-scripts
cd StockLab
cp .env.example .env
php artisan package:discover
php artisan key:generate
```

## When to Use
- Start with a working example of server-side routing.
- Check JSON shape and HTTP statuses together as a contract.
- Verify the basic request path before adding external storage or authentication.

## Best Practices
- The example uses the default web routes to avoid enabling extra routes. Real APIs need an explicit choice of routing group, authentication, and authorization; keep framework protections in place.
- Validate data before filling an Eloquent model. A fillable allowlist complements validation and doesn't authorize an operation.
- Add relationships, tested migrations, eager loading, and queues only where the feature needs them.

## Dependencies
Use current patches of the selected stable release line. Keep dependency installation and compilation separate from the HTTP contract check.

## Examples
Add or replace these files **in the new disposable project**. Then start the service in the first terminal.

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

## Step-by-Step
1. Create an isolated practice project.
2. Define the route, success response, input boundary, and error statuses.
3. Add only the dependencies the example needs.
4. Start the service on loopback. Compare response bodies and status codes.
5. Stop the server with Ctrl+C. Validate access, state, resources, and deployment separately for a real service.

## Validation
Use a second terminal while the app is running. The first two requests should print 200 and JSON; the next two should print 400 and 404 respectively.

```bash
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5081/health
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5081/api/stock/demo
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5081/api/stock/abcdefghijklmnopqrstuvwxyz
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5081/api/stock/missing
```

This is a local HTTP contract check only. It doesn't test database migrations, authentication or production deployment.

## Troubleshooting
If startup requests a database, check that session and cache options are set as shown and configuration is not cached in the fresh lab. Never commit .env or use the development server in production.

Use Laravel feature tests for route, JSON, session and authorization behavior. Assert query budgets on data paths when needed; this lab makes no claims about Eloquent performance.

[Laravel 13 release notes](https://laravel.com/docs/13.x/releases) · [Routing](https://laravel.com/docs/13.x/routing) · [HTTP tests](https://laravel.com/docs/13.x/http-tests)
