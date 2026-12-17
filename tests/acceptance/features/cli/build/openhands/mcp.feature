Feature: Сборка MCP-конфигурации OpenHands

  MCP-серверы из конфигурации агентов преобразуются в файл .openhands/mcp.json с секцией mcpServers для ручного импорта.

  Background:
    Given сборщик настроен на OpenHands
    And исходная конфигурация агентов существует в каталоге конфигурации агентов
    And исходная конфигурация агентов содержит MCP-серверы
    And сгенерированные файлы конфигурации OpenHands отсутствуют

  Scenario: Сборка создаёт файл MCP-конфигурации OpenHands
    When сборка конфигурации OpenHands выполнена
    Then файл существует по пути .openhands/mcp.json
    And секция mcpServers файла .openhands/mcp.json содержит запись для каждого исходного MCP-сервера

  Scenario: OpenHands переносит command и args каждого MCP-сервера
    When сборка конфигурации OpenHands выполнена
    Then для каждого исходного MCP-сервера поле command равно исходному command
    And для каждого исходного MCP-сервера поле args равно исходному args
    And для каждого исходного MCP-сервера поле env равно исходному env

  Scenario: OpenHands переносит поле timeout MCP-сервера
    When сборка конфигурации OpenHands выполнена
    Then для каждого исходного MCP-сервера поле timeout равно исходному timeout

  Scenario: OpenHands не переносит поля alwaysAllow и disabled
    When сборка конфигурации OpenHands выполнена
    Then запись каждого MCP-сервера в файле .openhands/mcp.json не содержит поле alwaysAllow
    And запись каждого MCP-сервера в файле .openhands/mcp.json не содержит поле disabled

  Scenario: Сборка не создаёт файл MCP-конфигурации OpenHands без исходных MCP-серверов
    Given исходная конфигурация агентов не содержит MCP-серверов
    When сборка конфигурации OpenHands выполнена
    Then файл .openhands/mcp.json отсутствует

  Scenario: Сборка сообщает об успехе
    When сборка конфигурации OpenHands выполнена
    Then вывод команды сообщает об успешной сборке конфигурации OpenHands
