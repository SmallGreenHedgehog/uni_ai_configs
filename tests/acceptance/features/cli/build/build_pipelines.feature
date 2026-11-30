Feature: Сборка пайплайнов агентов

  Команда build-uni-ai преобразует декларативные пайплайны из каталога
  конфигурации агентов в нативные артефакты выбранного сборщика.

  Background:
    Given исходная конфигурация агентов существует в каталоге конфигурации агентов
    And в каталоге конфигурации агентов существует пайплайн feature

  Scenario Outline: Сборка создаёт артефакт пайплайна для <builder>
    Given выбран сборщик <builder>
    When сборка конфигурации с пайплайнами выполнена
    Then пайплайн feature собран в файл <path>
    And собранный пайплайн содержит заголовок feature
    And собранный пайплайн содержит делегирование агенту architect
    And собранный пайплайн содержит ветку fork tests
    And собранный пайплайн содержит остановку на сообщение human.reply
    And вывод команды сообщает, что конфигурация <builder> собрана

    Examples:
      | builder     | path                                 |
      | ZooCode     | .roo/commands/pipeline-feature.md    |
      | Codex       | .codex/prompts/pipeline-feature.md   |
      | ClaudeAgent | .claude/commands/pipeline-feature.md |
      | OpenHands   | .openhands/skills/pipeline-feature.md |

  Scenario: Сборка отклоняет пайплайн с неизвестным агентом
    Given выбран сборщик ZooCode
    And в каталоге конфигурации агентов существует пайплайн с неизвестным агентом
    When сборка конфигурации с пайплайнами завершается с ошибкой
    Then нативные файлы конфигурации отсутствуют
