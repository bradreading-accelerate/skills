---
name: accelerate-sow-government
description: Fill-out assistant for client-supplied government contracts — ingest the agency template (PDF or .docx), extract fillable fields, populate from D365 opportunity data and our standard service descriptors, then run a clause-by-clause flag pass against our standard SOW to surface deltas and risk for human review. Use when a government client mandates their own template.
metadata:
  status: scaffold
  pack: sales
---

# accelerate-sow-government

Government contracts are the messy hybrid path: sometimes the client provides a panel/head-agreement template we must use, sometimes they accept our SOW. This skill handles the "must use their template" case — fills it out AND flags clause deltas vs our standard.

## What this skill does

1. **Ingest the client template** (PDF or `.docx`) — OCR if scanned, extract structure.
2. **Identify fillable fields** — parties, ABN, scope, fees, term, schedule, deliverables, special conditions, signatories.
3. **Populate from D365 + our standard data** — fill what we can, flag what we can't (asks for human input).
4. **Clause delta pass** — compare every substantive clause against our standard Accelerate Tech commercial SOW:
   - Indemnity and liability caps
   - IP ownership
   - Termination rights
   - Payment terms
   - Variation / scope-change process
   - Confidentiality
   - Insurance requirements
5. **Produce a risk report** — 🔴/🟡/🟢 severity per clause delta, mirroring `contractor-agreement-review`'s output format.
6. **Output the filled template** + the risk report side-by-side for James's review.

## Inputs

```yaml
opportunity_workspace_path: string
opportunity_id: string                  # D365 opportunity GUID
client_template_path: string            # PDF or .docx
known_special_conditions: [string]      # any non-standard terms agreed verbally
```

## Outputs

- `sow/<client>-gov-sow-filled.docx` (the agency template with our data populated)
- `sow/<client>-gov-sow-risk-report.docx` (clause-by-clause delta vs our standard, with severity flags)
- `sow/<client>-gov-sow-unfilled-fields.md` (any fields the skill couldn't populate, requesting human input)

## Reusable patterns

- Severity-flag report format: mirror `C:\Dev\skills\contractor-agreement-review\SKILL.md`
- PDF/docx ingestion: pattern from `contractor-agreement-review`
- D365 read: `accelerate-d365-opportunity` pattern

## Verification

- Test against a known-good past gov contract — confirm fills are accurate and risk report flags the right clauses
- Test against an unfamiliar gov template — confirm unfilled-fields report is honest about gaps

## Status

**Scaffold** — Phase 4 priority.
