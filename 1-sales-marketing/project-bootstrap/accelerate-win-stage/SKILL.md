---
name: accelerate-win-stage
description: Orchestrate the post-signature win sequence in one command — file the executed SOW, run the seven win-stage CRM/GO/Teams skills in order, swap the sales pack for the delivery pack inside the opportunity workspace, post the project-live notification, and close the D365 opportunity as Won. Triggered when a signed SOW lands.
metadata:
  status: scaffold
  routine: true
  pack: sales
---

# accelerate-win-stage

Orchestrates the right-hand side of the non-RFP sales flow — from "fully executed SOW in hand" through to "delivery team timesheeting into a live project". After this routine runs, the opportunity is closed-won in D365, the delivery pack is loaded in the workspace, and the project team has been notified.

## What this routine does (in order)

1. **Validate inputs** — opportunity workspace path, path to the fully executed SOW PDF, PO number (optional).
2. **File the executed SOW** in the workspace's `executed/` folder and in the Sales Teams channel's Files area (via Graph).
3. **Purchase Order branch** — if a PO is provided, call `accelerate-d365-create-po`; otherwise note "PO not yet received" and proceed with the order anyway.
4. **Run the win-stage skills in order** (each is a separate, individually-callable skill — this routine is just the chain):
   1. `accelerate-d365-create-order` — Contract/Order record in D365
   2. `accelerate-d365-price-list` — attach or create the price list
   3. `accelerate-d365-create-po` (if PO supplied)
   4. `accelerate-go-create-project` — direct DB write to GO
   5. `accelerate-teams-project-provision` — project Teams channel + copy docs (via Graph)
   6. `accelerate-d365-create-project` — project record in D365 CRM
   7. `accelerate-go-timesheet-notify` — notify project team members
   8. `accelerate-opportunity-close-won` — flip D365 opportunity to Won and link the project record
5. **Pack swap inside the opportunity workspace**:
   - Move `.claude/skills/` (the sales pack) to `.claude/skills-sales-archive/` for reference.
   - Create a fresh `.claude/skills/` and copy the delivery pack from `C:\Dev\skills\manifests\delivery-pack.json`.
   - Update `CLAUDE.md` at the workspace root to reflect "Stage: Delivery" with delivery-pack skill list.
6. **Post the project-live notification** to the project Teams channel — adaptive card with project name, kickoff date, PM, links to D365 project record and GO project record.

## Inputs

```yaml
opportunity_workspace_path: string          # required (the folder created by accelerate-opportunity-bootstrap)
executed_sow_path: string                   # required (path to signed SOW PDF)
po_number: string                           # optional
project_owner_email: string                 # defaults to opportunity owner
project_team_emails: [string]               # who should be notified for timesheeting
project_kickoff_date: date                  # optional, defaults to today + 5 business days
```

## Outputs

- Signed SOW filed locally and in Teams
- D365 records: Order, Price List link, PO (if applicable), Project, Opportunity = Won
- GO records: Project created with team members allocated for timesheeting
- New project Teams channel with docs copied
- Delivery pack live in the workspace's `.claude/skills/`; sales pack archived
- Teams notification posted

## Failure handling

- Each step is idempotent and re-runnable. A `--from-step N` flag should let James resume after a transient failure.
- Steps that hit external systems (D365, Graph, GO DB) should write a state file in the workspace (`.bootstrap-state.json`) so re-runs can detect what's already done.

## Dependencies (open questions)

- All D365 win-stage entity confirmations (see plan's open questions list)
- GO DB connection + project/timesheet table schemas
- Project Teams channel template (private vs public, default members, document library structure)

## Reusable patterns

- D365 connectivity: reuse the `accelerate-d365-opportunity` env setup
- Teams provisioning via Graph: shared with `accelerate-opportunity-bootstrap`
- Manifest reader: shared utility with `accelerate-opportunity-bootstrap` — implement once, used by both routines

## Verification

- Dry-run mode prints planned actions without writing to D365, GO, or Teams.
- End-to-end test on a TestCo workspace that was bootstrapped earlier.

## Status

**Scaffold** — declares intent and step order. Implementation pending the eight underlying win-stage skills and resolution of the dependency questions.
