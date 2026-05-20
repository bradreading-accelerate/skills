---
name: accelerate-d365-create-project
description: Create the Project record in D365 (CRM-side) for a won opportunity using the OOTB msdyn_project entity. Links to the Account, salesorder, and Opportunity. Captures project name, PM, kickoff date, target end date, and stage. Use as part of the accelerate-win-stage routine after the Order is created.
metadata:
  status: scaffold
  pack: delivery
---

# accelerate-d365-create-project

CRM-side project record using OOTB Project Operations entity. Sister to `accelerate-go-create-project` (which writes to the internal GO app for timesheeting).

## Entity model

- **Project**: OOTB `msdyn_project` (D365 Project Operations)
- **Linked to**: `account`, `salesorder` (the Order created earlier), `opportunity`

## What this skill does

1. Generate the project record from opportunity + order data.
2. Set PM, kickoff date, target end date, project stage (default: Initiate).
3. Link to Account, Order, and Opportunity.
4. Present a draft for review before commit.

## Inputs

```yaml
opportunity_workspace_path: string
opportunity_id: string
order_id: string
project_name: string                         # defaults to opportunity name
pm_email: string                             # defaults to opportunity owner
kickoff_date: date
target_end_date: date
```

## Outputs

- D365 `msdyn_project` record (drafted, awaiting commit)
- `.bootstrap-state.json` entry: `d365_project_id`

## Reusable patterns

- D365 connectivity: `accelerate-d365-opportunity`

## Status

**Scaffold** — Phase 5. OOTB entity confirmed.
