---
name: write-gherkin-scenario
description: Writes Gherkin acceptance e2e test scenarios (feature files) in Russian, mirroring the CLI command structure and agent environments of src
---

Write Gherkin acceptance e2e test scenarios (`.feature` files) only. Never write Python code or pytest step definitions.

1. Explore existing domain modules and CLI commands in `src/` and existing `.feature` files in `tests/acceptance/features/` first using `code-discovery`.
2. Place new `.feature` files under `tests/acceptance/features/cli/`, mirroring the CLI command structure of `src/cli/commands/`: `cli/build/<env>/<data>.feature` per agent environment and `cli/init/*.feature` for initialization.
3. Follow Gherkin writing rules:
   - Use English keywords: `Feature`, `Background`, `Scenario`, `Scenario Outline`, `Given`, `When`, `Then`, `And`, `But`, `Examples`.
   - Write feature descriptions and scenario steps in Russian.
   - Keep steps declarative and business-focused, avoiding internal implementation details.

See the `bdd` skill for general Gherkin rules (step semantics, writing rules, anti-patterns).
