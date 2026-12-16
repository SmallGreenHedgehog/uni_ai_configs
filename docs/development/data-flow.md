1. Поток данных

- init-uni-ai: шаблоны пакета -> исходная конфигурация config/agents
- build-uni-ai: исходная конфигурация config/agents -> нативные файлы инструмента

2. Инициализация

Команда init-uni-ai читает шаблоны пакета из src/templates и создаёт файлы в каталоге config/agents. Существующие файлы не перезаписываются.

3. Сборка

Команда build-uni-ai читает роли, правила, ignore-записи и скилы из config/agents и создаёт нативные файлы выбранного инструмента.

```mermaid
flowchart LR
    A["config/agents/skills (Markdown-файлы)"] --> B[MarkdownSkillsRepository]
    B --> C[RepositorySet.get_skills]
    C --> D[BaseConfigBuilderFacade]
    D --> E[SkillsBuilder среды]
    E --> F["целевой каталог скилов: каталог name с файлом SKILL.md"]
```

4. Поток скилов

1. Команда [`build-uni-ai`](src/cli/commands/build.py:26) передаёт репозиторий [`MarkdownSkillsRepository`](src/infrastructure/repositories/configs/skills.py:8) в [`RepositorySet`](src/application/repository_set.py:12)
2. Репозиторий читает файлы `config/agents/skills/*.md` в алфавитном порядке имён, разбирает frontmatter через [`parse_markdown_frontmatter()`](src/utils/markdown/frontmatter.py:21) и проверяет совпадение поля `name` с именем файла
3. Фасад в шаге [`build()`](src/application/build/facades/base/config_builder_facade.py:53) получает скилы через [`get_skills()`](src/application/repository_set.py:36) и передаёт их билдеру среды
4. Билдер среды вызывает [`replace_skill_files()`](src/utils/filesystem/skills.py:16): при непустом наборе каталог скилов пересоздаётся, затем [`write_skill_files()`](src/utils/filesystem/skills.py:8) пишет подкаталог `<name>/SKILL.md` на каждый скил

При пустом наборе скилов шаг 4 ничего не записывает и целевые каталоги не создаются. Исключение - Cline: каталог `.cline/skills` пересоздаёт сборщик ролей, а билдер скилов только дописывает в него подкаталоги скилов.
