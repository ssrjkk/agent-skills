---
name: dotnet
description: "Build and test ASP.NET Core Minimal APIs with explicit HTTP responses. Use for .NET backend services."
category: backend
tags: [dotnet, csharp, aspnet-core, ef-core, minimal-api, backend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# .NET / ASP.NET Core

> Build a small HTTP service and replay its contract locally.

## Quick Start
The empty web template needs no EF Core provider or database. The explicit URL does not depend on launch profiles or a local development certificate.

```bash
dotnet --version                     # .NET SDK 10.x
dotnet new web -n StockLab -f net10.0
cd StockLab
```

## When to Use
- Start with a working example of server-side routing.
- Check JSON shape and HTTP statuses together as a contract.
- Verify the basic request path before adding external storage or authentication.

## Best Practices
- Prefer typed DTOs over exposing EF entities; use an EF Core provider only when storage is needed, and validate migrations against that provider.
- Put the exception handler before middleware whose failures it should catch. For secured endpoints, authenticate before authorization; keep diagnostics out of client error bodies.
- Use dependency injection for real collaborators. Keep this no-storage example small enough to run without external services.

## Dependencies
Use current patches of the selected stable release line. Keep dependency installation and compilation separate from the HTTP contract check.

## Examples
Add or replace these files **in the new disposable project**. Then start the service in the first terminal.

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

## Step-by-Step
1. Create an isolated practice project.
2. Define the route, success response, input boundary, and error statuses.
3. Add only the dependencies the example needs.
4. Start the service on loopback. Compare response bodies and status codes.
5. Stop the server with Ctrl+C. Validate access, state, resources, and deployment separately for a real service.

## Validation
Use a second terminal while the app is running. The first two requests should print 200 and JSON; the next two should print 400 and 404 respectively.

```bash
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5080/health
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5080/api/stock/demo
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5080/api/stock/abcdefghijklmnopqrstuvwxyz
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5080/api/stock/missing
```

This is a local HTTP contract check only. It doesn't test database migrations, authentication or production deployment.

## Troubleshooting
If the port is in use, change the same port in the launch command and all the curl calls. If a real service can't be resolved, check its registration and lifetime; inspect startup logs without enabling detailed errors for public clients.

With an existing app, use integration tests for the actual pipeline and a provider-specific test database when SQL behavior matters.

[.NET support](https://learn.microsoft.com/en-us/dotnet/core/releases-and-support) · [Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis?view=aspnetcore-10.0) · [Middleware ordering](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/middleware/?view=aspnetcore-10.0)
