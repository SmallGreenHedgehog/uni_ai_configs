---
name: git-branching
description: Enforces project Gitflow branch naming and draft Pull Request rules
---

Follow project Gitflow rules when creating branches or opening pull requests:

- Branch types and base branches:
  - `feature/<name>` — new feature, branched from `develop`
  - `fix/<name>` — bug fix, branched from `develop`
  - `hotfix/<name>` — urgent production fix, branched from `main`
- Naming: lowercase `kebab-case` after the prefix describing the change (e.g., `feature/user-login`, `fix/empty-cart`, `hotfix/payment-timeout`).
- Pull Requests: always open as a **draft**; `feature/*` and `fix/*` target `develop`, `hotfix/*` target `main`.
