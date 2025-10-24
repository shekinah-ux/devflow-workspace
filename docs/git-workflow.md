# Git Workflow: Package-aware helpers

This document describes the minimal artifacts added to support WORKFLOW-010: package-aware Git workflow helpers.

Files added:
- `scripts/detect_changes.py` — CLI that detects which `packages/<name>` changed and prints a JSON array.
- `scripts/setup_git_workflow.sh` — Sets `core.hooksPath` to `.githooks` and installs a commit template.
- `.githooks/pre-commit.sample` — Sample hook using `detect_changes.py` to run `make lint-package` on affected packages.
- `.github/workflows/smart-ci.yml` — Example GitHub Actions workflow demonstrating detection and matrix testing.

Quick start:

1. Make the scripts executable:

```bash
chmod +x scripts/detect_changes.py scripts/setup_git_workflow.sh
```

2. Install git hooks and template:

```bash
scripts/setup_git_workflow.sh
```

3. Run detection locally (staged files):

```bash
python3 scripts/detect_changes.py --staged
```

4. Run unit tests (requires pytest):

```bash
pip install -r requirements-dev.txt  # if a dev requirements exists
pytest -q tests/test_detect_changes.py
```

Notes:
- `detect_changes.py` is intentionally conservative: any change outside `packages/` returns an empty list (treated as global change). Adjust policy in the script as needed.
