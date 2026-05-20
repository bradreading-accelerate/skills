---
name: accelerate-opportunity-qualification
description: Run the initial qualification on a lead — score against the Accelerate Tech rubric (fit, budget, timing, authority, urgency) and produce a Go/No-Go recommendation with reasoning. Aligns with the SPICED framework used downstream by accelerate-d365-opportunity. Use when a new lead has landed and James needs a structured Go/No-Go call before committing to a discovery meeting.
metadata:
  status: scaffold
  pack: sales
---

# accelerate-opportunity-qualification

The first human gate in the sales process. Takes everything we know about a lead (the inbound email, any referral context, prior history with the account) and produces a structured Go/No-Go assessment against the rubric. James decides; the skill recommends.

## What this skill does

1. **Gather inputs** — lead source, client name, contact details, captured message/notes, any prior history.
2. **Score against the rubric** (each 1–5 with reasoning):
   - **Fit** — does this match our ideal client profile (D365, mid-market, AU/NZ)?
   - **Budget** — likely budget signal (explicit, implied from company size, unknown)?
   - **Timing** — when do they want to move? (now / quarter / year out / no signal)
   - **Authority** — who's the contact? Decision maker, influencer, gatekeeper?
   - **Urgency** — what's the pain or trigger? (compliance, M&A, leadership change, system failure)
3. **Surface enrichment signals** — if budget/authority/timing are weak, suggest the discovery questions that would close the gap.
4. **Produce the recommendation**:
   - **Go** — accept; schedule discovery
   - **Refer** — refer to a Microsoft partner or sibling firm
   - **Decline** — not a fit; send a polite no
5. **Output** — branded Word doc (uses `word-doc` skill) + markdown summary + draft D365 activity note.

## Inputs

```yaml
client_name: string
contact_name: string
contact_email: string
lead_source: enum                # microsoft-partner | existing-customer | warm-outreach | website | webinar
lead_message: string             # the inbound email body or form submission
prior_history: string            # optional — any prior touchpoints with this account
```

## Outputs

- `qualification-report.docx` (branded, using `word-doc` skill)
- `qualification-summary.md` (for pasting into D365 notes)
- Recommendation: Go / Refer / Decline + reasoning
- Suggested discovery questions for any rubric dimensions scoring < 3

## Reusable patterns

- SPICED taxonomy: align rubric outputs with `C:\Dev\skills\accelerate-d365-opportunity\references\spiced-framework.md` so the qualification score maps cleanly into the D365 opportunity fields downstream
- Branded Word output: `C:\Dev\skills\0-organisational\writing\word-doc\SKILL.md`

## Verification

- Pass three test leads representing clear Go, clear Decline, and ambiguous (Refer) — confirm correct recommendations and reasoning.
- Confirm output Word doc renders correctly with Accelerate branding.

## Status

**Scaffold** — Phase 2 priority.
