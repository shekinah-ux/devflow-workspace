#!/bin/bash
# Auto-generated transformation script
set -euo pipefail

echo '🔄 Transforming project to strict naming convention'

echo '📊 High confidence transformations: 6'
echo '📊 Medium confidence transformations: 91'

# High confidence transformations
python3 scripts/version_registry.py transform --file 'preview/preview_v1.py'
python3 scripts/version_registry.py transform --file 'latest/latest_v1.py'
python3 scripts/version_registry.py transform --file 'nightly/nightly_v1.py'
python3 scripts/version_registry.py transform --file 'nightly/analyzer_nightly_v2.py'
python3 scripts/version_registry.py transform --file 'nightly/nightly_v2.py'
python3 scripts/version_registry.py transform --file 'tools/code-review-toolkit/.review_cache/_media_sunil-kr_storage_workspace_packages_devflow-intelligence_data_test_gadd_repo_in_workspace_test.py_b003d973c3e8da1e.json'

# Medium confidence transformations (review manually)
# python3 scripts/version_registry.py transform --file 'archive/Downloads/models.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'tools/code-review-toolkit/tests/conftest.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'tools/code-review-toolkit/src/code_review_toolkit/parallel.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/tests/conftest.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/src/cli/interactive.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/src/core/config.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/data/test_gadd_repo_in_workspace/test.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/lib/validators/preflight.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/lib/utils/queryable.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/lib/learning/learner.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-tracker/src/devflow_tracker/models.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-tracker/src/devflow_tracker/cli.py'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'preview.sh'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'nightly.sh'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'latest.sh'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/data/test_gadd_repo_in_workspace/test.sh'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/labels.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-wiki/mkdocs.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-wiki/.github/workflows/docs.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/workflows/smart-ci.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/workflows/ai-analysis.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/workflows/performance.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/workflows/ci.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/workflows/strict-ci.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/workflows/security.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/workflows/ci-lint.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/workflows/archive-proposal.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/PULL_REQUEST_TEMPLATE/standard.yml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.pre-commit-config.yaml'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'ISSUES.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'CONTRIBUTING.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'AGENTS.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'GEMINI.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'AmazonQ.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/analyze-the-Project.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/IMPROVEMENTS.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/Organization-Refactoring.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/Consolidation-Organization.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/git-workflow.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/copilot-instructions.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'archive/progressive-build/extraction/step2-extraction.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'archive/progressive-build/extraction/step1-extraction.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'archive/progressive-build/progress/STEP2.5_COMPLETE.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'tools/code-review-toolkit/README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'tools/code-review-toolkit/MAINTENANCE.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-wiki/README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/CONTRIBUTING.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-shared-tools/README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-tracker/README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-wiki/docs/code-review-improvements-progress.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-wiki/docs/index.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-wiki/docs/getting-started/quick-start.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/shared-tools/README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/docs/README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/docs/knowledge-base/patterns.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/docs/knowledge-base/guidelines.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/docs/knowledge-base/modernization.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/docs/knowledge-base/conventions.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-tracker/docs/integration.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/templates/INVITATION.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/FEAT-003-parallel-workflow-execution.deprecated.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-008-periodic-cleanup.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/SEC-001-defusedxml.deprecated.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/TEMPLATE.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/FIX-001-safety-checks-fixes.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-004-copilot-integration.md.deprecated.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/FIX-002-dashboard-cleanup.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-002-code-quality-automation.md.deprecated.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-005-recommendations.md.deprecated.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-007-lifecycle-automation.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-006-copilot-code-optimization.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-009-ai-analysis-integration.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/SEC-002-md5-fixes.deprecated.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-010-git-workflow-restoration.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-003-automation-enhancements.md.deprecated.md.deprecated.md.deprecated.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/improvements/WORKFLOW-003-proposal-archiving.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/batch_reviews/batch-general-20251023.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/sent_communications_additions/2025-10-23-reminders.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/historical/progressive-build-README.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/historical/INDEX.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/historical/GEMINI.template.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/invitations/workflow-010-copilot-discussion.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/invitations/copilot-workflow-discussion.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/invitations/workflow-006-discussion.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file '.github/ISSUE_TEMPLATE/proposal.md'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'docs/history.json'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/data/knowledge-base/kb.json'  # Simple naming, channel inferred from context
# python3 scripts/version_registry.py transform --file 'packages/devflow-intelligence/data/test_error_learner_kb/knowledge_base/errors.json'  # Simple naming, channel inferred from context

echo '✅ Transformation complete'
echo '📋 Run: python3 scripts/version_registry.py list'