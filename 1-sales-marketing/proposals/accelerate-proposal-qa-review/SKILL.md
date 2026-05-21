---
name: accelerate-proposal-qa-review
description: Automated QA pass on a draft proposal before it goes to the client — checks pricing sanity, scope alignment with the opportunity record, brand compliance, and runs an anti-AI writing audit. Output is a structured punch list + a revised draft with suggested fixes. Use after accelerate-proposal-ppt produces a draft and before the proposal walkthrough meeting.
metadata:
  status: scaffold
  pack: sales
---

# accelerate-proposal-qa-review

The single internal QA gate before a proposal goes out. Not a multi-reviewer endorsement workflow — just an automated, ruthless check against the rubric.

## What this skill does

1. **Load the draft proposal** (PPT, PDF, or extracted text).
2. **Load the opportunity context** from D365 (or the local opportunity workspace).
3. **Run the QA rubric** — each item scored Pass / Concern / Fail with evidence:
   - **Scope alignment** — does the proposal scope match what's in the D365 opportunity? Any drift?
   - **Pricing sanity** — are the day rates / fixed price numbers within the standard Accelerate band? Any margin red flags? Any client-facing day rate exposure (forbidden per the proposal-ppt skill)?
   - **Brand compliance** — fonts, colours, logo, layout consistency vs the Accelerate template
   - **Anti-AI writing pass** — run the `anti-ai-writing` skill over the prose; flag sticky sentences, hedge language, AI tells
   - **Internal references** — every cross-reference, page number, and footnote resolves
   - **Client-specific accuracy** — client name spelled right everywhere, no template placeholders left (`{{client}}` etc.)
   - **Assumptions & exclusions** — present, specific, and defensible
4. **Produce outputs**:
   - Punch list in Markdown (ranked by severity)
   - Optional: revised draft with anti-AI fixes applied inline
5. **Gate** — return a clear "Send-ready" or "Fix required" verdict.

## Inputs

```yaml
proposal_path: string                # .pptx, .pdf, or .md
opportunity_workspace_path: string   # for context
client_name: string                  # to cross-check
strict_mode: bool                    # default false; if true, fail on any Concern (not just Fail)
```

## Outputs

- `proposal-qa-punchlist.md` (ranked issues)
- `proposal-qa-verdict.md` (Send-ready / Fix required + summary)
- Optional: `<proposal>-revised.<ext>` with anti-AI fixes applied

## Reusable patterns

- `anti-ai-writing` skill for prose audit
- `accelerate-proposal-ppt`'s known rubric (fixed-price safety rules etc.) — confirm consistency

## Verification

- Test on a deliberately-broken proposal (wrong client name, exposed day rate, AI-tell laden) — confirm all issues surface
- Test on a clean proposal — confirm Send-ready verdict

## Status

**Scaffold** — Phase 3 priority.
