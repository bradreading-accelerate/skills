---
name: accelerate-sow-internal-review
description: Pre-signature review of a client-bound SOW or contract — verify parties, ABNs, day rate, term, scope, schedule, dates, internal cross-reference integrity, and execution-page consistency. Produce a structured .docx review report with 🔴/🟡/🟢 severity flags. Use after the SOW is drafted (commercial or government path) and before it goes to DocuSign.
metadata:
  status: scaffold
  pack: sales
---

# accelerate-sow-internal-review

The internal QA gate before any SOW leaves Accelerate Tech for client signature. Parallel to `contractor-agreement-review` but pointed at client-bound SOWs instead of contractor agreements.

## What this skill does

1. Load the draft SOW (PDF or `.docx`).
2. Cross-check against the D365 opportunity record:
   - Client legal entity name + ABN matches
   - Day rate / fixed price matches what's been agreed
   - Term and dates match
   - Scope summary aligns with the opportunity scope
3. Internal integrity checks:
   - Every cross-reference, schedule reference, and numbered clause resolves
   - Party block in the body matches the execution page
   - No leftover template placeholders
   - Schedule attachments present and complete
4. Produce a review report with 🔴 (must-fix) / 🟡 (concern) / 🟢 (clean) flags, in `.docx` format suitable for sharing with internal reviewers.
5. Gate verdict: "Ready for DocuSign" or "Fixes required".

## Inputs

```yaml
opportunity_workspace_path: string
opportunity_id: string                       # D365 opportunity GUID
sow_path: string                             # path to draft SOW
sow_type: enum                               # commercial | government
```

## Outputs

- `sow/<client>-sow-internal-review.docx`
- `sow/<client>-sow-review-verdict.md`

## Reusable patterns

- Mirror `C:\Dev\skills\contractor-agreement-review\SKILL.md` — same severity flagging, same .docx report shape

## Verification

- Test with an SOW that has known issues (mismatched ABN, leftover placeholder) — confirm flags appear
- Test with a clean SOW — confirm "Ready for DocuSign" verdict

## Status

**Scaffold** — Phase 3 priority.
