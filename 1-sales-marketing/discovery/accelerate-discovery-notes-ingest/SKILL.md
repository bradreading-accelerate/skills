---
name: accelerate-discovery-notes-ingest
description: Ingest the discovery meeting recording (MS Teams transcript .vtt or .docx) or manually pasted notes, structure them into the Accelerate discovery format (problem, current state, desired state, decision criteria, timeline, stakeholders, next steps), and push the structured notes back to the D365 Opportunity record. Use after a discovery meeting.
metadata:
  status: scaffold
  pack: sales
---

# accelerate-discovery-notes-ingest

Closes the loop on discovery — turns an unstructured meeting transcript (or hand-typed notes) into structured fields on the D365 Opportunity, so the rest of the pipeline downstream knows what was actually agreed.

## What this skill does

1. **Detect input mode** — transcript file path (`.vtt`, `.docx`, `.txt`) OR pasted text block.
2. **Normalise the transcript** — speaker labels, timestamps if present, remove filler words.
3. **Extract into the Accelerate discovery template**:
   - **Problem / pain** — the client's stated problem
   - **Current state** — systems, processes, people involved today
   - **Desired state** — what good looks like for the client
   - **Decision criteria** — how they'll evaluate solutions (cost, speed, fit, vendor strength)
   - **Timeline** — when they want a decision, when they want to be live
   - **Stakeholders** — who else needs to be involved (named, with roles)
   - **Risks / objections** — what they raised as concerns
   - **Next steps** — what was agreed
4. **Map to SPICED + AT Sales Process** — update Situation, Pain, Impact, Critical Event, Decision fields on the D365 Opportunity.
5. **Save artefacts** — structured Markdown to the opportunity workspace, push fields to D365 (draft for review).
6. **Present a review checkpoint** — surface low-confidence extractions for James to confirm before committing to D365.

## Inputs

```yaml
opportunity_workspace_path: string       # to save artefacts and find context
input_mode: enum                         # transcript-file | manual-paste
input_path: string                       # if transcript-file
input_text: string                       # if manual-paste
```

## Outputs

- `discovery/<date>-meeting-notes.md` (structured Markdown)
- D365 Opportunity updates (drafted, awaiting commit) for SPICED + AT Sales Process fields
- `discovery/<date>-meeting-raw-transcript.txt` (cleaned transcript for archive)

## Reusable patterns

- D365 update via `accelerate-d365-opportunity`'s connectivity pattern
- MS Teams transcript files end in `.vtt` (subtitles) — parse with a lightweight VTT reader
- Microsoft 365 MCP can locate meeting recordings via `outlook_calendar_search` + SharePoint search if path isn't supplied

## Verification

- Test with a real Teams transcript export — confirm all eight discovery fields populated correctly
- Test with manually pasted notes — confirm same structure, lower confidence flags surfaced

## Status

**Scaffold** — Phase 2 priority.
