---
name: write-unit-test
description: Writes a minimal failing pytest test before implementation (TDD Red stage)
---

Write a minimal, fine-grained pytest test guaranteed to fail (TDD Red stage). Never write implementation code or comments in the test.

1. Explore target classes and similar existing tests first using `code-discovery`.
2. Verify one atomic behavior strictly as a black box via the public interface (`public` methods/properties); never test `_protected` or `__private` methods directly.
3. Follow project conventions:
   - Place tests in `tests/unit/` or `tests/integration/`, mirroring the `src/` directory structure (pytest only, no Gherkin).
   - Use polyfactory-based factories if test data generation requires them.
4. Output only the failing test code plus a brief note on which assertion fails.
