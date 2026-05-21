# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A library of Claude Code skills for the Zac agent at Accelerate Tech, organized by org function. Skills are instruction sets (not code libraries) — each one teaches Claude how to perform a specific task, optionally backed by supporting scripts and assets.

## Skill anatomy

Every skill lives in its own folder and must have a `SKILL.md`:

```
<category>/<subcategory>/<skill-name>/
├── SKILL.md          # Required — trigger config + instructions
├── scripts/          # Optional — Python/JS supporting scripts
├── assets/           # Optional — branded templates (.docx, etc.)
└── references/       # Optional — lookup tables, extended guides
```

### SKILL.md front-matter

```yaml
---
name: kebab-case-skill-name
description: >
  Multi-line description. This is what Claude reads to decide whether to invoke
  the skill. Include trigger phrases users might say (e.g. "generate a quote",
  "send for signing"). Also describe when NOT to invoke.
---
```

The `description` field is the trigger mechanism — phrase it so Claude can pattern-match user intent.

### SKILL.md body conventions

Sections to include (in order):
1. **When to use** — trigger conditions
2. **When NOT to use** — explicit guardrails
3. **Inputs** — what Claude needs before starting
4. **Workflow** — numbered steps Claude follows
5. **Error handling** — known failure modes and recovery
6. **Quality checklist** — pre-delivery verification items

## Folder placement rules

| Folder | Use for |
|--------|---------|
| `0-organisational/` | Cross-functional skills used across all phases |
| `1-sales-marketing/` | Skills used before/during a sale |
| `2-delivery/skills/` | **Starter pack** — cloned into every new project at kick-off |
| `3-managed-services/` | Skills used after go-live (monitoring, incident response) |
| `4-finance/` | Billing and financial analysis |

Skills in `2-delivery/skills/` are special: the `1-sales-marketing/project-bootstrap/` skill seeds them into each new project's local `.claude/skills/` at kick-off. Keep these skills project-agnostic.

## Supporting scripts

- Scripts live in `scripts/` inside the skill folder
- Use Python for anything touching APIs (Dataverse, DocuSign, Azure DevOps) — follow the pattern of existing scripts (azure-identity, requests, python-dotenv)
- Scripts that need one-time credential setup should include a `setup.py`
- No repo-level dependency management — each skill documents its own requirements

## Adding a new skill

1. Pick the right top-level folder based on org lifecycle phase
2. Create `<category>/<subcategory>/<skill-name>/SKILL.md` with valid front-matter
3. Add scripts/assets only if the skill genuinely needs them
4. Update the sub-folder `README.md` if one exists for that subcategory
