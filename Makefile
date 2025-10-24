# DevFlow Workspace - Master Makefile
# Unified commands for all packages in the monorepo

.PHONY: help install install-dev test lint format type-check clean build-all status

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[1;33m
NC := \033[0m

help:
	@echo "$(BLUE)DevFlow Workspace - Available Commands$(NC)"
	@echo ""
	@echo "$(GREEN)Setup:$(NC)"
	@echo "  make install           Install all packages"
	@echo "  make install-dev       Install with dev dependencies"
	@echo "  make sync              Sync all dependencies (uv)"
	@echo ""
	@echo "$(GREEN)Development:$(NC)"
	@echo "  make test              Run all tests across packages"
	@echo "  make test-package PKG=<name>  Test specific package"
	@echo "  make lint              Lint all packages"
	@echo "  make format            Format all code"
	@echo "  make type-check        Type check all packages"
	@echo ""
	@echo "$(GREEN)Quality:$(NC)"
	@echo "  make check-all         Run all quality checks"
	@echo "  make coverage          Generate coverage report"
	@echo ""
	@echo "$(GREEN)Maintenance:$(NC)"
	@echo "  make clean             Clean all build artifacts"
	@echo "  make clean-cache       Clean Python caches"
	@echo "  make build-all         Build all packages"
	@echo "  make status            Show workspace status"
	@echo ""
	@echo "$(GREEN)Documentation:$(NC)"
	@echo "  make docs              Build all documentation"
	@echo "  make docs-serve        Serve wiki locally"
	@echo ""
	@echo "$(GREEN)Workflow Automation:$(NC)"
	@echo "  make workflow-sync     Sync proposal dashboard"
	@echo "  make workflow-health   Check workflow health"
	@echo "  make workflow-improve  Run self-improvement automation"

# Installation
install:
	@echo "$(BLUE)Installing all packages...$(NC)"
	uv sync --no-dev
	@echo "$(GREEN)✓ Installation complete$(NC)"

install-dev:
	@echo "$(BLUE)Installing with dev dependencies...$(NC)"
	uv sync
	@echo "$(GREEN)✓ Dev installation complete$(NC)"

sync:
	@echo "$(BLUE)Syncing dependencies with uv...$(NC)"
	uv sync
	@echo "$(GREEN)✓ Dependencies synced$(NC)"

# Testing
test:
	@echo "$(BLUE)Running all tests...$(NC)"
	@echo "$(YELLOW)Testing devflow-intelligence...$(NC)"
	@bash -c "export PYTHONPATH=packages/devflow-intelligence/src:$$PYTHONPATH && /media/sunil-kr/workspace/projects/project/.venv/bin/python -m pytest packages/devflow-intelligence/tests/ -v"
	@echo "$(YELLOW)Testing code-review-toolkit...$(NC)"
	@bash -c "export PYTHONPATH=tools/code-review-toolkit/src:$$PYTHONPATH && /media/sunil-kr/workspace/projects/project/.venv/bin/python -m pytest tools/code-review-toolkit/tests/ -v"
	@echo "$(GREEN)✓ All tests complete$(NC)"

test-package:
	@if [ -z "$(PKG)" ]; then \
		echo "$(YELLOW)Usage: make test-package PKG=<package-name>$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Testing $(PKG)...$(NC)"
	cd packages/$(PKG) && pytest tests/ -v || cd ../../tools/$(PKG) && pytest tests/ -v

coverage:
	@echo "$(BLUE)Generating coverage report...$(NC)"
	cd packages/devflow-intelligence && pytest tests/ --cov=src --cov-report=html --cov-report=term
	@echo "$(GREEN)✓ Coverage report: packages/devflow-intelligence/htmlcov/index.html$(NC)"

# Code Quality
lint:
	@echo "$(BLUE)Linting all packages...$(NC)"
	.venv/bin/ruff check packages/devflow-intelligence/src packages/devflow-intelligence/tests
	.venv/bin/ruff check tools/code-review-toolkit/src tools/code-review-toolkit/tests
	@echo "$(GREEN)✓ Linting complete$(NC)"

format:
	@echo "$(BLUE)Formatting all code...$(NC)"
	.venv/bin/black packages/devflow-intelligence/src packages/devflow-intelligence/tests
	.venv/bin/black tools/code-review-toolkit/src tools/code-review-toolkit/tests
	@echo "$(GREEN)✓ Formatting complete$(NC)"

type-check:
	@echo "$(BLUE)Type checking all packages...$(NC)"
	uv run mypy packages/devflow-intelligence/src/
	uv run mypy tools/code-review-toolkit/src/ || true
	@echo "$(GREEN)✓ Type checking complete$(NC)"

check-all: lint type-check test
	@echo "$(GREEN)✓ All quality checks passed!$(NC)"

# Maintenance
clean:
	@echo "$(BLUE)Cleaning build artifacts...$(NC)"
	find . -type d -name "build" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "dist" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	@echo "$(GREEN)✓ Build artifacts cleaned$(NC)"

clean-cache:
	@echo "$(BLUE)Cleaning Python caches...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@echo "$(GREEN)✓ Caches cleaned$(NC)"

build-all:
	@echo "$(BLUE)Building all packages...$(NC)"
	cd packages/devflow-intelligence && python -m build
	cd tools/code-review-toolkit && python -m build
	@echo "$(GREEN)✓ All packages built$(NC)"

# Documentation
docs:
	@echo "$(BLUE)Building documentation...$(NC)"
	cd packages/devflow-wiki && mkdocs build
	@echo "$(GREEN)✓ Documentation built: packages/devflow-wiki/site/$(NC)"

docs-serve:
	@echo "$(BLUE)Serving documentation at http://127.0.0.1:8000$(NC)"
	cd packages/devflow-wiki && mkdocs serve

# Status
status:
	@echo "$(BLUE)DevFlow Workspace Status$(NC)"
	@echo "════════════════════════════════════════════════════════"
	@echo ""
	@echo "$(GREEN)Active Packages:$(NC)"
	@ls -d packages/*/ 2>/dev/null | sed 's|packages/||' | sed 's|/||' | sed 's/^/  - /'
	@echo ""
	@echo "$(GREEN)Shared Tools:$(NC)"
	@ls -d tools/*/ 2>/dev/null | sed 's|tools/||' | sed 's|/||' | sed 's/^/  - /'
	@echo ""
	@echo "$(GREEN)Python Version:$(NC)"
	@python --version | sed 's/^/  /'
	@echo ""
	@echo "$(GREEN)UV Status:$(NC)"
	@if command -v uv >/dev/null 2>&1; then \
		echo "  ✓ UV installed: $$(uv --version)"; \
	else \
		echo "  ✗ UV not installed"; \
	fi
	@echo ""
	@echo "════════════════════════════════════════════════════════"

# Advanced Features
analytics:
	@echo "$(BLUE)Generating Workspace Analytics$(NC)"
	@bash -c "source .venv/bin/activate && python scripts/workspace_analytics.py"

security-scan:
	@echo "$(BLUE)Running Security Scans$(NC)"
	uv run bandit -r packages/ tools/ || echo "Install: uv add bandit"

setup-dev:
	@echo "$(BLUE)Developer Environment Setup$(NC)"
	@bash -c "source .venv/bin/activate && python scripts/dev_setup.py"

benchmark:
	@echo "$(BLUE)Performance Benchmarks$(NC)"
	uv run python -m pytest --benchmark-only || echo "Install: uv add pytest-benchmark"

update-deps:
	@echo "$(BLUE)Updating Dependencies$(NC)"
	uv sync --upgrade

review-analyze:
	@echo "$(BLUE)📊 Analyzing New Files$(NC)"
	@python3 scripts/review_analyzer.py

consolidate:
	@echo "$(BLUE)🔄 Executing Consolidations$(NC)"
	@python3 scripts/consolidation_manager.py

safe-consolidate:
	@echo "$(BLUE)🛡️  Safe Consolidation Strategy$(NC)"
	@python3 scripts/safe_consolidation_strategy.py

transform-analyze:
	@echo "$(BLUE)📊 Analyzing Project for Transformation$(NC)"
	@python3 scripts/project_transformer.py analyze

transform-plan:
	@echo "$(BLUE)📋 Creating Transformation Plan$(NC)"
	@python3 scripts/project_transformer.py plan

transform-dry-run:
	@echo "$(BLUE)🔍 Transformation Dry Run$(NC)"
	@python3 scripts/project_transformer.py dry-run

transform-execute:
	@echo "$(BLUE)🔄 Executing Transformation$(NC)"
	@python3 scripts/project_transformer.py transform

doc-create:
	@echo "$(BLUE)📄 Creating Document$(NC)"
	@python3 scripts/document_workflow.py create --name $(NAME) --type $(TYPE) --content "$(CONTENT)"

doc-list:
	@echo "$(BLUE)📋 Listing Documents$(NC)"
	@python3 scripts/document_workflow.py list

# Workflow Automation
workflow-sync:
	@echo "$(BLUE)Syncing proposal dashboard...$(NC)"
	@python3 scripts/workflow_automation.py sync

workflow-health:
	@echo "$(BLUE)Checking workflow health...$(NC)"
	@python3 scripts/workflow_automation.py health

workflow-improve:
	@echo "$(BLUE)Running self-improvement automation...$(NC)"
	@bash scripts/gemini_automation.sh
	@python3 scripts/workflow_automation.py auto-improve

workflow-archive:
	@echo "$(BLUE)Archive proposal (usage: make workflow-archive ID=PROPOSAL-ID)...$(NC)"
	@if [ -z "$(ID)" ]; then echo "$(YELLOW)Usage: make workflow-archive ID=PROPOSAL-ID$(NC)"; exit 1; fi
	@python3 scripts/workflow_automation.py archive $(ID)

# Knowledge Base
knowledge-search:
	@echo "$(BLUE)Searching knowledge base (usage: make knowledge-search QUERY='your query')...$(NC)"
	@if [ -z "$(QUERY)" ]; then echo "$(YELLOW)Usage: make knowledge-search QUERY='your search terms'$(NC)"; exit 1; fi
	@python3 scripts/knowledge_db.py search "$(QUERY)"

knowledge-insights:
	@echo "$(BLUE)Getting insights by category (usage: make knowledge-insights CATEGORY=code_quality)...$(NC)"
	@python3 scripts/knowledge_db.py insights $(CATEGORY)

knowledge-import:
	@echo "$(BLUE)Importing responses to knowledge base...$(NC)"
	@python3 scripts/knowledge_db.py import
