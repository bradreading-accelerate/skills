---
name: accelerate-d365-create-po
description: Create a Purchase Order record (and its line items) in D365 using the Accelerate Tech custom PO entity. Parent record is the OOTB salesorder created by accelerate-d365-create-order — one Order can have many POs, and each PO has its own line items. Use as part of the accelerate-win-stage routine when a PO is received, and re-invoke for any subsequent POs against the same Order.
metadata:
  status: scaffold
  pack: delivery
---

# accelerate-d365-create-po

Records a client Purchase Order in D365. POs sit under an Order (1 Order → N POs), and each PO has its own line items (1 PO → N PO Line Items).

## Entity model

- **Parent**: `salesorder` (OOTB D365 Sales)
- **PO entity**: custom — likely `at_purchaseorder` (confirm prefix on first run via schema discovery)
- **PO Line Items entity**: custom — likely `at_purchaseorderlineitem`

Schema discovery (using the pattern from `accelerate-d365-opportunity`) confirms the exact entity logical names and field schema on first run.

## What this skill does

1. Validate the parent `salesorder` exists (created by `accelerate-d365-create-order`).
2. Capture PO details: number, amount, validity dates, billing contact, line items.
3. Create the PO record (custom entity) linked to the parent `salesorder`.
4. Create the PO line items (custom child entity) linked to the new PO.
5. Save the PO PDF to the opportunity workspace's `executed/` folder AND upload to the SharePoint sales folder.
6. Present a draft for review before commit (per the standard "never auto-commit" gate).
7. Idempotent: if called again with the same PO number against the same Order, detect and skip rather than duplicate.

## Inputs

```yaml
opportunity_workspace_path: string
order_id: string                             # GUID of the parent salesorder
po_number: string                            # client's PO number
po_amount: number                            # total ex-GST
po_validity_end_date: date
po_pdf_path: string                          # path to the client-issued PO PDF
billing_contact:
  name: string
  email: string
line_items:
  - description: string
    quantity: number
    unit_price: number
    line_total: number                       # derivable but stored for audit
```

## Outputs

- D365 PO record (drafted, awaiting commit)
- D365 PO Line Items (drafted, awaiting commit)
- PO PDF filed locally + uploaded to SharePoint sales folder
- `.bootstrap-state.json` entry: `po_id`, `po_number`, `po_line_item_ids: [...]`

## Reusable patterns

- Custom-entity discovery + write: extend the `accelerate-d365-opportunity` connectivity pattern
- SharePoint upload: shared util with bootstrap (Graph `Files.ReadWrite.All`)

## Open questions (narrowed)

- Confirm exact custom entity logical names + key field schema (PO number, parent lookup, line item parent lookup) — resolves on first schema discovery run

## Verification

- Run against a test salesorder with a sample PO + 3 line items → confirm PO + line items committed and parented correctly
- Run again with same PO number → confirm idempotent skip

## Status

**Scaffold** — Phase 5. Custom entity model confirmed.
