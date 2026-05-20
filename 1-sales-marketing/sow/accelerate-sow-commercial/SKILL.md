---
name: accelerate-sow-commercial
description: Fill the Accelerate Tech 2026 commercial SOW Word template (live on SharePoint) from the D365 opportunity data — parties, ABN, scope, fees, schedule, payment terms, assumptions. Output is a draft SOW .docx in the opportunity's local sow/ folder and uploaded to the SharePoint sales folder, ready for internal review. Use when an opportunity progresses past the proposal walkthrough and we need to draft the commercial SOW.
metadata:
  status: scaffold
  pack: sales
---

# accelerate-sow-commercial

Fills the Accelerate Tech 2026 commercial SOW Word template from D365 opportunity data.

## Template location

The 2026 SOW template lives on SharePoint:

```
https://acceleratetechau.sharepoint.com/:w:/g/IQALZZCnuXveT7hVE8CVWiQeAV3RdLvqsrcCxm5vbMmBbSQ?e=gNJ4qX
```

The skill resolves this sharing link via Graph (`/shares/{encodedShareId}/driveItem`), downloads the latest version each run (so template updates flow automatically), then fills the local copy. The original on SharePoint is never modified.

## What this skill does

1. **Resolve and download the 2026 SOW template** via Graph from the sharing link.
2. **Read D365 opportunity** for: client legal entity, ABN, primary contact, agreed fee structure, term, scope summary.
3. **Read the opportunity workspace** for: detailed scope statement, assumptions, exclusions, deliverables, schedule (typically authored into `sow/scope-input.md`).
4. **Fill the template** using anchor tokens — same approach as `contract-docusign-send`. Invisible anchor markers in the template document get replaced with the data values.
5. **Output**:
   - Save filled `.docx` to `<opportunity-workspace>/sow/<client>-commercial-sow-draft-<date>.docx`
   - Upload a copy to the opportunity's SharePoint sales folder (via Graph)
6. **Self-check** — every anchor token replaced; no leftover placeholders (`{{client}}`, `<TBD>`); party block consistent between body and execution page; numbered clauses + cross-references resolve.

## Inputs

```yaml
opportunity_workspace_path: string
opportunity_id: string                  # D365 opportunity GUID
client_legal_entity: string             # override if differs from D365
day_rate_or_fixed:
  type: enum                            # time-and-materials | fixed-price
  value: number
term_weeks: int
payment_terms: enum                     # net-14 | net-30 | milestone
assumptions: [string]
exclusions: [string]
upload_to_sharepoint: bool              # default true
```

## Outputs

- `sow/<client>-commercial-sow-draft-<date>.docx` (local)
- Same file uploaded to the opportunity's SharePoint sales folder
- `sow/<client>-commercial-sow-source-data.json` — the data used for the fill, for audit
- Self-check report — pass / fail per anchor, listing any unresolved tokens

## Anchor token requirement on the template

The 2026 SOW template must contain anchor tokens at every fillable location (e.g., `\at_client_legal_entity` placed in white text or zero-width form). On first integration, the skill will inventory the template and surface any expected anchors that are missing — James adds them once to the template on SharePoint, and the skill works for all future opportunities.

## Reusable patterns

- Anchor-token fill: `C:\Dev\skills\contract-docusign-send\SKILL.md`
- Word document manipulation: `C:\Dev\skills\0-organisational\writing\word-doc\SKILL.md`
- D365 read: `accelerate-d365-opportunity` connectivity
- Graph sharing-link resolution: `/shares/{id}/driveItem` then `/me/drive/items/{itemId}/content` to download

## Verification

- First run: inventory template anchors, generate a sample fill with TestCo data, James reviews and patches any missing anchors on the SharePoint template
- Subsequent runs: confirm SOW generates with no unresolved tokens; spot-check fields against the D365 source

## Status

**Scaffold** — Phase 3. Template path resolved; anchor-token audit is the first implementation task.
