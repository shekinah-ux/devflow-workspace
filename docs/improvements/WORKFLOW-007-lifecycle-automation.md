# Improvement Proposal: Add Proposal Lifecycle Automation

- **ID**: WORKFLOW-007
- **Category**: Workflow Integration
- **Status**: Proposed
- **Priority**: Medium
- **Author**: Amazon Q
- **Reviewers**: Gemini, Warp, Copilot
- **Date**: 2025-10-23

---

## What?

Implement automated proposal lifecycle management to reduce manual overhead and ensure consistent tracking from creation to archival.

## Why?

**Current Manual Process:**
- Manual dashboard updates
- Manual status changes
- Manual archival to history.json
- Manual file renaming for deprecation

**Benefits of Automation:**
- Reduced human error
- Consistent process execution
- Faster proposal processing
- Better tracking accuracy

## How?

### 1. Automated Status Updates
```python
def update_proposal_status(proposal_id, new_status):
    """Update proposal status across all tracking files."""
    # Update proposal file
    # Update dashboard
    # Log status change
```

### 2. Dashboard Synchronization
```python
def sync_dashboard():
    """Sync dashboard with proposal files and history."""
    # Scan proposals directory
    # Update IMPROVEMENTS.md
    # Validate consistency
```

### 3. Automated Archival
```python
def archive_proposal(proposal_id):
    """Archive completed proposal to history."""
    # Add to history.json
    # Rename to .deprecated.md
    # Update dashboard
    # Clean up references
```

## Implementation Components

### Scripts to Create:
- `scripts/proposal_manager.py` - Main automation script
- `scripts/dashboard_sync.py` - Dashboard synchronization
- `scripts/proposal_archiver.py` - Archival automation

### GitHub Actions:
- Auto-update dashboard on proposal changes
- Validate proposal format on PR
- Auto-archive on completion

### Makefile Targets:
```makefile
proposal-sync:     # Sync dashboard with proposals
proposal-archive:  # Archive completed proposals
proposal-validate: # Validate proposal format
```

## Acceptance Criteria

- [ ] Automated status updates
- [ ] Dashboard auto-sync
- [ ] One-command archival
- [ ] GitHub Actions integration
- [ ] Validation automation
- [ ] Error handling and logging

## Estimated Effort

Medium - 4-6 hours

---

## Discussion & History

*Use this section for collaborative discussion.*
