---
name: accelerate-teams-project-provision
description: Create the project Microsoft Teams channel via the Graph API, add the PM + team members as owners/members, and copy the executed SOW, signed PO, and key reference docs from the sales channel into the new project channel's Files area. Use as part of the accelerate-win-stage routine.
metadata:
  status: scaffold
  pack: delivery
---

# accelerate-teams-project-provision

Provisions the project-side collaboration space in Microsoft Teams — separate from the sales channel created at bootstrap time.

## What this skill does

1. Decide team vs channel:
   - **Default**: create a new private channel inside the existing "Accelerate — Projects" Team (configurable).
   - **Alternative**: create a new Team for large engagements (flag-controlled).
2. Add PM as owner; add allocated team members from the GO project record.
3. Copy the executed SOW, signed PO, and any reference docs (proposal, discovery notes) from the sales channel's Files area into the project channel's Files area.
4. Pin the executed SOW to the channel for easy reference.
5. Post a welcome card to the project channel: project name, PM, kickoff date, key links.

## Inputs

```yaml
opportunity_workspace_path: string
sales_channel_id: string                     # from accelerate-opportunity-bootstrap
project_name: string
project_code: string
pm_email: string
team_member_emails: [string]
executed_sow_path: string
po_pdf_path: string                          # optional
create_new_team: bool                        # default false
```

## Outputs

- New Teams channel (or team) with members added
- Files copied
- Welcome card posted
- `.bootstrap-state.json` entry: `project_team_id`, `project_channel_id`

## Open questions

- Existing "Projects" Team ID (or confirm the convention)
- Channel naming convention (`<ProjectCode> — <Client>`?)
- Default Files folder structure to provision

## Reusable patterns

- Microsoft Graph API: shared util with `accelerate-opportunity-bootstrap` for team/channel/file operations

## Status

**Scaffold** — Phase 5 priority.
