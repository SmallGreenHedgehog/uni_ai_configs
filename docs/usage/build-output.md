1. Общие сведения

Команда [`build-uni-ai`](pyproject.toml:29) создаёт нативные файлы в корне проекта. Набор файлов зависит от выбранного сборщика.

2. Zoo Code

Создаваемые файлы:

- [`.roomodes`](src/application/build/builders/zoocode/roles.py:29) - список режимов customModes
- [`.roo/skills/`](src/application/build/builders/zoocode/skills.py:8) - скилы
- [`.roo/rules/`](src/application/build/builders/zoocode/rules.py:10) - файлы правил
- [`.rooignore`](src/application/build/builders/zoocode/ignore.py:8) - ignore-шаблоны
- [`.roo/mcp.json`](src/application/build/builders/zoocode/mcp.py:20) - MCP-серверы

Каталог `.roo/rules` пересоздаётся заново и содержит только файлы правил из исходной конфигурации. Каталог `.roo/skills` пересоздаётся заново и содержит по подкаталогу `.roo/skills/<name>/` с файлом `SKILL.md` на каждый скил; при отсутствии исходных скилов каталог не создаётся.

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.roomodes`](src/application/build/builders/zoocode/roles.py:29) |
| скилы | [`.roo/skills/`](src/application/build/builders/zoocode/skills.py:8) |
| правила | [`.roo/rules/`](src/application/build/builders/zoocode/rules.py:10) |
| ignore-записи | [`.rooignore`](src/application/build/builders/zoocode/ignore.py:8) |
| MCP-серверы | [`.roo/mcp.json`](src/application/build/builders/zoocode/mcp.py:20) |

Каждая роль превращается в запись режима с полями `slug`, `name`, `description`, `roleDefinition`, `whenToUse`, `customInstructions`, `groups` и `source`.

3. Codex

Создаваемые файлы:

- [`AGENTS.md`](src/application/build/builders/codex/rules.py:9) - правила, объединённые в один файл
- [`.codex/config.toml`](src/application/build/builders/codex/roles.py:22) - секции агентов `agents.<slug>` и MCP-серверы `mcp_servers.<имя>`
- [`.agents/skills/`](src/application/build/builders/codex/skills.py:8) - скилы
- [`.codexignore`](src/application/build/builders/codex/ignore.py:8) - ignore-шаблоны

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.codex/config.toml`](src/application/build/builders/codex/roles.py:22) |
| скилы | [`.agents/skills/`](src/application/build/builders/codex/skills.py:8) |
| правила | [`AGENTS.md`](src/application/build/builders/codex/rules.py:9) |
| ignore-записи | [`.codexignore`](src/application/build/builders/codex/ignore.py:8) |
| MCP-серверы | [`.codex/config.toml`](src/application/build/builders/codex/mcp.py:12) |

Правила объединяются в [`AGENTS.md`](src/application/build/builders/codex/rules.py:9) пустой строкой, в алфавитном порядке имён файлов. Для каждой роли создаётся секция `agents.<slug>` с полями `description` и `prompt`. Поле `prompt` объединяет определение роли, условия применения и инструкции, разделённые пустыми строками.

Каталог `.agents/skills` пересоздаётся заново и содержит по подкаталогу `.agents/skills/<name>/` с файлом `SKILL.md` на каждый скил; при отсутствии исходных скилов каталог не создаётся.

4. Claude Agent

Создаваемые файлы:

- [`.claude/agents/`](src/application/build/builders/claude_agent/roles.py:15) - по одному файлу на роль
- [`.claude/skills/`](src/application/build/builders/claude_agent/skills.py:8) - скилы
- [`.claude/rules/`](src/application/build/builders/claude_agent/rules.py:8) - файлы правил
- [`.claudeignore`](src/application/build/builders/claude_agent/ignore.py:8) - ignore-шаблоны
- [`.mcp.json`](src/application/build/builders/claude_agent/mcp.py:17) - MCP-серверы

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.claude/agents/`](src/application/build/builders/claude_agent/roles.py:15) |
| скилы | [`.claude/skills/`](src/application/build/builders/claude_agent/skills.py:8) |
| правила | [`.claude/rules/`](src/application/build/builders/claude_agent/rules.py:8) |
| ignore-записи | [`.claudeignore`](src/application/build/builders/claude_agent/ignore.py:8) |
| MCP-серверы | [`.mcp.json`](src/application/build/builders/claude_agent/mcp.py:17) |

Для каждой роли создаётся отдельный Markdown-файл с именем `{index}-{slug}.md`, где `index` - номер роли в [`roles.yaml`](config/agents/roles.yaml) начиная с 1, дополненный нулём до двух знаков. Метаданное `name` совпадает с именем файла без расширения, поэтому список агентов в Claude Agent отображается в порядке ролей из [`roles.yaml`](config/agents/roles.yaml). Файл содержит метаданные `name` и `description`, а также тело, объединяющее определение роли, условия применения и инструкции, разделённые пустыми строками. Каталог `.claude/rules` пересоздаётся заново и содержит только файлы правил из исходной конфигурации. Каталог `.claude/skills` пересоздаётся заново и содержит по подкаталогу `.claude/skills/<name>/` с файлом `SKILL.md` на каждый скил; при отсутствии исходных скилов каталог не создаётся.

5. Cline

Создаваемые файлы:

- [`.cline/skills/`](src/application/build/builders/cline/roles.py:17) - по одному навыку на роль, в каталоге `{index}-{slug}/` файл `SKILL.md`
- [`.cline/skills/`](src/application/build/builders/cline/skills.py:8) - скилы, по подкаталогу `<name>/` с файлом `SKILL.md` на скил
- [`.cline/rules/`](src/application/build/builders/cline/rules.py:8) - файлы правил
- [`.clineignore`](src/application/build/builders/cline/ignore.py:8) - ignore-шаблоны
- [`.cline/mcp_settings.json`](src/application/build/builders/cline/mcp.py:20) - MCP-серверы

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.cline/skills/`](src/application/build/builders/cline/roles.py:17) |
| скилы | [`.cline/skills/`](src/application/build/builders/cline/skills.py:8) |
| правила | [`.cline/rules/`](src/application/build/builders/cline/rules.py:8) |
| ignore-записи | [`.clineignore`](src/application/build/builders/cline/ignore.py:8) |
| MCP-серверы | [`.cline/mcp_settings.json`](src/application/build/builders/cline/mcp.py:20) |

