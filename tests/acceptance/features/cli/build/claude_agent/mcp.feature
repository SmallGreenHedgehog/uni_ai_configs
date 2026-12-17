Feature: Сборка MCP-конфигурации Claude Agent

  MCP-серверы из конфигурации агентов преобразуются в файл .mcp.json с секцией mcpServers.

  Background:
    Given сборщик настроен на Claude Agent
    And исходная конфигурация агентов существует в каталоге конфигурации агентов
    And исходная конфигурация агентов содержит MCP-серверы
    And сгенерированные файлы конфигурации Claude Agent отсутствуют

  Scenario: Сборка создаёт файл MCP-конфигурации Claude Agent
    When сборка конфигурации Claude Agent выполнена
    Then файл существует по пути .mcp.json
    And секция mcpServers файла .mcp.json содержит запись для каждого исходного MCP-сервера

  Scenario: Claude Agent переносит command и args каждого MCP-сервера
    When сборка конфигурации Claude Agent выполнена
    Then для каждого исходного MCP-сервера поле command равно исходному command
    And для каждого исходного MCP-сервера поле args равно исходному args
    And для каждого исходного MCP-сервера поле env равно исходному env

  Scenario: Claude Agent не переносит поле alwaysAllow
    When сборка конфигурации Claude Agent выполнена
    Then запись каждого MCP-сервера в файле .mcp.json не содержит поле alwaysAllow

  Scenario: Сборка не создаёт файл MCP-конфигурации Claude Agent без исходных MCP-серверов
    Given исходная конфигурация агентов не содержит MCP-серверов
    When сборка конфигурации Claude Agent выполнена
    Then файл .mcp.json отсутствует

  Scenario: Сборка сообщает об успехе
    When сборка конфигурации Claude Agent выполнена
    Then вывод команды сообщает об успешной сборке конфигурации Claude Agent
