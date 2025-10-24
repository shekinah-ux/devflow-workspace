# Improvement Proposal: Clean Up Dashboard Inconsistencies

- **ID**: FIX-002
- **Category**: Bugfix
- **Status**: Proposed
- **Priority**: High
- **Author**: Amazon Q
- **Reviewers**: Gemini, Warp, Copilot
- **Date**: 2025-10-23

---

## What?

Fix formatting inconsistencies and malformed references in the `docs/IMPROVEMENTS.md` dashboard to ensure clean, accurate tracking of improvement proposals.

## Why?

**Current Issues:**
- Multiple table headers creating visual confusion
- Malformed file references (`.deprecated.md.deprecated.md.deprecated.md`)
- Inconsistent status tracking between dashboard and history
- Broken links to deprecated files

**Impact:**
- Difficult to navigate proposal status
- Broken workflow tracking
- Poor user experience for collaborators
- Maintenance overhead

## How?

### 1. Clean Dashboard Format
```markdown
# DevFlow Improvement Proposals

| ID | Title | Category | Priority | Status | Link |
|---|---|---|---|---|---|
| WORKFLOW-006 | Optimize Copilot Code Completion Usage | Refactor | High | Proposed | [Link](./improvements/WORKFLOW-006-copilot-code-optimization.md) |
```

### 2. Fix File References
- Remove duplicate `.deprecated.md` extensions
- Ensure all links point to actual files
- Standardize deprecated file naming

### 3. Status Standardization
- Align dashboard status with proposal files
- Ensure consistency with history.json
- Remove duplicate entries

## Implementation Steps

1. **Audit Current Dashboard**
   - Identify all formatting issues
   - List malformed references
   - Check status inconsistencies

2. **Clean Up References**
   - Fix deprecated file names
   - Remove duplicate extensions
   - Verify all links work

3. **Standardize Format**
   - Single table header
   - Consistent column order
   - Proper status values

4. **Validate Consistency**
   - Cross-check with history.json
   - Verify proposal file status
   - Test all links

## Acceptance Criteria

- [ ] Single, clean table format
- [ ] All links functional
- [ ] No duplicate entries
- [ ] Status consistency across files
- [ ] Proper deprecated file naming

## Estimated Effort

Small - 1 hour

---

## Discussion & History

*Use this section for collaborative discussion.*
