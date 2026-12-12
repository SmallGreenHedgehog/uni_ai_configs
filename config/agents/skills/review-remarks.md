---
name: review-remarks
description: Processes open PR review comments one by one, fixes valid defects, and prepares thread replies
---

Process open PR review comments strictly one at a time (whether provided in chat or fetched via tools).

1. Scope & Verification:
   - Work only with unresolved comments from the current review iteration where the requested change is not yet applied (skip previously resolved or answered comments).
   - Verify each open comment against the actual code via `code-discovery` (and `web-search` when best practices or official docs need confirmation).
   - Valid comment: reports a real defect, risk, or clear improvement. Invalid comment: current code is already correct or the proposal makes it worse.

2. If Valid (`Fixed`):
   - If the comment reports a bug not yet covered by tests, use `write-bdd-bindings` or `write-unit-test` to write a failing test reproducing it.
   - Apply minimal changes within the reviewed scope (never refactor unrelated code), verify via `run-quality`, and prepare a commit message using `git-commits`.
   - Provide a copy-paste-ready thread reply starting with `Fixed`, describing what was changed (and referencing the commit if available).

3. If Invalid (`Rejected`):
   - Keep the code unchanged.
   - Provide a copy-paste-ready thread reply starting with `Rejected` and a concise explanation grounded in existing code, project rules, or best practices.

4. Reply Rules:
   - Prepare one individual reply per comment thread; never replace individual thread replies with a single combined summary.
