1. Запуск тестов

    pytest

2. Структура тестов

- tests/unit - модульные тесты
- tests/integration - интеграционные тесты
- tests/acceptance - приёмочные сценарии pytest-bdd

Состав tests/acceptance:

- bindings/common - сквозная обвязка: fixtures (clients, context, datasets, workspace), support (clients, context, factories, agent_settings, role_specific_rules, rules_source)
- bindings/build - обвязка сборки: step_definitions/common, facades (base/step_definitions/common и {zoocode,openhands,claude_agent,cline,codex}/support/{settings.py, clients.py}), builders (base/{roles,rules,ignore} и {zoocode,openhands,claude_agent,cline,codex}/{step_definitions, support/expectations})
- bindings/init - обвязка инициализации: step_definitions/{init_creation.py, init_idempotency.py}
- features/cli/build/{env}/{roles,rules,ignore}.feature - сценарии сборки по окружениям
- features/cli/init/init_agent_config.feature - сценарий инициализации
- runners/{init, build/{env}} - pytest-bdd раннеры
- conftest.py в корне репозитория подключает плагины bindings.*

3. Зависимости для разработки

Режим разработки устанавливает инструменты для тестов: pytest, pytest-bdd и polyfactory.
