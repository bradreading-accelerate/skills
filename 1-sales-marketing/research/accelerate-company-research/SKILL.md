---
name: accelerate-company-research
description: Generate a comprehensive pre-discovery dossier on a prospect — public web research, recent news, LinkedIn footprint, ASIC/ABN lookup, key stakeholder map, recent tech announcements, likely pain points. Output is a branded Word doc + a Teams summary card. Use before any discovery meeting, or when an opportunity is bootstrapped.
metadata:
  status: scaffold
  pack: sales
---

# accelerate-company-research

The dossier that lets James walk into a discovery meeting already knowing the client's industry, recent news, leadership, and likely pain points. Comprehensive (full dossier mode), not a quick brief.

## What this skill does

1. **ABN/ASIC lookup** — find the registered entity, ABN, directors, registered office, share structure (where public).
2. **Web research** — corporate website, services, news mentions in the last 12 months.
3. **LinkedIn footprint** — company page snapshot, key executives, employee count signal.
4. **Recent tech announcements** — any signals about Microsoft / D365 / cloud / digital transformation programs.
5. **Stakeholder map** — primary contact + identified decision makers / influencers / likely champions.
6. **Likely pain points** — inferred from industry, news, and Accelerate's standard playbook (D365 migrations, compliance, integration, reporting).
7. **Compile** — branded Word doc dossier + a one-page Teams adaptive card summary for posting in the opportunity's Sales channel.

## Inputs

```yaml
client_name: string
client_abn: string                   # optional, looked up if missing
primary_contact_name: string         # optional
primary_contact_email: string        # optional
specific_focus_areas: [string]       # optional, e.g. ["D365 F&O", "compliance", "manufacturing"]
```

## Outputs

- `<client>-dossier.docx` (branded Word doc)
- `<client>-summary-card.json` (adaptive card payload for Teams)
- `<client>-research-raw.md` (raw research notes for reference)

## Reusable patterns

- Web search + fetch: built-in `WebSearch` + `WebFetch` tools
- Microsoft 365 search MCP: `claude_ai_Microsoft_365__sharepoint_search` for any internal prior context on the client
- Branded Word output: `word-doc` skill
- Anti-AI writing pass: pipe the dossier prose through `anti-ai-writing` skill before final output

## Verification

- Test on a known client (e.g., an existing customer) — confirm the dossier surfaces real, accurate facts and avoids hallucinations
- Confirm ABN lookup works for at least three test ABNs

## Status

**Scaffold** — Phase 2 priority.
