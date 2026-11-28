1. Общие сведения

Команда [`build-uni-ai`](pyproject.toml:29) создаёт нативные файлы в корне проекта. Набор файлов зависит от выбранного сборщика.

2. Zoo Code

Создаваемые файлы:

- [`.roomodes`](src/application/builders/zoocode_builder.py:18) - список режимов customModes
- [`.roo/rules/`](src/application/builders/zoocode_builder.py:46) - файлы правил
- [`.rooignore`](src/application/builders/zoocode_builder.py:53) - ignore-шаблоны
- [`.roo/commands/`](src/application/builders/zoocode_builder.py) - команды пайплайнов `pipeline-<name>.md`

Каталог `.roo/rules` пересоздаётся заново и содержит только файлы из исходной конфигурации. В каталоге `.roo/commands` сборщик заменяет только прежние файлы `pipeline-<name>.md`, остальные команды пользователя сохраняются.

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.roomodes`](src/application/builders/zoocode_builder.py:18) |
| правила | [`.roo/rules/`](src/application/builders/zoocode_builder.py:46) |
| ignore-записи | [`.rooignore`](src/application/builders/zoocode_builder.py:53) |
| пайплайны | [`.roo/commands/`](src/application/builders/zoocode_builder.py) |

Каждая роль превращается в запись режима с полями `slug`, `name`, `description`, `roleDefinition`, `whenToUse`, `customInstructions`, `groups` и `source`.

3. Codex

Создаваемые файлы:

- [`AGENTS.md`](src/application/builders/codex_builder.py:43) - правила, объединённые в один файл
- [`.codex/config.toml`](src/application/builders/codex_builder.py:18) - секции агентов `agents.<slug>`
- [`.codexignore`](src/application/builders/codex_builder.py:47) - ignore-шаблоны
- [`.codex/prompts/`](src/application/builders/codex_builder.py) - промпты пайплайнов `pipeline-<name>.md`

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.codex/config.toml`](src/application/builders/codex_builder.py:18) |
| правила | [`AGENTS.md`](src/application/builders/codex_builder.py:43) |
| ignore-записи | [`.codexignore`](src/application/builders/codex_builder.py:47) |
| пайплайны | [`.codex/prompts/`](src/application/builders/codex_builder.py) |

Правила объединяются в [`AGENTS.md`](src/application/builders/codex_builder.py:43) пустой строкой, в алфавитном порядке имён файлов. Для каждой роли создаётся секция `agents.<slug>` с полями `description` и `prompt`. Поле `prompt` объединяет определение роли, условия применения и инструкции, разделённые пустыми строками.

4. Claude Agent

Создаваемые файлы:

- [`.claude/agents/`](src/application/builders/claude_agent_builder.py:13) - по одному файлу на роль
- [`.claude/rules/`](src/application/builders/claude_agent_builder.py:39) - файлы правил
- [`.claudeignore`](src/application/builders/claude_agent_builder.py:45) - ignore-шаблоны
- [`.claude/commands/`](src/application/builders/claude_agent_builder.py) - команды пайплайнов `pipeline-<name>.md`

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.claude/agents/`](src/application/builders/claude_agent_builder.py:13) |
| правила | [`.claude/rules/`](src/application/builders/claude_agent_builder.py:39) |
| ignore-записи | [`.claudeignore`](src/application/builders/claude_agent_builder.py:45) |
| пайплайны | [`.claude/commands/`](src/application/builders/claude_agent_builder.py) |

Для каждой роли создаётся отдельный Markdown-файл с именем `{index}-{slug}.md`, где `index` - номер роли в [`roles.yaml`](config/agents/roles.yaml) начиная с 1, дополненный нулём до двух знаков. Метаданное `name` совпадает с именем файла без расширения, поэтому список агентов в Claude Agent отображается в порядке ролей из [`roles.yaml`](config/agents/roles.yaml). В командах пайплайнов поле `Agent` шага `call` содержит то же зарегистрированное имя с номером роли, например `01-acceptance-qa-analyst`, поэтому делегирование находит нужного субагента. Файл содержит метаданные `name` и `description`, а также тело, объединяющее определение роли, условия применения и инструкции, разделённые пустыми строками. Каталог `.claude/rules` пересоздаётся заново и содержит только файлы правил из исходной конфигурации.

5. OpenHands

Создаваемые файлы:

- [`.openhands/agents/`](src/application/builders/openhands_builder.py:16) - субагенты, по одному Markdown-файлу на роль
- [`AGENTS.md`](src/application/builders/openhands_builder.py:38) - правила, объединённые в один файл
- [`.openhands/hooks.json`](src/application/builders/openhands_builder.py:55) - hook, запрещающий операции с ignore-путями
- [`.openhands/skills/`](src/application/builders/openhands_builder.py) - навыки пайплайнов `pipeline-<name>.md`

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.openhands/agents/`](src/application/builders/openhands_builder.py:16) |
| правила | [`AGENTS.md`](src/application/builders/openhands_builder.py:38) |
| ignore-записи | [`.openhands/hooks.json`](src/application/builders/openhands_builder.py:55) |
| пайплайны | [`.openhands/skills/`](src/application/builders/openhands_builder.py) |

Для каждой роли создаётся отдельный Markdown-файл с именем `{slug}.md` и YAML frontmatter с полями `name`, `description` и `tools`. Поле `tools` перечисляет внутренние имена инструментов OpenHands - `terminal`, `file_editor` и `task_tracker` - и одинаково для всех ролей: без него SDK оставляет субагенту только `think` и `finish`. Группы роли в это поле не попадают. Тело файла становится системным промптом субагента и объединяет определение роли, условия применения и пользовательские инструкции, разделённые пустыми строками.

Правила объединяются в [`AGENTS.md`](src/application/builders/openhands_builder.py:38) пустой строкой, в алфавитном порядке имён файлов. OpenHands читает этот файл как постоянно действующие инструкции репозитория.

Ignore-записи попадают в [`.openhands/hooks.json`](src/application/builders/openhands_builder.py:55): файл содержит hook `pre_tool_use`, который запрещает операции с игнорируемыми путями.

6. Пайплайны

Каждый пайплайн из config/agents/pipelines превращается в Markdown-инструкцию с заголовком, правилами выполнения и шагами. Каталог результата не пересоздаётся: сборщик создаёт его при необходимости, удаляет только прежние файлы `pipeline-<name>.md` и записывает новые, поэтому остальные файлы пользователя в этом каталоге сохраняются. Правила и строка `Selection` шага `fork` описывают режим: `compete: false` требует дождаться всех веток, `compete: true` берёт первую завершившуюся ветку и останавливает остальные. Подробнее о формате - в разделе [pipelines.md](../configuration/pipelines.md).

7. Общие правила

Сгенерированные файлы не редактируются вручную и исключены из Git.
