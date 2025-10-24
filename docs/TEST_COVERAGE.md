# Test coverage note

Short summary of current test coverage and recommended next steps.

- Current status: unit tests for `devflow-intelligence` run and pass locally (44 tests). Coverage report shows many scaffold/integration modules with limited test coverage. This is expected for integration scaffolding.

- Recommendation:
  - Prioritize adding small, high-value unit tests for modules that are modified frequently (e.g. `core/`, `integrations/`).
  - Add smoke/integration tests for the most critical workflows (e.g. workflow execution and safety checks).
  - Track coverage targets per-package (start with a soft goal like 30% for low-coverage packages and increase iteratively).

- How to run tests locally:

```bash
# from repo root
make test
```

- Next steps:
  1. Add one or two tests for a high-priority module and run `make test` in CI.
  2. Add a small CI workflow to run lint + tests on PRs (I can add an example workflow if desired).

This note is intentionally short — add it to `docs/` to signal current state and next small improvements.
