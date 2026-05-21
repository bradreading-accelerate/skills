---
name: accelerate-go-timesheet-notify
description: Notify project team members that their GO timesheet allocation is live — send a Teams direct message (or email fallback) with the project code, allocation percentage, day rate, and a link to the GO timesheet entry screen. Use as the final notification step of the accelerate-win-stage routine.
metadata:
  status: scaffold
  pack: delivery
---

# accelerate-go-timesheet-notify

Tells the project team "you're now on this project — start timesheeting against it". Closes the loop between sales and delivery.

## What this skill does

1. Read the team allocations from the GO project record (created by `accelerate-go-create-project`).
2. For each allocated team member, send a Teams DM (via Graph) or email with:
   - Project code + name
   - Their allocation percentage and day rate
   - Kickoff date
   - Link to the GO timesheet entry screen for the project
3. Record acknowledgements (read receipts where available).

## Inputs

```yaml
go_project_id: string                        # from accelerate-go-create-project
project_name: string
project_code: string
kickoff_date: date
```

## Outputs

- Teams DMs / emails sent to each allocated team member
- `.bootstrap-state.json` entry: `timesheet_notify_sent_at`, `notified_user_emails`

## Open questions

- Preferred channel: Teams DM (via Graph `chats/{chatId}/messages`) vs Teams channel post vs email?
- GO timesheet entry URL pattern

## Reusable patterns

- Microsoft Graph for Teams DM send

## Status

**Scaffold** — Phase 5 priority.
