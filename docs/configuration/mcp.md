1. Назначение

MCP-конфигурация описывает подключение внешних MCP-серверов, которые агент использует в работе. Пользователь хранит её в одном универсальном файле [`config/agents/mcp.json`](config/agents/mcp.json), а команда [`build-uni-ai`](pyproject.toml:29) раскладывает серверы в нативную MCP-конфигурацию выбранного инструмента.

2. Исходная конфигурация

Файл [`config/agents/mcp.json`](config/agents/mcp.json) создаётся и наполняется вручную: команда [`init-uni-ai`](pyproject.toml:30) его не создаёт, шаблона в пакете нет.

Файл имеет JSON-структуру с единственной секцией `mcpServers`, где ключ - имя сервера, а значение - запись сервера:

```json
{
  "mcpServers": {
    "trail": {
      "command": "trail",
      "args": ["mcp", "."],
      "alwaysAllow": ["trail_find_code", "trail_repo_map"]
    },
    "fetch": {
      "command": "uv",
      "args": ["tool", "run", "mcp-server-fetch"],
      "alwaysAllow": ["fetch"]
    }
  }
}
```

| Поле записи | Обязательность | Назначение |
|---|---|---|
| `command` | обязательно | команда запуска MCP-сервера |
| `args` | необязательно | список аргументов команды, по умолчанию пустой |
| `env` | необязательно | словарь переменных окружения сервера, по умолчанию пустой |
| `alwaysAllow` | необязательно | список инструментов сервера, разрешённых без подтверждения, по умолчанию пустой |
| `disabled` | необязательно | признак отключённого сервера, по умолчанию `false` |
| `timeout` | необязательно | таймаут запуска сервера в секундах, по умолчанию не задан |

Отсутствующее поле `command` приводит к ошибке валидации, так как значение обязательно и не может быть пустым. Остальные поля получают значения по умолчанию; разбор записи выполняется в [`JsonMCPConfigRepository`](src/infrastructure/repositories/configs/mcp.py:8).

3. Результат сборки по средам

| Среда | Файл результата | Формат | Маппинг полей |
|---|---|---|---|
| Zoo Code | [`.roo/mcp.json`](src/application/build/builders/zoocode/mcp.py:20) | JSON, секция `mcpServers` | `command`, `args`, `env`, `alwaysAllow`, `disabled`, `timeout` переносятся без изменений |
| Claude Agent | [`.mcp.json`](src/application/build/builders/claude_agent/mcp.py:17) | JSON, секция `mcpServers` | переносятся только `command`, `args`, `env` |
| Cline | [`.cline/mcp_settings.json`](src/application/build/builders/cline/mcp.py:20) | JSON, секция `mcpServers` | `command`, `args`, `env`, `timeout` переносятся без изменений; `alwaysAllow` становится полем `autoApprove`; `disabled` сохраняется |
| Codex | [`.codex/config.toml`](src/application/build/builders/codex/mcp.py:12) | TOML, секции `mcp_servers.<имя>` | `command`, `args`, `env` переносятся без изменений; `alwaysAllow` становится `enabled_tools`; `disabled` становится `enabled` с обратным значением, только при заданном `disabled`; `timeout` становится `startup_timeout_sec`, только при заданном `timeout` |
| OpenHands | [`.openhands/mcp.json`](src/application/build/builders/openhands/mcp.py:18) | JSON, секция `mcpServers` | переносятся `command`, `args`, `env`, `timeout` |

Поля `alwaysAllow` и `disabled` не переносятся в Claude Agent и OpenHands: эти среды не поддерживают соответствующие поля в нативной MCP-конфигурации, поэтому запись сервера содержит только перечисленные в таблице поля.

Необязательные поля (`args`, `env`, `alwaysAllow`, `disabled`, `timeout`) переносятся только тогда, когда они заданы в исходной записи. Пустые значения и `null` не записываются: поле `timeout` никогда не пишется как `null`, а в Codex `enabled` записывается только при заданном `disabled`.

4. Правила для Codex

Для Codex MCP-серверы попадают в тот же файл [`.codex/config.toml`](src/application/build/builders/codex/mcp.py:12), куда сборщик ролей пишет секции `agents.<slug>`:

- на каждый исходный сервер создаётся секция `mcp_servers.<имя>`, где имя совпадает с ключом из `mcpServers`
- секция `mcp_servers` записывается в существующий документ: сборщик читает файл, заменяет только секцию `mcp_servers` и сохраняет остальные секции, включая `agents.<slug>`, без изменений
- если файла ещё нет, он создаётся заново с единственной секцией `mcp_servers`
- значение `enabled` равно `true` для включённого сервера и `false` для отключённого, то есть инвертирует исходное поле `disabled`

Разбор и запись TOML выполняются библиотекой `tomlkit`.

5. Отсутствие MCP-серверов

Если файла [`config/agents/mcp.json`](config/agents/mcp.json) нет или секция `mcpServers` в нём пуста, набор серверов считается пустым. В этом случае целевые MCP-файлы сред не создаются и не изменяются, а в Codex секция `mcp_servers` отсутствует.

6. Связанные разделы

- [overview.md](overview.md) - структура исходной конфигурации
- [build-output.md](../usage/build-output.md) - результаты сборки
