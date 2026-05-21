---
name: accelerate-go-create-project
description: Create the project in the internal Accelerate Tech app GO via direct database write. Sets project code, client, PM, allocated team members, day rates, and budget. This is the system of record for project tracking and timesheeting. Use as part of the accelerate-win-stage routine after the D365 Order is created.
metadata:
  status: scaffold
  pack: delivery
---

# accelerate-go-create-project

Writes the project into GO — the internal Accelerate Tech app that handles project tracking and timesheeting. Direct DB write (no API yet).

## What this skill does

1. Connect to the GO database using the configured connection string.
2. Insert the project record with project code, client, PM, kickoff/end dates, budget.
3. Insert team-member allocations with per-person day rates from the opportunity record.
4. Verify the project is visible in GO (read-after-write check).
5. Surface the GO project ID for downstream skills (timesheet-notify, close-won).

## Inputs

```yaml
opportunity_workspace_path: string
opportunity_id: string
project_code: string                         # generated or supplied
project_name: string
pm_email: string
kickoff_date: date
target_end_date: date
budget_amount: number
team_allocations:
  - email: string
    day_rate: number
    allocation_pct: int                      # 0–100
```

## Outputs

- GO project record created
- GO team allocations inserted
- `.bootstrap-state.json` entry: `go_project_id`, `go_project_code`

## Open questions

- GO DB connection string + driver (SQL Server? PostgreSQL? Other?)
- Project table schema + team allocation table schema
- How project codes are generated (sequence? client-prefixed? manual?)

## Reusable patterns

- Direct DB write: this will need a Python script with a parameterised connection — the skill SKILL.md sketches behaviour, the script lives in a `scripts/` subfolder

## Status

**Scaffold** — Phase 5 priority. Blocked on GO DB access details.
