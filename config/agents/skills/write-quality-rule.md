---
name: write-quality-rule
description: Implements code-style rules as Pylint or Ruff linter checks and registers them in CI and local scripts
---

Implement code quality rules enforcing project code-style conventions and register them in CI and the local quality script.

1. Explore `config/agents/rules/role-specific/code/code-style.md`, `pyproject.toml`, and existing checkers in `lint/` first using `code-discovery`.
2. Follow implementation conventions:
   - Pylint rules: create `lint/<rule>_checker.py` with a `register(linter)` function; for other tools, add config in `pyproject.toml`.
   - Subclass `BaseChecker`: keep `name` as a class attribute; define `msgs` as an instance attribute inside `__init__` (class attribute triggers Ruff `RUF012` and type check errors).
   - Use signature `__init__(self, linter: PyLinter) -> None` and call `super().__init__(linter)`.
   - Use custom message IDs in the `9xxx` range (`C9001`, `R9001`, ...) to avoid collisions.
   - Keep Pylint hook names (`visit_functiondef`, ...) as-is, prefixed with `# noinspection SpellCheckingInspection`.
   - Name private helpers with `__` mangling; mark helpers not using `self`/`cls` with `@staticmethod`.
3. Register and verify:
   - Add new Pylint checkers to `load-plugins` under `[tool.pylint.main]` in `pyproject.toml` (keep the list multi-line).
   - Keep Ruff scope as `src tests lint` and Pylint scope as `src lint` in `.github/workflows/quality.yml` and `scripts/quality.sh`.
   - Run the `run-quality` skill; new code must pass both Ruff and Pylint.
