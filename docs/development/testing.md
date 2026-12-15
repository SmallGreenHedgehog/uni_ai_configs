1. Запуск тестов

    pytest

2. Структура тестов

- tests/unit - модульные тесты
- tests/integration - интеграционные тесты
- tests/acceptance - приёмочные сценарии pytest-bdd

Состав tests/acceptance:

- bindings/common - сквозная обвязка: fixtures (clients, context, datasets, workspace), step_definitions (build/common, init/init_creation, init/init_idempotency), support (clients, context, factories, agent_settings, role_specific_rules, rules_source)
- bindings/facades - фасадные шаги: base/step_definitions/common (параметризованные) и {zoocode,openhands,claude_agent,cline,codex}/support/{settings.py, clients.py}
- bindings/builders - шаги сборки: base/{roles,rules,ignore} и {zoocode,openhands,claude_agent,cline,codex}/{step_definitions, support/expectations}
- features/cli/build/{env}/{roles,rules,ignore}.feature - сценарии сборки по окружениям
- features/cli/init/init_agent_config.feature - сценарий инициализации
- test_runners/{init, build/{env}} - pytest-bdd раннеры
- conftest.py в корне репозитория подключает плагины bindings.*

3. Зависимости для разработки

Режим разработки устанавливает инструменты для тестов: pytest, pytest-bdd и polyfactory.
