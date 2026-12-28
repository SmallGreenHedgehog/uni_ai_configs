---
name: run-quality
description: Runs Ruff and Pylint checks locally via scripts/quality.sh or on specific targets
---

From the repo root, activate the project virtual environment in the same shell invocation as each check:

- Full check (matching CI): `. .venv/bin/activate && sh scripts/quality.sh`
- Partial check (specific files):
  1. Run `. .venv/bin/activate && ruff check <paths>`.
  2. If Ruff passes, run `. .venv/bin/activate && pylint <paths>` in a separate invocation for paths in Pylint scope.

Scope (matching `.github/workflows/quality.yml` and `scripts/quality.sh`): Ruff checks `src tests lint`; Pylint checks `src lint`. Exit code 0 means all checks passed.
