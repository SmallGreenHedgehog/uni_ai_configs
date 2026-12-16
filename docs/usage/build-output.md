1. Общие сведения

Команда [`build-uni-ai`](pyproject.toml:29) создаёт нативные файлы в корне проекта. Набор файлов зависит от выбранного сборщика.

2. Zoo Code

Создаваемые файлы:

- [`.roomodes`](src/application/build/builders/zoocode/roles.py:29) - список режимов customModes
- [`.roo/rules/`](src/application/build/builders/zoocode/rules.py:10) - файлы правил
- [`.rooignore`](src/application/build/builders/zoocode/ignore.py:8) - ignore-шаблоны

Каталог `.roo/rules` пересоздаётся заново и содержит только файлы правил из исходной конфигурации.

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.roomodes`](src/application/build/builders/zoocode/roles.py:29) |
| правила | [`.roo/rules/`](src/application/build/builders/zoocode/rules.py:10) |
| ignore-записи | [`.rooignore`](src/application/build/builders/zoocode/ignore.py:8) |

Каждая роль превращается в запись режима с полями `slug`, `name`, `description`, `roleDefinition`, `whenToUse`, `customInstructions`, `groups` и `source`.

3. Codex

Создаваемые файлы:

- [`AGENTS.md`](src/application/build/builders/codex/rules.py:9) - правила, объединённые в один файл
- [`.codex/config.toml`](src/application/build/builders/codex/roles.py:22) - секции агентов `agents.<slug>`
- [`.codexignore`](src/application/build/builders/codex/ignore.py:8) - ignore-шаблоны

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.codex/config.toml`](src/application/build/builders/codex/roles.py:22) |
| правила | [`AGENTS.md`](src/application/build/builders/codex/rules.py:9) |
| ignore-записи | [`.codexignore`](src/application/build/builders/codex/ignore.py:8) |

Правила объединяются в [`AGENTS.md`](src/application/build/builders/codex/rules.py:9) пустой строкой, в алфавитном порядке имён файлов. Для каждой роли создаётся секция `agents.<slug>` с полями `description` и `prompt`. Поле `prompt` объединяет определение роли, условия применения и инструкции, разделённые пустыми строками.

4. Claude Agent

Создаваемые файлы:

- [`.claude/agents/`](src/application/build/builders/claude_agent/roles.py:15) - по одному файлу на роль
- [`.claude/rules/`](src/application/build/builders/claude_agent/rules.py:8) - файлы правил
- [`.claudeignore`](src/application/build/builders/claude_agent/ignore.py:8) - ignore-шаблоны

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.claude/agents/`](src/application/build/builders/claude_agent/roles.py:15) |
| правила | [`.claude/rules/`](src/application/build/builders/claude_agent/rules.py:8) |
| ignore-записи | [`.claudeignore`](src/application/build/builders/claude_agent/ignore.py:8) |

Для каждой роли создаётся отдельный Markdown-файл с именем `{index}-{slug}.md`, где `index` - номер роли в [`roles.yaml`](config/agents/roles.yaml) начиная с 1, дополненный нулём до двух знаков. Метаданное `name` совпадает с именем файла без расширения, поэтому список агентов в Claude Agent отображается в порядке ролей из [`roles.yaml`](config/agents/roles.yaml). Файл содержит метаданные `name` и `description`, а также тело, объединяющее определение роли, условия применения и инструкции, разделённые пустыми строками. Каталог `.claude/rules` пересоздаётся заново и содержит только файлы правил из исходной конфигурации.

5. Cline

Создаваемые файлы:

- [`.cline/skills/`](src/application/build/builders/cline/roles.py:17) - по одному навыку на роль, в каталоге `{index}-{slug}/` файл `SKILL.md`
- [`.cline/rules/`](src/application/build/builders/cline/rules.py:8) - файлы правил
- [`.clineignore`](src/application/build/builders/cline/ignore.py:8) - ignore-шаблоны

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.cline/skills/`](src/application/build/builders/cline/roles.py:17) |
| правила | [`.cline/rules/`](src/application/build/builders/cline/rules.py:8) |
| ignore-записи | [`.clineignore`](src/application/build/builders/cline/ignore.py:8) |

Для каждой роли создаётся отдельный навык: каталог `.cline/skills/{index}-{slug}/` с файлом `SKILL.md`, где `index` - номер роли в [`roles.yaml`](config/agents/roles.yaml) начиная с 1, дополненный нулём до двух знаков. Файл содержит YAML frontmatter с полями `name` и `description`: `name` совпадает с именем каталога, поэтому Cline показывает навыки в порядке ролей из [`roles.yaml`](config/agents/roles.yaml); `description` заключается в кавычки только когда это необходимо для корректного YAML. Cline документирует для навыка только эти два поля - `name` обязан совпадать с именем каталога и записываться в kebab-case, `description` не должен превышать 1024 символа; остальные поля спецификации Agent Skills (`license`, `compatibility`, `metadata`, `allowed-tools`) Cline не документирует, поэтому сборщик их не пишет. Тело файла объединяет определение роли, условия применения и пользовательские инструкции, разделённые пустыми строками. Каталог `.cline/rules` пересоздаётся заново и содержит только файлы правил из исходной конфигурации с сохранением имён и содержимого. Каждый непустой ignore-шаблон записывается в [`.clineignore`](src/application/build/builders/cline/ignore.py:8) отдельной строкой.

6. OpenHands

Создаваемые файлы:

- [`.openhands/agents/`](src/application/build/builders/openhands/roles.py:25) - субагенты, по одному Markdown-файлу на роль
- [`AGENTS.md`](src/application/build/builders/openhands/rules.py:9) - правила, объединённые в один файл
- [`.openhands/hooks.json`](src/application/build/builders/openhands/ignore.py:41) - hook, запрещающий операции с ignore-путями

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.openhands/agents/`](src/application/build/builders/openhands/roles.py:25) |
| правила | [`AGENTS.md`](src/application/build/builders/openhands/rules.py:9) |
| ignore-записи | [`.openhands/hooks.json`](src/application/build/builders/openhands/ignore.py:41) |

Для каждой роли создаётся отдельный Markdown-файл с именем `{slug}.md` и YAML frontmatter с полями `name`, `description` и `tools`. Поле `tools` перечисляет внутренние имена инструментов OpenHands - `terminal`, `file_editor` и `task_tracker` - и одинаково для всех ролей: без него SDK оставляет субагенту только `think` и `finish`. Группы роли в это поле не попадают. Тело файла становится системным промптом субагента и объединяет определение роли, условия применения и пользовательские инструкции, разделённые пустыми строками.

Правила объединяются в [`AGENTS.md`](src/application/build/builders/openhands/rules.py:9) пустой строкой, в алфавитном порядке имён файлов. OpenHands читает этот файл как постоянно действующие инструкции репозитория.

Ignore-записи попадают в [`.openhands/hooks.json`](src/application/build/builders/openhands/ignore.py:41): файл содержит hook `pre_tool_use`, который запрещает операции с игнорируемыми путями.

7. Общие правила

Сгенерированные файлы не редактируются вручную и исключены из Git.
