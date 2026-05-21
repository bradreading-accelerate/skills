---
name: accelerate-d365-price-list
description: Attach an existing OOTB pricelevel (price list) to a D365 salesorder, or create a new pricelevel when the deal needs bespoke pricing. Pulls rates from the opportunity / SOW. Use as the second step of the accelerate-win-stage routine, after the Order is created.
metadata:
  status: scaffold
  pack: delivery
---

# accelerate-d365-price-list

Handles the price-list side of the win-stage CRM bookkeeping. Most deals attach an existing standard price list; some need a new one.

## Entity model

- **Price list**: OOTB `pricelevel`
- **Price list items**: OOTB `productpricelevel`
- **Linked from**: `salesorder.pricelevelid`

## What this skill does

1. Check whether the order's rates match an existing standard price list (lookup against the configured catalogue of standard lists).
2. If yes: attach by setting `salesorder.pricelevelid`.
3. If no: create a new `pricelevel` with `productpricelevel` rows matching the SOW rates, then attach.
4. Present the draft for review before commit.

## Inputs

```yaml
opportunity_workspace_path: string
order_id: string                             # D365 salesorder GUID, from accelerate-d365-create-order
rate_overrides: [object]                     # optional explicit rates if not derivable from SOW
```

## Outputs

- Price list either attached (existing) or created + attached
- `.bootstrap-state.json` entry: `price_list_id`, `price_list_strategy: existing | new`

## Open questions

- The catalogue of standard price list IDs / names (confirm with James before first run)
- Whether `productpricelevel` rows reference products by ID or by name (likely ID — confirm via schema discovery)

## Reusable patterns

- D365 schema discovery + connectivity: `accelerate-d365-opportunity`

## Status

**Scaffold** — Phase 5. OOTB entities confirmed.
