Feature: Сборка ignore-конфигурации OpenHands

  Непустые ignore-шаблоны записываются в pre_tool_use hook файла .openhands/hooks.json.

  Background:
    Given сборщик настроен на OpenHands
    And исходная конфигурация агентов существует в каталоге конфигурации агентов
    And сгенерированные файлы конфигурации OpenHands отсутствуют

  Scenario: Сборка записывает ignore-записи в хуки OpenHands
    When сборка конфигурации OpenHands выполнена
    Then файл существует по пути .openhands/hooks.json
    And файл .openhands/hooks.json содержит pre_tool_use hook, запрещающий доступ к игнорируемым путям
    And pre_tool_use hook содержит каждый непустой ignore-шаблон
