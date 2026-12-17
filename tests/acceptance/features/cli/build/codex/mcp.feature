Feature: Сборка MCP-конфигурации Codex

  MCP-серверы из конфигурации агентов преобразуются в секции [mcp_servers.<имя>] файла .codex/config.toml.

  Background:
    Given сборщик настроен на Codex
    And исходная конфигурация агентов существует в каталоге конфигурации агентов
    And исходная конфигурация агентов содержит MCP-серверы
    And сгенерированные файлы конфигурации Codex отсутствуют

  Scenario: Сборка создаёт файл MCP-конфигурации Codex
    When сборка конфигурации Codex выполнена
    Then файл конфигурации существует по пути .codex/config.toml
    And файл содержит секцию mcp_servers.<имя> для каждого исходного MCP-сервера

  Scenario: Codex переносит command и args каждого MCP-сервера
    When сборка конфигурации Codex выполнена
    Then каждая секция mcp_servers.<имя> содержит поле command, равное исходному command
    And каждая секция mcp_servers.<имя> содержит поле args, равное исходному args
    And каждая секция mcp_servers.<имя> содержит поле env, равное исходному env

  Scenario: Codex переносит специфичные поля MCP-сервера
    When сборка конфигурации Codex выполнена
    Then каждая секция mcp_servers.<имя> содержит поле enabled_tools, равное исходному alwaysAllow
    And каждая секция mcp_servers.<имя> содержит поле enabled, равное false для отключённого исходного сервера
    And каждая секция mcp_servers.<имя> содержит поле startup_timeout_sec, равное исходному timeout

  Scenario: Секция mcp_servers дополняет существующий файл конфигурации Codex
    Given файл .codex/config.toml уже содержит секции agents.<slug>
    When сборка конфигурации Codex выполнена
    Then секции agents.<slug> файла .codex/config.toml сохранены без изменений
    And файл .codex/config.toml содержит секцию mcp_servers.<имя> для каждого исходного MCP-сервера

  Scenario: Сборка не создаёт секции mcp_servers Codex без исходных MCP-серверов
    Given исходная конфигурация агентов не содержит MCP-серверов
    When сборка конфигурации Codex выполнена
    Then секции mcp_servers в файле .codex/config.toml отсутствуют

  Scenario: Сборка сообщает об успехе
    When сборка конфигурации Codex выполнена
    Then вывод команды сообщает об успешной сборке конфигурации Codex
