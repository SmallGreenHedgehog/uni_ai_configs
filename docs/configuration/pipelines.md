1. Общие сведения

Пайплайны задают порядок работы агентов над задачей. Пайплайн описывается декларативно в YAML и лежит в каталоге config/agents/pipelines. Команда build-uni-ai проверяет пайплайны и превращает каждый из них в нативную инструкцию выбранного инструмента.

Формат основан на подмножестве [CNCF Serverless Workflow DSL 1.0.0](https://serverlessworkflow.io/). Полная спецификация не поддерживается: реализованы только задачи `call`, `switch`, `listen` и `fork`.

2. Расположение

- config/agents/pipelines - исходные пайплайны, по одному YAML-файлу на пайплайн
- src/templates/pipelines - стартовые шаблоны, которые копирует init-uni-ai

Имя файла не обязано совпадать с именем пайплайна, но совпадение упрощает навигацию. Команда init-uni-ai создаёт шаблоны `feature.yaml`, `bugfix.yaml` и `refactoring.yaml`.

3. Документ пайплайна

Каждый файл содержит два поля верхнего уровня:

```yaml
document:
  dsl: "1.0.0"
  namespace: uni-ai
  name: feature
  version: "0.1.0"
  summary: Feature development pipeline
do:
  - analyze:
      call: agent
      with:
        agent: acceptance-qa-analyst
        prompt: Write acceptance scenarios for the feature
      then: exit
```

| Поле | Назначение |
|---|---|
| document.dsl | версия DSL; поддерживается только `1.0.0` |
| document.namespace | пространство имён пайплайна |
| document.name | имя пайплайна; попадает в имя файла результата |
| document.version | версия пайплайна |
| document.summary | краткое описание; попадает в описание результата |
| do | непустой список шагов |

4. Шаги

Шаг задаётся отображением из одного элемента: ключ - имя шага, значение - задача с переходами. Имена шагов уникальны в пределах области видимости.

Переходы:

- `then` - имя следующего шага или `exit`
- `default` - ветка `switch` по умолчанию; имя шага или `exit`

Внутри `fork` каждый шаг ветки завершается переходом `exit`: ветка заканчивается на этом шаге.

5. Задачи

5.1. call

Передаёт шаг агенту из roles.yaml.

```yaml
  - analyze:
      call: agent
      with:
        agent: acceptance-qa-analyst
        prompt: Write acceptance scenarios for the feature
      then: bind
```

| Поле | Назначение |
|---|---|
| call | всегда `agent` |
| with.agent | slug роли из roles.yaml |
| with.prompt | необязательная инструкция агенту |
| then | следующий шаг |

5.2. switch

Выбирает ветку по условию. Условия проверяются сверху вниз.

```yaml
  - clarify:
      switch:
        - when: requirements_unclear
          then: ask_user
        - when: scenarios_ready
          then: plan_unit
      default: plan_unit
```

| Поле | Назначение |
|---|---|
| switch | непустой список условий `when` и переходов `then` |
| default | переход, если ни одно условие не выполнено |

5.3. listen

Останавливает пайплайн и ждёт одно сообщение указанного типа.

```yaml
  - ask_user:
      listen:
        to:
          one:
            with:
              type: human.reply
      then: bind
```

Поле `type` по умолчанию равно `human.reply`.

5.4. fork

Запускает несколько веток параллельно или на соревновательной основе.

```yaml
  - verify:
      fork:
        compete: false
        branches:
          - tests:
              do:
                - run_tests:
                    call: agent
                    with:
                      agent: ddd-developer
                      prompt: Run the full test suite
                    then: exit
          - quality:
              do:
                - run_quality:
                    call: agent
                    with:
                      agent: ddd-developer
                      prompt: Run ruff and pylint checks
                    then: exit
      then: decide_docs
```

| Поле | Назначение |
|---|---|
| fork.compete | `false` - ветки выполняются параллельно, `true` - на соревновательной основе |
| fork.branches | непустой список веток; ключ - имя ветки, значение - непустой список `do` |
| then | шаг после завершения всех веток |

6. Правила проверки

Пайплайны проверяются при чтении каталога config/agents/pipelines, до построения файлов. Pydantic проверяет документ и граф пайплайна: версию DSL, непустой список `do`, уникальность имён шагов в области видимости, известность переходов `then` и `default`, наличие `switch`, который выводит из цикла. Дополнительно проверяются ссылки на роли из roles.yaml. Команда build-uni-ai печатает ошибку с именем пайплайна и шага и завершается с кодом 1, если:

- версия DSL отличается от `1.0.0`
- список `do` пуст
- имя шага повторяется в одной области видимости
- переход `then` или `default` указывает на неизвестный шаг
- задача `call` ссылается на slug, которого нет в roles.yaml
- цикл не содержит `switch`, который выводит из цикла

Сообщение об ошибке содержит имя пайплайна и имя шага.

7. Результат сборки

Каждый пайплайн превращается в Markdown-инструкцию с заголовком, правилами выполнения, шагами и переходами. Расположение файлов:

| Сборщик | Каталог |
|---|---|
| Zoo Code | `.roo/commands/pipeline-<name>.md` |
| Codex | `.codex/prompts/pipeline-<name>.md` |
| Claude Agent | `.claude/commands/pipeline-<name>.md` |
| OpenHands | `.openhands/skills/pipeline-<name>.md` |

Каталог результата пересоздаётся заново, как и каталоги правил. Файлы Zoo Code и Claude Agent начинаются с YAML frontmatter с полем `description`; файл OpenHands - с frontmatter с полями `name` и `description`; файл Codex frontmatter не содержит.
