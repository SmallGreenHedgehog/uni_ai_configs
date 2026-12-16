Feature: Сборка скилов конфигурации Claude Agent

  Скилы из конфигурации агентов преобразуются в подкаталоги с именами скилов с файлом SKILL.md в .claude/skills/.

  Background:
    Given сборщик настроен на Claude Agent
    And исходная конфигурация агентов существует в каталоге конфигурации агентов
    And исходная конфигурация агентов содержит скилы
    And сгенерированные файлы конфигурации Claude Agent отсутствуют

  Scenario: Сборка создаёт каталог скилов Claude Agent
    When сборка конфигурации Claude Agent выполнена
    Then каталог существует по пути .claude/skills
    And каталог .claude/skills содержит подкаталог с именем каждого исходного скила

  Scenario: Сборка создаёт файл SKILL.md в подкаталоге с именем каждого скила Claude Agent
    When сборка конфигурации Claude Agent выполнена
    Then для каждого исходного скила файл существует по пути .claude/skills/<имя скила>/SKILL.md
    And каждый подкаталог с именем скила в .claude/skills содержит только файл SKILL.md

  Scenario: Каждый скил Claude Agent содержит метаданные исходного скила
    When сборка конфигурации Claude Agent выполнена
    Then для каждого исходного скила файл SKILL.md содержит frontmatter с полями name и description
    And для каждого исходного скила значение поля name равно имени этого скила
    And для каждого исходного скила значение поля description равно описанию этого скила

  Scenario: Каждый скил Claude Agent сохраняет тело исходного скила
    When сборка конфигурации Claude Agent выполнена
    Then для каждого исходного скила тело файла SKILL.md совпадает с телом этого скила

  Scenario: Сборка скилов Claude Agent заменяет каталог скилов исходными скилами
    Given каталог .claude/skills содержит устаревший подкаталог с именем скила
    When сборка конфигурации Claude Agent выполнена
    Then каталог .claude/skills содержит только подкаталоги с именами исходных скилов
    And каждый подкаталог с именем скила в .claude/skills содержит только файл SKILL.md

  Scenario Outline: Claude Agent заключает значение поля description скила в кавычки только при необходимости
    Given скил с description <raw>
    When сборка конфигурации Claude Agent выполнена
    Then итоговое поле description скила равно <rendered>

    Examples:
      | raw      | rendered     |
      | plain    | plain        |
      | a: b     | "a: b"       |
      | a #b     | "a #b"       |
      | -item    | "-item"      |
      | "quoted" | "\"quoted\"" |

  Scenario: Сборка скилов Claude Agent не создаёт каталог скилов без исходных скилов
    Given исходная конфигурация агентов не содержит скилов
    When сборка конфигурации Claude Agent выполнена
    Then каталог .claude/skills отсутствует

  Scenario: Сборка сообщает об успехе
    When сборка конфигурации Claude Agent выполнена
    Then вывод команды сообщает об успешной сборке конфигурации Claude Agent
