---
name: tdd
description: Test-Driven Development red-green-refactor cycle by Kent Beck, one failing test at a time
---

Follow Kent Beck's TDD cycle strictly, one test at a time.

1. List scenarios: basic case first, then edge cases (empty, missing, invalid, boundary).
2. Write exactly one failing test for one scenario.
3. Run it — it must fail for the expected reason (Red).
4. Write the simplest production code that makes that one test pass (Green); hard-coding is acceptable.
5. Run the full suite — fix any unexpected failures minimally.
6. Refactor for readability, removing duplication, keeping all tests green.
7. Repeat from step 2 until every scenario is green.

Rules:
- Black-box only: test public methods and module-level functions through their public interface; never test _protected or __private members.
- One test at a time, then implementation, then the next test.
- Each test verifies one atomic behavior.
- Never add a batch of failing tests or a batch of fixes at once.
- Never generalize ahead of need (YAGNI): introduce generalization only when the next scenario or builder actually requires it.
