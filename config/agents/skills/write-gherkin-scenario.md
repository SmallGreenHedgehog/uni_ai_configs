---
name: write-gherkin-scenario
description: Writes Gherkin acceptance e2e test scenarios (feature files) in Russian, mirroring the src domain structure
---

Write Gherkin acceptance e2e test scenarios (`.feature` files) only. Never write Python code or pytest step definitions.

1. Explore existing domain modules in `src/` and existing `.feature` files in `tests/acceptance/features/` first using `code-discovery`.
2. Place new `.feature` files under `tests/acceptance/features/`, mirroring the existing domain and CLI command directory structure of `src/`.
3. Follow Gherkin writing rules:
   - Use English keywords: `Feature`, `Background`, `Scenario`, `Scenario Outline`, `Given`, `When`, `Then`, `And`, `But`, `Examples`.
   - Write feature descriptions and scenario steps in Russian.
   - Keep steps declarative and business-focused, avoiding internal implementation details.
