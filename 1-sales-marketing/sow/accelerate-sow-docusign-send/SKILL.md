---
name: accelerate-sow-docusign-send
description: Send a reviewed client SOW to DocuSign for e-signature by the client director and James Diekman. Uses JWT-authenticated REST API calls and invisible anchor tokens to place signature/date fields. Defaults to DocuSign sandbox; flippable to production via env var. Use when an SOW has passed internal review and is ready to go to the client.
metadata:
  status: scaffold
  pack: sales
---

# accelerate-sow-docusign-send

The client-SOW equivalent of `contract-docusign-send`. Routes a reviewed SOW to DocuSign for execution by the client signatory + James.

## What this skill does

1. Verify the SOW has passed `accelerate-sow-internal-review` (look for the verdict file).
2. Identify signers: client director (name + email from the opportunity record), James Diekman (jdiekman@gmail.com).
3. Authenticate to DocuSign via JWT (sandbox by default, prod via env flip).
4. Create the envelope, attach the SOW PDF, place signature/date fields at the embedded anchor tokens.
5. Send.
6. Save the envelope ID and tracking link into the opportunity workspace; post a Teams notification.

## Inputs

```yaml
opportunity_workspace_path: string
sow_path: string                             # .pdf preferred
client_signer:
  name: string
  email: string
  title: string                              # optional
james_signer_email: string                   # defaults to jdiekman@gmail.com
docusign_env: enum                           # sandbox | production
```

## Outputs

- DocuSign envelope sent
- `sow/<client>-docusign-envelope.json` (envelope ID, tracking link, signer list)
- Teams notification posted to the opportunity's Sales channel

## Reusable patterns

- JWT auth + anchor-token field placement: `C:\Dev\skills\contract-docusign-send\SKILL.md`
- Same env-flip pattern (sandbox vs production via env var)
- Different anchors than the contractor template — the SOW template needs its own anchor token set

## Dependencies (open questions)

- The commercial and government SOW templates need DocuSign anchor tokens embedded — same approach as the contractor agreement template

## Verification

- Send a test SOW to a sandbox signer → confirm envelope created, fields placed at anchors, signers receive email
- Confirm post-send notification appears in the Teams Sales channel

## Status

**Scaffold** — Phase 3 priority.
