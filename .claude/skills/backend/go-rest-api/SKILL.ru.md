---
name: go-rest-api
description: 'Build and test Go net/http JSON endpoints with method routing, bounded input, and deterministic HTTP contract tests.'
category: backend
tags: [go-rest-api, backend, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: go-rest-api
author: ssrjkk
---
# Go REST API

> Соберите строгий JSON-эндпоинт и проверьте его стандартной библиотекой Go.

## Быстрый старт
Возьмите новый локальный каталог и поддерживаемую версию Go: шаблон пути с HTTP-методом требует Go 1.22+. Внешний роутер не нужен.

```bash
go mod init example.com/quote-lab
```

## Когда использовать
- Небольшие JSON-сервисы и контрактные тесты без внешней базы.
- Проверка реальных кодов, media type и границ входа.
- Локальный HTTP-сервер после проверки обработчиков.

## Лучшие практики

### Явная граница
- Проверьте Content-Type и ограничьте тело перед разбором. Принимайте одно JSON-значение, отклоняйте неизвестные поля.
- Используйте целые копейки; отделяйте ошибку типа от лимита размера и формата.
- Стандартный JSON-декодер принимает повторяющиеся ключи. Если договором они запрещены, нужна отдельная проверка.

### Проверяемые эксплуатационные требования
- Для отменяемой работы используйте контекст запроса.
- Задавайте таймауты и не записывайте тела запросов или секреты в лог.
- Пример слушает только loopback; для продакшена отдельно настройте доступ и прокси.

## Зависимости
Только стандартная библиотека Go. httptest проверяет обработчик без сетевого слушателя. Дополнительный сервер работает локально.

```bash
go version
```

## Примеры
Сохраните приложение как `main.go`, тесты как `main_test.go` в одном новом каталоге.

```go
package main

import (
	"encoding/json"
	"errors"
	"io"
	"log"
	"mime"
	"net/http"
	"time"
)

func respond(w http.ResponseWriter, status int, payload any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(payload)
}

func quote(w http.ResponseWriter, r *http.Request) {
	mediaType, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
	if err != nil || mediaType != "application/json" {
		respond(w, 415, map[string]string{"error": "expected_json"})
		return
	}
	decoder := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1024))
	decoder.DisallowUnknownFields()
	var input struct {
		Quantity int `json:"quantity"`
	}
	first := decoder.Decode(&input)
	var extra any
	var tail error
	if first == nil {
		tail = decoder.Decode(&extra)
	}
	var tooLarge *http.MaxBytesError
	switch {
	case errors.As(first, &tooLarge) || errors.As(tail, &tooLarge):
		respond(w, 413, map[string]string{"error": "body_too_large"})
	case first != nil || !errors.Is(tail, io.EOF) || input.Quantity < 1 || input.Quantity > 10:
		respond(w, 400, map[string]string{"error": "invalid_quote"})
	default:
		respond(w, 200, map[string]int{"quantity": input.Quantity, "total_cents": input.Quantity * 200})
	}
}

func routes() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /api/quote", quote)
	return mux
}

func main() {
	server := &http.Server{
		Addr: "127.0.0.1:8080", Handler: routes(),
		ReadHeaderTimeout: 3 * time.Second, ReadTimeout: 5 * time.Second,
		WriteTimeout: 5 * time.Second, IdleTimeout: 15 * time.Second,
	}
	log.Fatal(server.ListenAndServe())
}
```

```go
package main

import (
	"encoding/json"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestQuote(t *testing.T) {
	tests := []struct {
		name, method, path, media, body string
		status                          int
	}{
		{"lower", "POST", "/api/quote", "application/json", `{"quantity":1}`, 200},
		{"upper", "POST", "/api/quote", "application/json", `{"quantity":10}`, 200},
		{"missing", "POST", "/api/quote", "application/json", `{}`, 400},
		{"unknown", "POST", "/api/quote", "application/json", `{"quantity":2,"other":1}`, 400},
		{"fraction", "POST", "/api/quote", "application/json", `{"quantity":2.5}`, 400},
		{"range", "POST", "/api/quote", "application/json", `{"quantity":11}`, 400},
		{"trailing value", "POST", "/api/quote", "application/json", `{"quantity":2} {}`, 400},
		{"size", "POST", "/api/quote", "application/json", strings.Repeat(" ", 1200), 413},
		{"media", "POST", "/api/quote", "text/plain", `{"quantity":2}`, 415},
		{"method", "GET", "/api/quote", "", "", 405},
		{"route", "POST", "/missing", "", "", 404},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			req := httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))
			req.Header.Set("Content-Type", tt.media)
			out := httptest.NewRecorder()
			routes().ServeHTTP(out, req)
			if out.Code != tt.status {
				t.Fatalf("status: got %d, want %d", out.Code, tt.status)
			}
			if tt.status == 200 {
				var got map[string]int
				want := 1
				if tt.name == "upper" {
					want = 10
				}
				if err := json.Unmarshal(out.Body.Bytes(), &got); err != nil ||
					len(got) != 2 || got["quantity"] != want || got["total_cents"] != want*200 {
					t.Fatalf("unexpected JSON: %s", out.Body.String())
				}
			}
		})
	}
}
```

```bash
go test -v ./...
```

Корректный запрос даёт 200 и сумму в копейках. Проверяются отказы 400, 405, 404, 413 и 415. После тестов go run . запускает необязательный локальный сервер.

## Пошаговый процесс
1. Запишите формат входа или сообщения и ожидаемые результаты.
2. Реализуйте минимальную маршрутизацию или цикл соединения, который можно проверить.
3. Проверьте успех, отказ и завершение через настоящий тест.
4. Добавляйте хранение, доступ и деплой только после определения их границ.
5. Отдельно проверьте реальные условия, прежде чем заявлять пропускную способность, доступность или безопасность.

## Валидация
- Проверьте обе границы количества и значения JSON.
- Проверьте отказ по форме, объёму, формату, маршруту и методу.
- Проверка ничего не говорит о хранении, задержке и готовности продакшена.

## Решение проблем
- Если go version запускает не тот инструмент, установите Go с официального сайта.
- [Маршрутизация Go](https://go.dev/blog/routing-enhancements), [httptest](https://pkg.go.dev/net/http/httptest).
