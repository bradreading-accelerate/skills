---
name: accelerate-d365-create-order
description: Create the Contract/Order record in D365 from a signed SOW and the source opportunity data. Uses the OOTB salesorder entity. Sets order header (account, dates, term), line items via the OOTB salesorderdetail entity, attaches the price list, and links back to the opportunity. Use as the first step of the accelerate-win-stage routine.
metadata:
  status: scaffold
  pack: delivery
---

# accelerate-d365-create-order

Creates the D365 Order that anchors the rest of the delivery-side bookkeeping. Always pulls source data from the opportunity record + the executed SOW.

## Entity model

- **Order**: OOTB `salesorder`
- **Order lines**: OOTB `salesorderdetail`
- **Linked to**: OOTB `opportunity` (originating), `pricelevel` (price list)
- **Has many children**: custom POs (see `accelerate-d365-create-po`)

## What this skill does

1. Read the opportunity record (account, contact, agreed fee structure, term, products).
2. Parse the executed SOW for any deltas vs the opportunity (pricing/term shifts during contracting are common).
3. Create the `salesorder` with header populated from opportunity + SOW deltas.
4. Create `salesorderdetail` lines matching the SOW deliverables.
5. Attach the price list (call `accelerate-d365-price-list` or pass through the price list ID if already resolved).
6. Link the order back to the originating opportunity (`opportunityid` lookup on salesorder).
7. Present the draft for James to review before commit.

## Inputs

```yaml
opportunity_workspace_path: string
opportunity_id: string                       # D365 opportunity GUID
executed_sow_path: string                    # path to signed SOW PDF
price_list_id: string                        # optional; if missing, accelerate-d365-price-list resolves it
```

## Outputs

- D365 `salesorder` record (drafted, awaiting commit)
- D365 `salesorderdetail` line records (drafted, awaiting commit)
- `.bootstrap-state.json` entry: `order_id`, `order_created_at`, `order_line_ids: [...]`

## Reusable patterns

- D365 connectivity + schema discovery: `accelerate-d365-opportunity`
- Read-then-draft-then-commit gate

## Verification

- Run against a test opportunity + sample SOW → confirm salesorder + details committed with correct lines, price list, and opportunity linkage

## Status

**Scaffold** — Phase 5. OOTB entity confirmed.
