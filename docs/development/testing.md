1. Запуск тестов

    pytest

2. Структура тестов

- tests/unit - модульные тесты
- tests/integration - интеграционные тесты
- tests/acceptance - приёмочные сценарии pytest-bdd

Состав tests/acceptance:

- bindings/common - сквозная обвязка: fixtures (clients, context, datasets, workspace), support (clients, context, factories, agent_settings, role_specific_rules, rules_source, skills_source, mcp_source)
- bindings/build - обвязка сборки: step_definitions/common, facades (base/step_definitions/common и {zoocode,openhands,claude_agent,cline,codex}/support/{settings.py, clients.py}), builders (base/{roles,rules,ignore,skills,mcp} и {zoocode,openhands,claude_agent,cline,codex}/{step_definitions, support/expectations})
- bindings/init - обвязка инициализации: step_definitions/{init_creation.py, init_idempotency.py}
- features/cli/build/{env}/{roles,rules,ignore,skills,mcp}.feature - сценарии сборки по окружениям
- features/cli/init/init_agent_config.feature - сценарий инициализации
- runners/{init, build/{env}} - pytest-bdd раннеры
- conftest.py в корне репозитория подключает плагины bindings.*

3. Тесты скилов

Сценарии сборки скилов лежат в `features/cli/build/{env}/skills.feature` для каждого окружения и проверяют: создание каталога скилов и подкаталога `<name>/SKILL.md` на каждый исходный скил, совпадение frontmatter `name` и `description` с исходным скилом, сохранение тела, удаление устаревших подкаталогов, кавычки `description` только при необходимости, отсутствие целевого каталога при пустом наборе скилов и сообщение об успешной сборке. Отдельные сценарии учитывают сосуществование скилов и навыков ролей в `.cline/skills`.

Модульные тесты скилов лежат в `tests/unit`:

- entities/[`test_skill.py`](tests/unit/entities/test_skill.py) - обязательные поля модели скила
- infrastructure/repositories/configs/[`test_skills.py`](tests/unit/infrastructure/repositories/configs/test_skills.py) - алфавитный порядок, отсутствие каталога и ошибка при расхождении `name` с именем файла
- application/build/builders/base/[`test_skills.py`](tests/unit/application/build/builders/base/test_skills.py) - Null-билдер скилов
- application/build/builders/{zoocode,openhands,claude_agent,cline,codex}/test_skills.py - билдеры среды

4. Тесты MCP-конфигурации

Сценарии сборки MCP-конфигурации лежат в `features/cli/build/{env}/mcp.feature` для каждого окружения и проверяют: создание файла среды с секцией `mcpServers` и записью на каждый исходный сервер, перенос `command`, `args` и `env`, перенос или отсутствие специфичных полей (`alwaysAllow`, `disabled`, `timeout`), отсутствие файла при пустом наборе серверов; для Codex дополнительно - сохранение секций `agents.<slug>` при дополнении существующего файла.

Модульные тесты MCP-конфигурации лежат в `tests/unit`:

- entities/[`test_mcp.py`](tests/unit/entities/test_mcp.py) - модель MCP-сервера и набора серверов
- infrastructure/repositories/configs/[`test_mcp.py`](tests/unit/infrastructure/repositories/configs/test_mcp.py) - разбор файла `mcp.json` и значения по умолчанию
- application/build/builders/base/[`test_mcp.py`](tests/unit/application/build/builders/base/test_mcp.py) - Null-билдер и JSON-билдер MCP-конфигурации
- application/build/builders/{zoocode,openhands,claude_agent,cline,codex}/test_mcp.py - билдеры среды

5. Зависимости для разработки

Режим разработки устанавливает инструменты для тестов: pytest, pytest-bdd и polyfactory.