Для каждой роли создаётся отдельный навык: каталог `.cline/skills/{index}-{slug}/` с файлом `SKILL.md`, где `index` - номер роли в [`roles.yaml`](config/agents/roles.yaml) начиная с 1, дополненный нулём до двух знаков. Файл содержит YAML frontmatter с полями `name` и `description`: `name` совпадает с именем каталога, поэтому Cline показывает навыки в порядке ролей из [`roles.yaml`](config/agents/roles.yaml); `description` заключается в кавычки только когда это необходимо для корректного YAML. Cline документирует для навыка только эти два поля - `name` обязан совпадать с именем каталога и записываться в kebab-case, `description` не должен превышать 1024 символа; остальные поля спецификации Agent Skills (`license`, `compatibility`, `metadata`, `allowed-tools`) Cline не документирует, поэтому сборщик их не пишет. Тело файла объединяет определение роли, условия применения и пользовательские инструкции, разделённые пустыми строками. Каталог `.cline/rules` пересоздаётся заново и содержит только файлы правил из исходной конфигурации с сохранением имён и содержимого. Каждый непустой ignore-шаблон записывается в [`.clineignore`](src/application/build/builders/cline/ignore.py:8) отдельной строкой.

Каталог `.cline/skills` общий для навыков ролей и скилов: его пересоздаёт сборщик ролей, затем рядом с каталогами `{index}-{slug}/` записываются подкаталоги скилов `<name>/` с файлом `SKILL.md` без повторного пересоздания каталога. При отсутствии исходных скилов в `.cline/skills` остаются только навыки ролей.

6. OpenHands

Создаваемые файлы:

- [`.openhands/agents/`](src/application/build/builders/openhands/roles.py:25) - субагенты, по одному Markdown-файлу на роль
- [`.agents/skills/`](src/application/build/builders/openhands/skills.py:8) - скилы
- [`AGENTS.md`](src/application/build/builders/openhands/rules.py:9) - правила, объединённые в один файл
- [`.openhands/hooks.json`](src/application/build/builders/openhands/ignore.py:41) - hook, запрещающий операции с ignore-путями
- [`.openhands/mcp.json`](src/application/build/builders/openhands/mcp.py:18) - MCP-серверы

| Элемент конфигурации | Файл результата |
|---|---|
| роли | [`.openhands/agents/`](src/application/build/builders/openhands/roles.py:25) |
| скилы | [`.agents/skills/`](src/application/build/builders/openhands/skills.py:8) |
| правила | [`AGENTS.md`](src/application/build/builders/openhands/rules.py:9) |
| ignore-записи | [`.openhands/hooks.json`](src/application/build/builders/openhands/ignore.py:41) |
| MCP-серверы | [`.openhands/mcp.json`](src/application/build/builders/openhands/mcp.py:18) |

Для каждой роли создаётся отдельный Markdown-файл с именем `{slug}.md` и YAML frontmatter с полями `name`, `description` и `tools`. Поле `tools` перечисляет внутренние имена инструментов OpenHands - `terminal`, `file_editor` и `task_tracker` - и одинаково для всех ролей: без него SDK оставляет субагенту только `think` и `finish`. Группы роли в это поле не попадают. Тело файла становится системным промптом субагента и объединяет определение роли, условия применения и пользовательские инструкции, разделённые пустыми строками.

Правила объединяются в [`AGENTS.md`](src/application/build/builders/openhands/rules.py:9) пустой строкой, в алфавитном порядке имён файлов. OpenHands читает этот файл как постоянно действующие инструкции репозитория.

Каталог `.agents/skills` пересоздаётся заново и содержит по подкаталогу `.agents/skills/<name>/` с файлом `SKILL.md` на каждый скил; при отсутствии исходных скилов каталог не создаётся. Путь `.agents/skills` общий с Codex.

Ignore-записи попадают в [`.openhands/hooks.json`](src/application/build/builders/openhands/ignore.py:41): файл содержит hook `pre_tool_use`, который запрещает операции с игнорируемыми путями.

7. Общие правила

Сгенерированные файлы не редактируются вручную и исключены из Git.
