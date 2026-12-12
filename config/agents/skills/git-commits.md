---
name: git-commits
description: Formats commit messages according to Conventional Commits and project conventions
---

Format commit messages strictly according to Conventional Commits:

- Conciseness: commit messages must be a single line (header only); add body and footers only when strictly required (breaking changes, revert references).
- Structure: `type(scope)!: description` + optional blank line and body + optional blank line and footers.
- Header rules: `type` is required and lowercase; `scope` (e.g., `api`, `auth`, `ui`, `config`, `deps`, `tests`, `docs`, `db`, `build`) is optional in parentheses; `!` is optional immediately before `:`; single space after `:`; `description` in imperative mood, lowercase start, no trailing period.
- Allowed types:
  - `feat` (SemVer MINOR) — new feature
  - `fix` (SemVer PATCH) — bug fix
  - `docs` — documentation only
  - `style` — formatting/whitespace without semantic change
  - `refactor` — code change neither fixing a bug nor adding a feature
  - `perf` — performance improvement
  - `test` — adding or fixing tests
  - `build` — build system or dependency change
  - `ci` — CI configuration change
  - `chore` — routine maintenance
  - `revert` — reverts a previous commit (reference reverted commit in body or `Refs:` footer)
- Breaking changes (SemVer MAJOR): mark with `!` before `:` and/or a `BREAKING CHANGE: <description>` footer (`BREAKING-CHANGE` is also accepted; keep uppercase).
- Footers: one token per line using `-` instead of spaces (`BREAKING CHANGE` keeps its space), formatted as `Token: value` or `Token #value`.
