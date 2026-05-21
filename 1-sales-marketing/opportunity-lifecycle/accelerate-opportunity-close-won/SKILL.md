---
name: accelerate-opportunity-close-won
description: Close a D365 opportunity as Won — flip status, link the project record(s) created during win-stage, archive the sales workspace, and post the "closed won" notification. Called as the final step of the accelerate-win-stage routine; can also be invoked standalone if the routine was interrupted.
metadata:
  status: scaffold
  pack: delivery
---

# accelerate-opportunity-close-won

The final step in the sales process. Confirms the win in D365 and finalises the link between sales and delivery records.

## What this skill does

1. Verify all upstream win-stage steps completed (Order, Project, GO project) — these should already exist before this skill runs.
2. Set the D365 opportunity to Won.
3. Link the D365 Project record to the Opportunity (so reporting can trace deal → project).
4. Update the opportunity workspace `CLAUDE.md` to reflect the final state and link to the project workspace.
5. Post the "closed won" notification to the sales-ops Teams channel — adaptive card with deal value, term, PM, link to the new project channel.

## Inputs

```yaml
opportunity_workspace_path: string
opportunity_id: string                       # D365 opportunity GUID
d365_project_id: string                      # created earlier by accelerate-d365-create-project
go_project_id: string                        # created earlier by accelerate-go-create-project
deal_value: number                           # for the celebration message
```

## Outputs

- D365 opportunity status = Won
- D365 opportunity ↔ project linkage saved
- Teams notification posted
- Workspace `CLAUDE.md` finalised

## Verification

- Close a test opportunity won → confirm state flip, linkage, Teams card

## Status

**Scaffold** — Phase 5 priority.
