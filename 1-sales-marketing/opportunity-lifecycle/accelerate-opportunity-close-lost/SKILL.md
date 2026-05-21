---
name: accelerate-opportunity-close-lost
description: Close a D365 opportunity as Lost with a structured reason, archive the local opportunity workspace, and post a brief "closed lost" notification to the sales-ops Teams channel. Use when an opportunity stalls or the client declines.
metadata:
  status: scaffold
  pack: sales
---

# accelerate-opportunity-close-lost

End of the line for an opportunity that didn't progress. Captures the loss reason for future analysis and archives the workspace cleanly.

## What this skill does

1. Prompt for the loss reason (structured list: budget, timing, competitor, no decision, not a fit, lost to in-house, other-with-text).
2. Capture an optional free-text post-mortem ("what would have changed the outcome?").
3. Set the D365 opportunity to Lost with the structured reason populated.
4. Move the local opportunity workspace to an `archived/` parent folder.
5. Post a brief notification to the sales-ops Teams channel.

## Inputs

```yaml
opportunity_workspace_path: string
opportunity_id: string                       # D365 opportunity GUID
loss_reason: enum                            # budget | timing | competitor | no-decision | not-a-fit | in-house | other
loss_reason_detail: string                   # required if loss_reason = other
post_mortem: string                          # optional free text
```

## Outputs

- D365 opportunity status = Lost
- Workspace moved to `archived/<client>-<opportunity>-lost-<date>/`
- Teams notification posted

## Verification

- Close a test opportunity → confirm D365 state flip, folder move, Teams post

## Status

**Scaffold** — Phase 5 priority.
