Feature: Сборка ролей конфигурации OpenHands

  Роли из roles.yaml преобразуются в файлы субагентов .openhands/agents/.

  Background:
    Given сборщик настроен на OpenHands
    And исходная конфигурация агентов существует в каталоге конфигурации агентов
    And сгенерированные файлы конфигурации OpenHands отсутствуют

  Scenario: Сборка создаёт каталог субагентов OpenHands
    When сборка конфигурации OpenHands выполнена
    Then каталог существует по пути .openhands/agents
    And каталог .openhands/agents содержит один файл субагента для каждой роли из roles.yaml

  Scenario: Файлы субагентов OpenHands именуются по slug роли
    When сборка конфигурации OpenHands выполнена
    Then каждый файл субагента OpenHands называется по slug соответствующей роли

  Scenario: Каждый субагент OpenHands содержит метаданные роли
    When сборка конфигурации OpenHands выполнена
    Then каждый файл субагента OpenHands содержит frontmatter с полями name и description
    And значение поля name каждого субагента OpenHands соответствует slug роли
    And значение поля description каждого субагента OpenHands соответствует описанию роли

  Scenario: Frontmatter каждого субагента OpenHands содержит поле tools
    When сборка конфигурации OpenHands выполнена
    Then каждый файл субагента OpenHands содержит frontmatter с полем tools

  Scenario: Субагенты OpenHands объявляют ровно внутренние имена инструментов terminal, file_editor и task_tracker
    When сборка конфигурации OpenHands выполнена
    Then каждый файл субагента OpenHands объявляет в поле tools ровно инструменты terminal, file_editor и task_tracker

  Scenario: Поле tools субагентов OpenHands не содержит имён групп ролей
    When сборка конфигурации OpenHands выполнена
    Then каждый файл субагента OpenHands не перечисляет в поле tools имена групп ролей read, edit и command

  Scenario: Системный промпт субагента OpenHands объединяет определение роли, условия применения и инструкции
    When сборка конфигурации OpenHands выполнена
    Then для каждой роли тело файла субагента OpenHands содержит определение роли, условия применения и пользовательские инструкции, разделённые пустыми строками

  Scenario Outline: OpenHands заключает значение поля description в кавычки только при необходимости
    Given роль с description <raw>
    When сборка конфигурации OpenHands выполнена
    Then итоговое поле description равно <rendered>

    Examples:
      | raw      | rendered     |
      | plain    | plain        |
      | a: b     | "a: b"       |
      | a #b     | "a #b"       |
      | -item    | "-item"      |
      | "quoted" | "\"quoted\"" |

  Scenario: OpenHands заключает пустое значение поля description в кавычки
    Given роль с пустым полем description
    When сборка конфигурации OpenHands выполнена
    Then итоговое поле description является пустой строкой в кавычках

  Scenario: Сборка сообщает об успехе
    When сборка конфигурации OpenHands выполнена
    Then вывод команды сообщает об успешной сборке конфигурации OpenHands
