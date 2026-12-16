Feature: Сборка ignore-конфигурации Claude Agent

  Непустые ignore-шаблоны записываются в файл игнорирования .claudeignore.

  Background:
    Given сборщик настроен на Claude Agent
    And исходная конфигурация агентов существует в каталоге конфигурации агентов
    And сгенерированные файлы конфигурации Claude Agent отсутствуют

  Scenario: Сборка записывает ignore-записи в файл игнорирования Claude Agent
    When сборка конфигурации Claude Agent выполнена
    Then файл существует по пути .claudeignore
    And файл содержит каждый непустой ignore-шаблон на отдельной строке
