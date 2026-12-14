1. Обзор архитектуры

Проект построен на разделении кода на слои. Зависимости направлены от внешних слоёв к внутренним.

2. Слои и их назначение

src/entities - модели данных

| Модель | Содержимое |
|---|---|
| роль | slug, name, description, roleDefinition, whenToUse, customInstructions, groups, source |
| правило | имя файла и содержимое |
| ignore-запись | шаблон |
| шаблон конфигурации | относительный путь и содержимое |

Свойство [`role_body`](src/entities/role.py:16) роли объединяет определение роли, условия применения и инструкции в одно тело.

src/application - прикладная логика

Сборка конфигурации собрана в каталоге [`src/application/build`](src/application/build/__init__.py):

| Каталог | Назначение |
|---|---|
| [`build/facades`](src/application/build/facades/base_config_builder_facade.py:10) | базовый фасад оркестрирует build() и проверяет обязательные атрибуты; [`create_builder_facade()`](src/application/build/facades/facade_factory.py:8) создаёт фасад по имени; пять тонких фасадов: Zoo Code, OpenHands, Claude Agent, Cline, Codex |
| [`build/builders/interfaces`](src/application/build/builders/interfaces/roles.py:7) | контракты билдеров ролей, правил и ignore-записей, а также их Null-варианты |
| [`build/builders`](src/application/build/builders/zoocode/roles.py:6) | per-environment билдеры по каталогам zoocode, openhands, claude_agent, cline, codex; в каждом каталоге файлы roles.py, rules.py и ignore.py, реализующие только build() |

Агрегат [`RepositorySet`](src/application/repository_set.py:6) объединяет репозитории ролей, правил и ignore-записей.

- инициализация исходной конфигурации из шаблонов
- контракты чтения ролей, правил и ignore-записей
- контракты чтения шаблонов

src/infrastructure - инфраструктура

- чтение ролей из YAML
- чтение правил из Markdown
- чтение ignore-записей из текста
- чтение шаблонов пакета
- настройки окружения

src/cli - консольные команды init-uni-ai и build-uni-ai

src/templates - универсальные шаблоны конфигурации

3. Правила зависимостей

- модели данных не зависят от других слоёв
- прикладной слой зависит от моделей данных и контрактов, но не от инфраструктуры
- инфраструктура реализует контракты прикладного слоя
- команды связывают прикладную логику с реализациями репозиториев
