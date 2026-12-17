1. Обзор архитектуры

Проект построен на разделении кода на слои. Зависимости направлены от внешних слоёв к внутренним.

2. Слои и их назначение

src/entities - модели данных

| Модель | Содержимое |
|---|---|
| роль | slug, name, description, roleDefinition, whenToUse, customInstructions, groups, source |
| правило | имя файла и содержимое |
| ignore-запись | шаблон |
| скил | name, description, тело Markdown |
| MCP-сервер | name, command, args, env, allowed_tools, disabled, timeout |
| шаблон конфигурации | относительный путь и содержимое |

Свойство [`role_body`](src/entities/role.py:16) роли объединяет определение роли, условия применения и инструкции в одно тело. Скил задан моделью [`Skill`](src/entities/skill.py:4). MCP-сервер задан моделью [`MCPServer`](src/entities/mcp.py:6), набор серверов - моделью [`MCPConfig`](src/entities/mcp.py:16); поле `allowed_tools` соответствует исходному полю `alwaysAllow`.

src/application - прикладная логика

Сборка конфигурации собрана в каталоге [`src/application/build`](src/application/build/__init__.py):

| Каталог | Назначение |
|---|---|
| [`build/facades`](src/application/build/facades/base/config_builder_facade.py:10) | базовый фасад оркестрирует build() и проверяет обязательные атрибуты; [`create_builder_facade()`](src/application/build/facades/facade_factory.py:8) создаёт фасад по имени; пять тонких фасадов: Zoo Code, OpenHands, Claude Agent, Cline, Codex |
| [`build/builders/base`](src/application/build/builders/base/roles.py:7) | контракты билдеров ролей, правил, ignore-записей, скилов и MCP-конфигурации, а также их Null-варианты |
| [`build/builders`](src/application/build/builders/zoocode/roles.py:6) | per-environment билдеры по каталогам zoocode, openhands, claude_agent, cline, codex; в каждом каталоге файлы roles.py, rules.py, ignore.py, skills.py и mcp.py, реализующие только build() |

Контракт билдера скилов задан в [`SkillsBuilder`](src/application/build/builders/base/skills.py:7) вместе с [`NullSkillsBuilder`](src/application/build/builders/base/skills.py:15); per-environment билдеры скилов лежат в [`zoocode/skills.py`](src/application/build/builders/zoocode/skills.py:6) и аналогичных файлах остальных каталогов. Базовый фасад хранит класс билдера скилов в [`_skills_builder_class`](src/application/build/facades/base/config_builder_facade.py:16), а каждый из пяти фасадов задаёт его значение.

MCP-слой устроен по той же схеме. Контракт билдера задан в [`MCPBuilder`](src/application/build/builders/base/mcp.py:8); [`NullMCPBuilder`](src/application/build/builders/base/mcp.py:16) ничего не записывает, [`JsonMCPBuilder`](src/application/build/builders/base/mcp.py:21) формирует JSON-документ с секцией `mcpServers` и делегирует подклассам выбор пути и сборку записи сервера через хуки `_mcp_file_path()` и `_build_record()`. Пять per-environment билдеров лежат в файлах `mcp.py` каталогов zoocode, openhands, claude_agent, cline и codex; билдер Codex наследуется напрямую от `MCPBuilder`, так как пишет TOML и дополняет существующий документ, а не создаёт его заново. Базовый фасад хранит класс билдера MCP в [`_mcp_builder_class`](src/application/build/facades/base/config_builder_facade.py:17) и вызывает его в [`build()`](src/application/build/facades/base/config_builder_facade.py:70) после сборки скилов.

Агрегат [`RepositorySet`](src/application/repository_set.py:12) объединяет репозитории ролей, правил, ignore-записей, скилов и MCP-конфигурации и предоставляет [`get_mcp_config()`](src/application/repository_set.py:42).

- инициализация исходной конфигурации из шаблонов
- контракты чтения ролей, правил, ignore-записей, скилов и MCP-конфигурации, в том числе [`SkillsRepository`](src/application/contracts/repositories/configs/skills.py:6) и [`MCPConfigRepository`](src/application/contracts/repositories/configs/mcp.py:6)
- контракты чтения шаблонов

src/infrastructure - инфраструктура

- чтение ролей из YAML
- чтение правил из Markdown
- чтение ignore-записей из текста
- чтение скилов из Markdown, включая frontmatter, в [`MarkdownSkillsRepository`](src/infrastructure/repositories/configs/skills.py:8)
- чтение MCP-серверов из JSON в [`JsonMCPConfigRepository`](src/infrastructure/repositories/configs/mcp.py:8)
- чтение шаблонов пакета
- настройки окружения

Для разбора и записи TOML в билдере MCP-конфигурации Codex используется библиотека `tomlkit`.

Утилиты скилов: [`parse_markdown_frontmatter()`](src/utils/markdown/frontmatter.py:21) разбирает frontmatter и тело документа, [`write_skill_files()`](src/utils/filesystem/skills.py:8) записывает каталоги `<name>/SKILL.md`, [`replace_skill_files()`](src/utils/filesystem/skills.py:16) пересоздаёт целевой каталог перед записью и ничего не делает при пустом наборе скилов.

src/cli - консольные команды init-uni-ai и build-uni-ai

src/templates - универсальные шаблоны конфигурации

3. Правила зависимостей

- модели данных не зависят от других слоёв
- прикладной слой зависит от моделей данных и контрактов, но не от инфраструктуры
- инфраструктура реализует контракты прикладного слоя
- команды связывают прикладную логику с реализациями репозиториев
