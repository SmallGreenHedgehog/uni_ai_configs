---
name: write-bdd-bindings
description: Implements pytest/pytest-bdd runners, fixtures, support clients, and step definitions for existing Gherkin scenarios
---

Implement pytest/pytest-bdd bindings for existing Gherkin scenarios. Never create or modify `.feature` files (report ambiguities instead).

1. Explore target `.feature` files and existing acceptance infrastructure (`tests/acceptance/`) first using `code-discovery`.
2. Follow the layered acceptance architecture strictly:
   - `tests/acceptance/test_runners/` — pytest-bdd runner files connecting `.feature` scenarios to pytest.
   - `tests/acceptance/step_definitions/` — step bindings only; delegate all logic to fixtures and support classes.
   - `tests/acceptance/fixtures/` — `@pytest.fixture` definitions only (clients, context, datasets, workspace), no business logic.
   - `tests/acceptance/support/` — `clients/` (CLI/file clients split by data format; base classes expose universal methods, subclasses implement abstract hooks), `factories/` (polyfactory-based domain entity factories; classmethods create sets, instance methods create single items), `context/` (Pydantic state models), `expectations/` (expected value helpers).
   - `tests/acceptance/conftest.py` — register fixtures and step definitions via `pytest_plugins`.
3. Follow Domain-Driven Design and the project's ubiquitous language.
