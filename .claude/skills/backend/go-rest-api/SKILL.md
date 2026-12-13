---
name: go-rest-api
description: 'Build and test Go net/http JSON endpoints with method routing, bounded input, and deterministic HTTP contract tests.'
category: backend
tags: [go, golang, rest, api, http, backend, server]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-20
updated: 2026-12-13
---
# Go REST API

> Build a strict JSON endpoint and verify it with Go's standard library.

## Quick Start
Use a fresh local directory and a supported Go release; the method pattern requires Go 1.22 or newer. No router dependency is needed.

```bash
go mod init example.com/quote-lab
```

## When to Use
- Small JSON services and contract tests with no external database.
- Comparing real status codes, media-type checks and input boundaries.
- Entering through a local HTTP server after the handler tests pass.

## Best Practices

### Define the boundary
- Check Content-Type and bound the body before decoding. Require one JSON value and reject unexpected fields.
- Use integer cents; distinguish type errors from size limits and unsupported media.
- The standard JSON decoder accepts duplicate object keys; if your contract forbids them, enforce that explicitly.

### Keep operational claims honest
- Use request context for work that should stop when the request is cancelled.
- Set explicit timeouts and avoid logging request bodies or secrets.
- The example binds loopback only. A real deployment needs separate access and proxy configuration.

## Dependencies
Only the Go standard library. The tests use httptest, without a listening socket. The optional server runs locally.

```bash
go version
```

## Examples
Save the application as `main.go` and the tests as `main_test.go` in the same new directory.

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

Valid requests produce 200 with integer cents. Rejection covers 400, 405, 404, 413 and 415. After the tests, go run . starts the optional local server.

## Step-by-Step
1. Write the supported input or message format and expected outcomes.
2. Implement the smallest routing or connection lifecycle that can be checked.
3. Exercise acceptance, rejection and cleanup from the actual test harness.
4. Add persistence, authentication or deployment behavior only when their boundaries are clear.
5. Verify the real system separately before reporting throughput, uptime or security.

## Validation
- Check both quantity boundaries and JSON values.
- Check the rejected shape, size, media type, route and method.
- No storage, latency or production-readiness claim is made.

## Troubleshooting
- If go version identifies a different executable, install Go from the official site.
- [Go routing](https://go.dev/blog/routing-enhancements) and [httptest](https://pkg.go.dev/net/http/httptest).
