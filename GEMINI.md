# DevFlow Workspace - Gemini Context

**A guide to the DevFlow Workspace project, its technical stack, and how to contribute.**

---

## TL;DR

*   **What is it?** An AI-powered development automation platform with self-improving collaborative workflow.
*   **Tech Stack:** Python monorepo, `uv` for dependencies, `pytest` for testing, and various code quality tools.
*   **How to run:** Use `make` commands (e.g., `make install-dev`, `make test`, `make workflow-improve`).
*   **How to contribute:** Follow the workflow in `CONTRIBUTING.md`. Propose changes via markdown files in `docs/improvements/`.

---

## Project Overview

The DevFlow Workspace is an AI-powered development automation platform built as a Python-based monorepo. It follows a "Progressive Build Methodology" with built-in self-improvement automation to ensure high-quality software delivery and workflow maintenance.

## Technical Stack

The project uses a modern Python stack:

*   **Language:** Python (3.10, 3.11, 3.12)
*   **Dependencies:** `uv`
*   **Testing:** `pytest`, `pytest-cov`, `pytest-asyncio`
*   **Code Quality:** `black`, `ruff`, `mypy`, `bandit`, `safety`, `radon`, `defusedxml`
*   **Documentation:** `MkDocs`
*   **Containerization:** `Dockerfile`

### Monorepo Structure

*   `packages/`: Core Python packages (`devflow-intelligence`, `devflow-shared-tools`, etc.).
*   `tools/`: Shared tools (`code-review-toolkit`).
*   `scripts/`: Utility and automation scripts (including `workflow_automation.py`).
*   `docs/`: Project documentation and workflow files.

## Building and Running

The project uses a `Makefile` for common tasks.

### Key Commands

*   `make install-dev`: Set up the development environment.
*   `make install`: Install production dependencies.
*   `make test`: Run all tests.
*   `make security-scan`: Run a security scan.
*   `make lint`: Lint the code.
*   `make format`: Format the code.
*   `make type-check`: Type-check the code.
*   `make check-all`: Run all quality checks (lint, type-check, test).
*   `make build-all`: Build all packages.
*   `make docs-serve`: Serve documentation locally.
*   `make status`: Show workspace status.
*   `make help`: See all available commands.

### Workflow Automation Commands

*   `make workflow-improve`: Run self-improvement automation (recommended daily).
*   `make workflow-health`: Check workflow health and detect issues.
*   `make workflow-sync`: Sync proposal dashboard with files.
*   `make workflow-archive ID=PROPOSAL-ID`: Archive completed proposals.

## Collaborative Workflow

The project follows a structured, self-maintaining workflow documented in `CONTRIBUTING.md`.

### Key Aspects

*   **Proposals:** Propose changes using markdown files in `docs/improvements/`.
*   **Reviews:** Collaborators review proposals and provide feedback.
*   **Tracking:**
    *   Ongoing work is tracked in `docs/IMPROVEMENTS.md` (auto-synced).
    *   Completed tasks are archived in `docs/history.json`.
*   **Communication:** Formal communications are logged in `docs/sent_communications.md`.
*   **Standards:** Code must adhere to `black`, `ruff`, and `mypy` standards.
*   **Collaborators:** Gemini, AmazonQ, Warp, Copilot.

### Self-Improvement Automation

The workflow includes built-in automation (`scripts/workflow_automation.py`) that:
*   Automatically syncs dashboard with proposal files
*   Monitors workflow health and detects inconsistencies
*   Provides one-command proposal archival
*   Self-heals common workflow issues

**Usage:** Run `make workflow-improve` periodically for automated maintenance.

This workflow ensures all contributions are well-documented, reviewed, and aligned with project standards while maintaining itself with minimal manual intervention.