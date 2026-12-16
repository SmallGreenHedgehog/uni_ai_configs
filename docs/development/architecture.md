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
| шаблон конфигурации | относительный путь и содержимое |

Свойство [`role_body`](src/entities/role.py:16) роли объединяет определение роли, условия применения и инструкции в одно тело. Скил задан моделью [`Skill`](src/entities/skill.py:4).

src/application - прикладная логика

Сборка конфигурации собрана в каталоге [`src/application/build`](src/application/build/__init__.py):

| Каталог | Назначение |
|---|---|
| [`build/facades`](src/application/build/facades/base/config_builder_facade.py:10) | базовый фасад оркестрирует build() и проверяет обязательные атрибуты; [`create_builder_facade()`](src/application/build/facades/facade_factory.py:8) создаёт фасад по имени; пять тонких фасадов: Zoo Code, OpenHands, Claude Agent, Cline, Codex |
| [`build/builders/base`](src/application/build/builders/base/roles.py:7) | контракты билдеров ролей, правил, ignore-записей и скилов, а также их Null-варианты |
| [`build/builders`](src/application/build/builders/zoocode/roles.py:6) | per-environment билдеры по каталогам zoocode, openhands, claude_agent, cline, codex; в каждом каталоге файлы roles.py, rules.py, ignore.py и skills.py, реализующие только build() |

Контракт билдера скилов задан в [`SkillsBuilder`](src/application/build/builders/base/skills.py:7) вместе с [`NullSkillsBuilder`](src/application/build/builders/base/skills.py:15); per-environment билдеры скилов лежат в [`zoocode/skills.py`](src/application/build/builders/zoocode/skills.py:6) и аналогичных файлах остальных каталогов. Базовый фасад хранит класс билдера скилов в [`_skills_builder_class`](src/application/build/facades/base/config_builder_facade.py:15), а каждый из пяти фасадов задаёт его значение.

Агрегат [`RepositorySet`](src/application/repository_set.py:12) объединяет репозитории ролей, правил, ignore-записей и скилов и предоставляет [`get_skills()`](src/application/repository_set.py:36).

- инициализация исходной конфигурации из шаблонов
- контракты чтения ролей, правил, ignore-записей и скилов, в том числе [`SkillsRepository`](src/application/contracts/repositories/configs/skills.py:6)
- контракты чтения шаблонов

src/infrastructure - инфраструктура

- чтение ролей из YAML
- чтение правил из Markdown
- чтение ignore-записей из текста
- чтение скилов из Markdown, включая frontmatter, в [`MarkdownSkillsRepository`](src/infrastructure/repositories/configs/skills.py:8)
- чтение шаблонов пакета
- настройки окружения

Утилиты скилов: [`parse_markdown_frontmatter()`](src/utils/markdown/frontmatter.py:21) разбирает frontmatter и тело документа, [`write_skill_files()`](src/utils/filesystem/skills.py:8) записывает каталоги `<name>/SKILL.md`, [`replace_skill_files()`](src/utils/filesystem/skills.py:16) пересоздаёт целевой каталог перед записью и ничего не делает при пустом наборе скилов.

src/cli - консольные команды init-uni-ai и build-uni-ai

src/templates - универсальные шаблоны конфигурации

3. Правила зависимостей

- модели данных не зависят от других слоёв
- прикладной слой зависит от моделей данных и контрактов, но не от инфраструктуры
- инфраструктура реализует контракты прикладного слоя
- команды связывают прикладную логику с реализациями репозиториев
