1. Общие сведения

Пакет предоставляет две консольные команды: [`init-uni-ai`](pyproject.toml:30) и [`build-uni-ai`](pyproject.toml:29). Обе выполняются из корня целевого проекта.

2. init-uni-ai

Назначение: разворачивает исходную конфигурацию агентов из шаблонов пакета в каталог, заданный через [`UNI_AGENTS_PATH`](src/infrastructure/settings.py:18).

Создаваемые файлы:

- [`roles.yaml`](config/agents/roles.yaml) - роли
- [`ignore`](config/agents/ignore) - ignore-шаблоны
- [`rules/architecture.md`](config/agents/rules/architecture.md) - заглушка для описания архитектуры проекта
- [`rules/branches.md`](config/agents/rules/branches.md) - правила создания ветвей и черновиков PR
- [`rules/code-style.md`](config/agents/rules/code-style.md) - правила оформления кода
- [`rules/commits.md`](config/agents/rules/commits.md) - правила оформления коммитов
- [`pipelines/feature.yaml`](config/agents/pipelines/feature.yaml) - стартовый пайплайн разработки функциональности
- [`pipelines/bugfix.yaml`](config/agents/pipelines/bugfix.yaml) - стартовый пайплайн исправления ошибки
- [`pipelines/refactoring.yaml`](config/agents/pipelines/refactoring.yaml) - стартовый пайплайн рефакторинга

Существующие файлы не перезаписываются. Команда выводит списки созданных и пропущенных файлов. Если roles.yaml уже настроен под проект, стартовые пайплайны копируются как обычные шаблоны: их нужно отредактировать или удалить под роли проекта, иначе build-uni-ai сообщит имя пайплайна, шага и неизвестного агента и завершится с кодом 1.

Пример:

    init-uni-ai

3. build-uni-ai

Назначение: собирает нативную конфигурацию из исходного каталога [`UNI_AGENTS_PATH`](src/infrastructure/settings.py:18) для сборщика, заданного через [`UNI_BUILDER`](src/infrastructure/settings.py:23).

Доступные сборщики:

- Codex
- ZooCode
- ClaudeAgent
- OpenHands

Пайплайны из каталога [`pipelines/`](config/agents/pipelines) проверяются при чтении конфигурации: pydantic проверяет документ и граф, а репозиторий - ссылки на роли. При ошибке проверки команда выводит сообщение с именем пайплайна и шага и завершается с кодом 1, не создавая нативные файлы. Формат пайплайнов описан в разделе [pipelines.md](../configuration/pipelines.md).

Пример:

    build-uni-ai

Выбор сборщика без изменения `.env`:

    UNI_BUILDER=ClaudeAgent build-uni-ai

Команда выводит сообщение об успешной сборке с перечнем созданных файлов.
