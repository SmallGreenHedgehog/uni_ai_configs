---
name: bdd
description: Explains BDD and Gherkin fundamentals for writing acceptance scenarios
---

1. BDD describes system behavior in one shared language of business and development; a scenario is at once a requirement, living documentation, and an acceptance test.
2. Gherkin keywords: `Feature`, `Rule`, `Background`, `Scenario`, `Scenario Outline`, `Examples`, `Given`, `When`, `Then`, `And`, `But`.
3. Step semantics: `Given` — context/preconditions, `When` — action, `Then` — expected result to verify.
4. Scenario writing rules: one scenario = one behavior; steps declarative (what, not how) with no implementation or UI details; `Background` for shared context; `Scenario Outline` + `Examples` for parameterization.
5. Anti-patterns: several `When`/`Then` in one scenario, implementation details in steps, wall-of-text steps, assertions in `When` instead of `Then`, a scenario that duplicates a single step.
6. Project structure: features live in `tests/acceptance/features/` and mirror `src/cli/commands/`; pytest-bdd bindings (steps, fixtures, support clients) live in `tests/acceptance/bindings/`; quality checks via the `run-quality` skill.
7. For detailed workflows use `write-gherkin-scenario` (writing `.feature` files) and `write-bdd-bindings` (pytest-bdd bindings).

Rules:
- Write the Gherkin scenario (`.feature`) first, and only then its pytest-bdd bindings: Red scenario first, then steps and fixtures.
- Write scenario text (feature descriptions, steps, tables) in Russian; keep Gherkin keywords in English.
