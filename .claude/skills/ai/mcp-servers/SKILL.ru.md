---
name: mcp-servers
description: "Build and test a local MCP server, separating tools, resources and transport from any remote deployment."
category: ai
tags: [mcp-servers, ai, russian]
models: [sonnet, opus]
version: "1.0"
language: ru
original: mcp-servers
author: ssrjkk
---
# Model Context Protocol Servers

## Когда использовать

MCP удобен, когда приложению нужен стандартный способ обнаруживать и вызывать инструменты или читать ресурсы. Для доверенного локального дочернего процесса выбирайте `stdio`. Удалённый Streamable HTTP — отдельная область ответственности и безопасности.

## Быстрый старт

Демонстрация запускается без ключей и обращения к внешним сервисам.

```bash
python -m pip install "mcp==1.30.0"
python workshop_mcp.py
```

## Примеры

<!-- bounded-ai-smoke -->
```python
import asyncio
import sys
from pathlib import Path
from typing import Literal

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP

server = FastMCP("workshop-fixture")


@server.tool()
def workshop_hours(day: Literal["monday", "tuesday"]) -> str:
    """Return opening time from the local workshop fixture."""
    return {"monday": "09:00", "tuesday": "10:00"}[day]


@server.resource("workshop://location")
def workshop_location() -> str:
    return "Room B"


async def verify() -> None:
    params = StdioServerParameters(
        command=sys.executable, args=[str(Path(__file__).resolve()), "serve"]
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as client:
            await client.initialize()
            assert [tool.name for tool in (await client.list_tools()).tools] == ["workshop_hours"]
            result = await client.call_tool("workshop_hours", {"day": "monday"})
            assert not result.isError
            assert result.content[0].model_dump()["text"] == "09:00"
            invalid = await client.call_tool("workshop_hours", {"day": "wednesday"})
            assert invalid.isError
            resources = await client.list_resources()
            assert [str(item.uri) for item in resources.resources] == ["workshop://location"]
            location = await client.read_resource(resources.resources[0].uri)
            assert location.contents[0].model_dump()["text"] == "Room B"
    print("tool, schema and resource OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["serve"]:
        server.run(transport="stdio")
    else:
        asyncio.run(verify())
```

## Пошаговая настройка

1. Определите минимальную возможность. Инструмент выполняет операцию, ресурс даёт адресуемое содержимое, промпт служит переиспользуемым шаблоном. Не смешивайте их.
2. Выберите транспорт. Для stdio используйте stdout только для протокола, stderr — для диагностики. Не запускайте сервер из недоверенного кода.
3. Проверьте обнаружение и операции реальным клиентом. Неверные аргументы должны возвращать ошибку, а не успешный ответ.
4. Перед отдельным удалённым деплоем сверяйтесь с вашей версией спецификации: настройте авторизацию транспорта, проверку Origin и минимальные права. Не отдавайте секреты, сырые пути и доступы к БД.

## Валидация

Сохраните пример как `workshop_mcp.py`. Команда создаёт клиент, который запускает сервер, инициализирует протокол, находит и вызывает инструмент чтения, получает ошибку на неверном значении перечисления и читает синтетический ресурс, затем завершает работу.

## Ограничения

Это офлайн-пример на Python SDK 1.x, а не размещённый MCP endpoint, аудит безопасности или интеграция с моделью. Промпты, HTTP, аутентификация и авторизация не тестируются. Если инициализация не удалась, проверьте исполняемый файл, версию SDK и лишний вывод в stdout.

## Источники

- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- [MCP tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
