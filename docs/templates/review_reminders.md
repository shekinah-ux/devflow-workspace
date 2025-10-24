# Review Reminder Templates & Follow-up

## Short Slack/DM variants

WORKFLOW-006 (Slack/DM):
"Reminder: Please review WORKFLOW-006 (Optimize Copilot completions). Add comments in docs/improvements/WORKFLOW-006-copilot-code-optimization.md — feedback needed in 2–3 days. Thanks!"

WORKFLOW-010 (Slack/DM):
"Reminder: Please review WORKFLOW-010 (Restore Git workflows). Focus on package-aware Git strategies and CI triggers. Add comments in docs/improvements/WORKFLOW-010-git-workflow-restoration.md — feedback needed in 2–3 days. Thanks!"

## Follow-up reminder (send if no response after 3 days)

Subject: Follow-up — Review request pending for WORKFLOW-{ID}

Hi {Name},

Just following up on the review request for WORKFLOW-{ID} — "{Title}". We haven't yet received feedback. Could you please take a look and add any comments in the proposal's "Discussion & History" section: {proposal_path}

Requested actions:
- Brief thumbs-up or quick comment on feasibility/priority
- Any blocking concerns or suggested changes

If you need more time, reply with ETA and we'll adjust the schedule.

Thanks — Amazon Q

## Automation note
- I can add a small script or GitHub Action that: (a) checks `docs/improvements/` proposals for open review invitations, (b) waits 3 days, and (c) posts a follow-up entry to `docs/sent_communications.md` or pings reviewers via configured channels. Let me know if you want that automated and which channel (Slack/email/GitHub) to use.
