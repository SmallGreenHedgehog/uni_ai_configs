---
name: write-bdd-bindings
description: Implements pytest/pytest-bdd runners, fixtures, support clients, and step definitions for existing Gherkin scenarios
---

Implement pytest/pytest-bdd bindings for existing Gherkin scenarios. Never create or modify `.feature` files (report ambiguities instead).

1. Explore target `.feature` files and existing acceptance infrastructure (`tests/acceptance/`) first using `code-discovery`.
2. Follow the layered acceptance architecture strictly:
   - `tests/acceptance/runners/` — pytest-bdd runner files connecting `.feature` scenarios to pytest: `runners/build/<env>/test_<data>.py` and `runners/init/test_init.py`.
   - `tests/acceptance/bindings/` — step definitions and support code, split by area: `bindings/common/` (`fixtures/`, `step_definitions/`, `support/`), `bindings/build/` (`step_definitions/`, `facades/`, `builders/`), `bindings/init/` (`step_definitions/`). Step definitions only bind steps; delegate all logic to fixtures and support classes.
   - `tests/acceptance/bindings/common/fixtures/` — `@pytest.fixture` definitions only (clients, context, datasets, workspace), no business logic.
   - `tests/acceptance/bindings/common/support/` — `clients/` (CLI/file clients split by data format; base classes expose universal methods, subclasses implement abstract hooks), `factories/` (polyfactory-based domain entity factories; classmethods such as `create_defaults` create sets), `context/` (Pydantic state models), and shared helpers (`agent_settings.py`, `role_specific_rules.py`, `rules_source.py`).
   - `tests/acceptance/bindings/build/builders/<env>/support/expectations/` — expected value helpers per environment; shared builder expectations live in `bindings/build/builders/base/support/expectations/`.
   - `tests/acceptance/bindings/build/facades/<env>/support/` — per-environment `settings.py` and `clients.py`.
   - root `conftest.py` — register fixtures and step definitions via `pytest_plugins`.
3. Follow Domain-Driven Design and the project's ubiquitous language.

See the `bdd` skill for general BDD and Gherkin rules.
