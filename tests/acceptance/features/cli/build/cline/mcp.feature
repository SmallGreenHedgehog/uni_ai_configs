Feature: Сборка MCP-конфигурации Cline

  MCP-серверы из конфигурации агентов преобразуются в файл .cline/mcp_settings.json с секцией mcpServers.

  Background:
    Given сборщик настроен на Cline
    And исходная конфигурация агентов существует в каталоге конфигурации агентов
    And исходная конфигурация агентов содержит MCP-серверы
    And сгенерированные файлы конфигурации Cline отсутствуют

  Scenario: Сборка создаёт файл MCP-конфигурации Cline
    When сборка конфигурации Cline выполнена
    Then файл существует по пути .cline/mcp_settings.json
    And секция mcpServers файла .cline/mcp_settings.json содержит запись для каждого исходного MCP-сервера

  Scenario: Cline переносит command и args каждого MCP-сервера
    When сборка конфигурации Cline выполнена
    Then для каждого исходного MCP-сервера поле command равно исходному command
    And для каждого исходного MCP-сервера поле args равно исходному args
    And для каждого исходного MCP-сервера поле env равно исходному env

  Scenario: Cline переносит специфичные поля MCP-сервера
    When сборка конфигурации Cline выполнена
    Then для каждого исходного MCP-сервера поле autoApprove равно исходному alwaysAllow
    And для каждого исходного MCP-сервера поле disabled равно исходному disabled
    And для каждого исходного MCP-сервера поле timeout равно исходному timeout

  Scenario: Сборка не создаёт файл MCP-конфигурации Cline без исходных MCP-серверов
    Given исходная конфигурация агентов не содержит MCP-серверов
    When сборка конфигурации Cline выполнена
    Then файл .cline/mcp_settings.json отсутствует

  Scenario: Сборка сообщает об успехе
    When сборка конфигурации Cline выполнена
    Then вывод команды сообщает об успешной сборке конфигурации Cline
