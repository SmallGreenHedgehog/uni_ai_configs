1. Назначение

Скилы - это Markdown-документы, которые описывают повторяемые сценарии работы агента. Пользователь хранит их в исходной конфигурации рядом с ролями, правилами и ignore-записями, а команда [`build-uni-ai`](pyproject.toml:29) раскладывает их в нативные каталоги выбранного инструмента.

2. Исходная конфигурация

Скилы лежат в каталоге [`config/agents/skills/`](config/agents/skills): один скил - один файл `<name>.md`. Каталог не входит в шаблоны инициализации, поэтому пользователь создаёт и наполняет его вручную.

В обработку попадают только файлы с расширением `.md` в корне каталога; вложенные каталоги и файлы с другим расширением не учитываются.

| Часть файла | Назначение |
|---|---|
| frontmatter `name` | имя скила, совпадает с именем файла без расширения |
| frontmatter `description` | краткое описание скила |
| тело | инструкции скила в Markdown |

3. Пример файла

[`config/agents/skills/run-tests.md`](config/agents/skills/run-tests.md):

```markdown
---
name: run-tests
description: Runs the full pytest test suite locally on explicit request
---

Run the full test suite only on explicit user request.
```

4. Правила обработки

- файлы читаются в алфавитном порядке имён
- frontmatter отделяется строками `---` и разбирается как YAML, остальная часть файла становится телом скила
- значение `description` заключается в кавычки в целевом файле только тогда, когда это необходимо для корректного YAML
- тело переносится в целевой файл без изменений и завершается переводом строки

5. Валидация

Перед сборкой проверяется согласованность поля `name` с именем файла: значение из frontmatter обязано совпадать с именем файла без расширения. При расхождении сборка останавливается с ошибкой валидации `Skill name '<значение>' does not match file '<имя файла>'`; проверка выполняется при чтении исходной конфигурации в [`MarkdownSkillsRepository`](src/infrastructure/repositories/configs/skills.py:8).

Если поле `description` в файле отсутствует, скил собирается с пустым описанием.

Имя каталога скила равно значению `name` из frontmatter: сборщик создаёт подкаталог `<name>/SKILL.md` без преобразования имени ([`write_skill_files`](src/utils/filesystem/skills.py:10)). Требование Agent Skills к записи `name` в kebab-case относится к значению поля в frontmatter исходного файла, а не к преобразованию при сборке. Упоминание kebab-case для Cline в [build-output.md](../usage/build-output.md) описывает только навыки ролей - каталоги `{index}-{slug}`.

6. Отсутствие скилов

Если каталога [`config/agents/skills/`](config/agents/skills) нет или в нём нет файлов `.md`, набор скилов считается пустым. В этом случае целевые каталоги скилов не создаются и не очищаются.

Исключение - Cline: каталог `.cline/skills` общий для навыков ролей и скилов, поэтому он пересоздаётся при сборке ролей и при пустом наборе скилов содержит только навыки ролей.

7. Результат сборки

| Среда | Каталог скилов |
|---|---|
| Zoo Code | [`.roo/skills/`](src/application/build/builders/zoocode/skills.py:8) |
| Claude Agent | [`.claude/skills/`](src/application/build/builders/claude_agent/skills.py:8) |
| Cline | [`.cline/skills/`](src/application/build/builders/cline/skills.py:8) |
| Codex | [`.agents/skills/`](src/application/build/builders/codex/skills.py:8) |
| OpenHands | [`.agents/skills/`](src/application/build/builders/openhands/skills.py:8) |

Для каждого скила создаётся подкаталог `<name>/SKILL.md` с frontmatter `name` и `description` и телом исходного скила. Подробнее о путях - [build-output.md](../usage/build-output.md).

8. Связанные разделы

- [overview.md](overview.md) - структура исходной конфигурации
- [build-output.md](../usage/build-output.md) - результаты сборки
