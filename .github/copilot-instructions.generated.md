## Copilot instructions (concise)

Summary: be productive quickly in this Python monorepo. Focus on the `packages/`, `tools/`, `scripts/`, `docs/`, and `data/` folders. Most runtime and automation code is Python with helper bash scripts.

Quick architecture pointers
- Monorepo layout: top-level `packages/` contains the primary packages (e.g. `devflow-intelligence`, `devflow-shared-tools`, `devflow-tracker`, `devflow-wiki`).
- `tools/` holds shared tooling (notably `tools/code-review-toolkit`).
- `scripts/` contains automation and orchestration (e.g. `run_all_tests.sh`, `devflow_cli.py`, `repo_knowledgebase.py`).
- `data/` stores JSON knowledgebases used for cross-component communication (e.g. `repo_knowledgebase.json`, `version_registry.json`).

Essential workflows & commands
- Use the repository Makefile for common tasks. Useful targets (see `Makefile`): `make install-dev`, `make test`, `make lint`, `make format`, `make security-scan`.
- Run the integrated test runner: `bash scripts/run_all_tests.sh` (also see `tests/` for unit tests).
- Health checks: `bash packages/devflow-shared-tools/automation/health_check.sh`.
- Install a package in editable mode inside a venv (example):
  - cd into package, activate `.venv` and run `python -m pip install -e .` (package READMEs show package-specific steps).

Project-specific conventions (do not assume defaults)
- Improvement proposals live in `docs/improvements/` using `TEMPLATE.md`. Approved proposals are tracked in `docs/IMPROVEMENTS.md` and archived rows in `docs/history.json`.
- Completed proposals are marked by renaming to `.deprecated.md` (lazy cleanup), and discussions are recorded in `docs/sent_communications.md`.
- Code review is centralized: use `tools/code-review-toolkit` and its `CustomRuleEngine` (example usage in docs/tests). Prefer rule-driven reviews over ad-hoc checks.
- Cross-component integration often uses shared JSON artifacts in `project/data/` and orchestrator scripts under `scripts/` — look for read/write access to those files when changing behavior.

Key files to consult when making changes
- `packages/devflow-intelligence/` — core orchestration and AI logic
- `packages/devflow-shared-tools/automation/` — health checks and CI helpers
- `tools/code-review-toolkit/` — rule engine and review helpers
- `scripts/` — automation scripts and test runners (search `run_all_tests` / `devflow_cli`)
- `docs/IMPROVEMENTS.md`, `CONTRIBUTING.md`, `docs/templates/INVITATION.md` — collaboration process

Quality & environment
- Supported Python versions: 3.10–3.12. Quality tooling used: `black`, `ruff`, `mypy`, `bandit`, `safety` (check package pyproject/requirements and Makefile targets).

Behavioral guidance for editing
- Update package `README.md` and the relevant `docs/` entry when changing features or public APIs.
- Prefer small, focused PRs that update `docs/improvements/` when proposing cross-cutting changes.
- When altering data schemas under `data/`, add a migration note in `docs/` and update any scripts that read/write those files.

If anything here is unclear or you want a different focus (CI config, more examples, or expanded code-review snippets), tell me which section to expand and I will iterate.
