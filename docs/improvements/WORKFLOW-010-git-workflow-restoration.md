# Improvement Proposal: Restore Git-Based Workflow Features

- **ID**: WORKFLOW-010
- **Category**: Workflow Integration
- **Status**: Proposed
- **Priority**: High
- **Author**: Amazon Q
- **Reviewers**: Copilot, Gemini, Warp
- **Date**: 2025-10-23

---

## What?

Reintroduce and enhance Git-based workflow features that were lost when consolidating nested Git repositories into a single workspace repository.

## Why?

**Lost Capabilities:**
- Individual project Git histories
- Per-project branching strategies
- Granular commit tracking
- Project-specific Git hooks
- Independent versioning

**Impact:**
- Loss of development history context
- Reduced granular change tracking
- Missing project-specific automation
- Weakened CI/CD integration

## How?

### 1. Git Workflow Restoration

**Workspace-Level Git Features:**
```bash
# Enhanced Git aliases and shortcuts
git config alias.workspace-status "status --porcelain=v1"
git config alias.package-diff "diff --name-only packages/"
git config alias.smart-commit "commit -m"
```

**Project-Specific Tracking:**
```bash
# Track changes by package
git log --oneline packages/devflow-intelligence/
git log --oneline tools/code-review-toolkit/
```

### 2. Enhanced Git Hooks

**Pre-commit Hooks:**
```bash
#!/bin/bash
# .git/hooks/pre-commit
# Run package-specific validations
make lint-package PACKAGE=$1
make test-package PACKAGE=$1
```

**Commit Message Templates:**
```
[PACKAGE] Brief description

- Detailed change description
- Impact on other packages
- Related proposal ID: WORKFLOW-XXX

Co-authored-by: [AI Assistant]
```

### 3. Branching Strategy

**Feature Branches:**
```bash
# Package-specific feature branches
git checkout -b feat/devflow-intelligence/new-feature
git checkout -b fix/code-review-toolkit/bug-fix
git checkout -b workflow/WORKFLOW-010-implementation
```

**Integration Workflow:**
```bash
# Cross-package change coordination
git checkout -b integration/multi-package-update
# Make changes across packages
# Test integration
# Merge with proper documentation
```

### 4. Git-Based Automation

**Automated Change Detection:**
```python
def detect_package_changes():
    """Detect which packages changed in current commit."""
    result = subprocess.run(['git', 'diff', '--name-only', 'HEAD~1'], 
                          capture_output=True, text=True)
    changed_files = result.stdout.strip().split('\n')
    
    packages = set()
    for file in changed_files:
        if file.startswith('packages/'):
            package = file.split('/')[1]
            packages.add(package)
    
    return packages
```

**Smart CI Triggers:**
```yaml
# .github/workflows/smart-ci.yml
name: Smart CI
on: [push, pull_request]
jobs:
  detect-changes:
    runs-on: ubuntu-latest
    outputs:
      packages: ${{ steps.changes.outputs.packages }}
    steps:
      - uses: actions/checkout@v3
      - name: Detect package changes
        id: changes
        run: python scripts/detect_changes.py
  
  test-packages:
    needs: detect-changes
    strategy:
      matrix:
        package: ${{ fromJson(needs.detect-changes.outputs.packages) }}
    runs-on: ubuntu-latest
    steps:
      - name: Test ${{ matrix.package }}
        run: make test-package PACKAGE=${{ matrix.package }}
```

## Implementation Components

### 1. Git Configuration
```bash
# scripts/setup_git_workflow.sh
#!/bin/bash
# Configure workspace Git settings
git config core.hooksPath .githooks
git config commit.template .gitmessage
git config branch.autosetupmerge always
```

### 2. Enhanced Git Scripts
```python
# scripts/git_workflow_manager.py
class GitWorkflowManager:
    def setup_hooks(self):
        """Install enhanced Git hooks."""
        pass
    
    def create_feature_branch(self, package, feature):
        """Create package-specific feature branch."""
        pass
    
    def smart_merge(self, branch):
        """Merge with package impact analysis."""
        pass
```

### 3. Package-Aware Git Tools
```bash
# Enhanced git commands
git-package-log() {
    git log --oneline "packages/$1/"
}

git-package-status() {
    git status "packages/$1/"
}

git-cross-package-impact() {
    # Analyze cross-package dependencies
    python scripts/analyze_package_impact.py
}
```

## Restored Features

### 1. Granular History Tracking
- Package-specific change logs
- Cross-package impact analysis
- Detailed commit attribution
- Change impact visualization

### 2. Enhanced Branching
- Package-aware branch naming
- Feature isolation strategies
- Integration branch workflows
- Conflict resolution automation

### 3. Automated Workflows
- Package-specific CI/CD
- Smart test execution
- Automated impact analysis
- Cross-package validation

## Acceptance Criteria

- [ ] Package-specific Git tracking
- [ ] Enhanced Git hooks and automation
- [ ] Smart branching strategies
- [ ] Cross-package impact analysis
- [ ] Automated CI/CD optimization
- [ ] Git workflow documentation
- [ ] Migration from old Git histories

## Estimated Effort

Medium - 4-6 hours

## Migration Strategy

1. **Analyze Lost Capabilities**
   - Audit previous Git workflows
   - Identify critical missing features
   - Prioritize restoration efforts

2. **Implement Core Features**
   - Set up enhanced Git configuration
   - Install package-aware hooks
   - Create workflow scripts

3. **Restore Automation**
   - Update CI/CD pipelines
   - Implement smart change detection
   - Add cross-package validation

4. **Documentation & Training**
   - Update Git workflow docs
   - Create usage examples
   - Train team on new workflows

---

## Discussion & History

*Use this section for collaborative discussion.*
