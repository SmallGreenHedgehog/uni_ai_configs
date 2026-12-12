---
name: run-quality
description: Runs Ruff and Pylint checks locally via scripts/quality.sh or on specific targets
---

Always ask the user before running whether to execute a full check or a partial check on specific modified files.

1. Activate the project virtual environment if not already active (puts `ruff` and `pylint` on PATH):
   `. .venv/bin/activate`
2. Run from the repo root:
   - Full check (matching CI):
     `sh scripts/quality.sh`
   - Partial check (specific files):
     `ruff check <paths> && pylint <paths>`

Scope (matching `.github/workflows/quality.yml` and `scripts/quality.sh`): Ruff checks `src tests lint`; Pylint checks `src lint`. Exit code 0 means all checks passed.
