#!/usr/bin/env bash
set -euo pipefail

# Usage: scripts/setup_git_workflow.sh
# Sets up workspace git configuration and installs sample hooks

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT_DIR"

echo "Setting git core.hooksPath to .githooks"
git config core.hooksPath .githooks

if [ ! -d .githooks ]; then
  mkdir -p .githooks
fi

if [ -f .githooks/pre-commit.sample ]; then
  cp .githooks/pre-commit.sample .githooks/pre-commit
  chmod +x .githooks/pre-commit
  echo "Installed sample pre-commit hook"
else
  echo "No sample pre-commit hook found at .githooks/pre-commit.sample"
fi

if [ ! -f .gitmessage ]; then
  cat > .gitmessage <<'EOF'
[PACKAGE] Short description

- Detailed description
- Related: WORKFLOW-010
EOF
  git config commit.template .gitmessage
  echo "Installed commit message template .gitmessage"
fi

echo "Git workflow setup complete."
