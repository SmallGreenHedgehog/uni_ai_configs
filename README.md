<h1>uni_ai_configs</h1>

Готовые бинарники публикуются на [странице релизов](https://github.com/SmallGreenHedgehog/uni_ai_configs/releases).

1. Назначение

Пакет готовит конфигурации окружения для AI-агентов из единого источника истины: ролей, правил, ignore-записей и скилов.

2. Состав

- [`src/templates/`](src/templates) - универсальные шаблоны конфигов агентов
- [`config/agents/`](config/agents) - рабочая конфигурация целевого проекта (роли, правила, ignore, скилы); создаётся командой init из шаблонов и донастраивается под проект
- [`src/cli/`](src/cli) - консольные команды
- [`src/entities/`](src/entities) - модели ролей, правил, ignore-записей и скилов
- [`src/application/`](src/application) - сборщики конфигураций и инициализация конфигураций из шаблонов
- [`src/infrastructure/`](src/infrastructure) - чтение исходных данных и шаблонов, настройки окружения
- [`docs/`](docs) - документация проекта

3. Требования

- Python 3.12
- pip

4. Quick start

4.1. Установка пакета

    python3 -m venv .venv
    source .venv/bin/activate
    pip install .

После установки становятся доступны консольные команды [`init-uni-ai`](pyproject.toml:30) и [`build-uni-ai`](pyproject.toml:29).

4.2. Установка из ветки develop

    pip install "git+https://github.com/SmallGreenHedgehog/uni_ai_configs.git@develop"

Для editable-установки:

    pip install -e "git+https://github.com/SmallGreenHedgehog/uni_ai_configs.git@develop"

4.3. Разработка пакета

При работе с репозиторием самого пакета выполняется установка или переустановка пакета:

    pip install -e ".[dev]"

После изменения конфигов пакета в [`config/agents`](config/agents) выполняется сборка под выбранную среду:

    build-uni-ai

4.4. Настройка окружения

    cp .env.example .env

В файле `.env` задаются:
- [`UNI_AGENTS_PATH`](src/infrastructure/settings.py:18) - путь к каталогу с исходными конфигами (по умолчанию [`config/agents`](config/agents))
- [`UNI_BUILDER`](src/infrastructure/settings.py:23) - сборщик: Codex, ZooCode, ClaudeAgent, Cline или OpenHands (по умолчанию ZooCode)
- [`UNI_ROLE_SPECIFIC_RULES_MERGE_MODE`](src/infrastructure/settings.py:26) - режим обработки правил уровня роли: Merge или Skip (по умолчанию Merge)

Через [`UNI_AGENTS_PATH`](src/infrastructure/settings.py:18) можно указать другой каталог, если стандартный [`config/agents`](config/agents) не подходит. Путь может быть относительным (разрешается от корня проекта, где выполняется команда) или абсолютным.

4.5. Инициализация конфигов агентов

    init-uni-ai

Команда выполняется из корня целевого проекта, создаёт каталог из [`UNI_AGENTS_PATH`](src/infrastructure/settings.py:18) и копирует в него шаблоны из пакета: роли ([`roles.yaml`](src/templates/roles.yaml)), правила ([`rules/`](src/templates/rules)) и ignore-шаблоны ([`ignore`](src/templates/ignore)). Создаются файлы [`roles.yaml`](src/templates/roles.yaml), [`ignore`](src/templates/ignore), [`rules/architecture.md`](src/templates/rules/architecture.md), [`rules/branches.md`](src/templates/rules/branches.md), [`rules/code-style.md`](src/templates/rules/code-style.md) и [`rules/commits.md`](src/templates/rules/commits.md). Файл [`rules/architecture.md`](src/templates/rules/architecture.md) создаётся как заглушка и предназначен для описания архитектуры проекта. Существующие файлы не перезаписываются; команда выводит списки созданных и пропущенных файлов.

Скилы команда не создаёт: каталог [`skills/`](config/agents/skills) пользователь наполняет сам, по одному Markdown-файлу на скил (см. [docs/configuration/skills.md](docs/configuration/skills.md)).

После инициализации файлы можно донастроить под проект.

4.6. Сборка конфигураций

    build-uni-ai

Пример вызова с выбором сборщика без изменения `.env`:

    UNI_BUILDER=ClaudeAgent build-uni-ai

Команда выполняется из корня целевого проекта и собирает конфигурацию для сборщика, заданного в [`UNI_BUILDER`](src/infrastructure/settings.py:23): Codex, ZooCode, ClaudeAgent, Cline или OpenHands. По завершении команда выводит сообщение об успешной сборке с перечнем созданных файлов.

4.7. Сборка бинарника (Nuitka)

Для сборки нужен компилятор C (gcc или clang) и Nuitka:

    pip install -e ".[nuitka]"
    sh scripts/build_nuitka.sh

Целевая платформа задаётся переменной окружения `TARGET_PLATFORM` (`linux-x86_64` или `macos-arm64`). Если она не задана, платформа определяется автоматически по текущей системе. Имя выходного файла формируется по целевой платформе:

- `TARGET_PLATFORM=linux-x86_64` -> `dist/uni-ai-linux-x86_64.bin`
- `TARGET_PLATFORM=macos-arm64` -> `dist/uni-ai-macos-arm64.bin`

Имя можно переопределить переменной окружения `OUTPUT_FILENAME`:

    OUTPUT_FILENAME=uni-ai-custom.bin TARGET_PLATFORM=linux-x86_64 sh scripts/build_nuitka.sh

Для Linux скрипт задаёт `CFLAGS="-march=x86-64 -mtune=generic"` и `CXXFLAGS="-march=x86-64 -mtune=generic"`, поэтому бинарник работает на старых процессорах без AVX2 и без ошибки `CPU ISA level is lower than required`. Для macOS бинарник подписывается ad-hoc (`--macos-sign-identity=-`) и с него снимаются extended attributes (`xattr -c`).

Бинарник содержит обе команды:

    ./dist/uni-ai-linux-x86_64.bin init
    ./dist/uni-ai-linux-x86_64.bin build

Подкоманды повторяют поведение [`init-uni-ai`](pyproject.toml:30) и [`build-uni-ai`](pyproject.toml:29).

4.8. Бинарники релиза

На [странице релизов](https://github.com/SmallGreenHedgehog/uni_ai_configs/releases) публикуются два артефакта:

- `uni-ai-linux-x86_64.bin` — универсальный бинарник для Linux x86_64 (Debian, Ubuntu и др.), собранный на базе glibc 2.28 и базового x86-64 без `x86-64-v3`.
- `uni-ai-macos-arm64.bin` — нативный бинарник для macOS Apple Silicon (M-серия).

5. Результат сборки

- Zoo Code: [`.roomodes`](src/application/build/builders/zoocode/roles.py:29), [`.roo/skills/`](src/application/build/builders/zoocode/skills.py:8), [`.roo/rules/`](src/application/build/builders/zoocode/rules.py:10), [`.rooignore`](src/application/build/builders/zoocode/ignore.py:8)
- Codex: [`AGENTS.md`](src/application/build/builders/codex/rules.py:9), [`.codex/config.toml`](src/application/build/builders/codex/roles.py:22), [`.agents/skills/`](src/application/build/builders/codex/skills.py:8), [`.codexignore`](src/application/build/builders/codex/ignore.py:8)
- Claude Agent: [`.claude/agents/`](src/application/build/builders/claude_agent/roles.py:10), [`.claude/skills/`](src/application/build/builders/claude_agent/skills.py:8), [`.claude/rules/`](src/application/build/builders/claude_agent/rules.py:8), [`.claudeignore`](src/application/build/builders/claude_agent/ignore.py:8)
- Cline: [`.cline/skills/`](src/application/build/builders/cline/roles.py:10), [`.cline/rules/`](src/application/build/builders/cline/rules.py:8), [`.clineignore`](src/application/build/builders/cline/ignore.py:8)
- OpenHands: [`.openhands/agents/`](src/application/build/builders/openhands/roles.py:11), [`.agents/skills/`](src/application/build/builders/openhands/skills.py:8), [`AGENTS.md`](src/application/build/builders/openhands/rules.py:9), [`.openhands/hooks.json`](src/application/build/builders/openhands/ignore.py:39)

Скилы собираются в каталог на выбранную среду: `.roo/skills/` для Zoo Code, `.claude/skills/` для Claude Agent, `.cline/skills/` для Cline и `.agents/skills/` для Codex и OpenHands - по подкаталогу `<name>/SKILL.md` на каждый скил. Для Cline скилы лежат рядом с навыками ролей в общем каталоге `.cline/skills/`.

Сгенерированные файлы исключены из Git и не редактируются вручную.

6. Проверка

    pytest

Тесты размещены в `tests/unit`, `tests/integration` и `tests/acceptance`. Приёмочные сценарии (pytest-bdd) находятся в `tests/acceptance/features`, в том числе сценарии сборки скилов `tests/acceptance/features/cli/build/{env}/skills.feature`.
