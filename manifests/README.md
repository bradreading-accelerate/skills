# Skill pack manifests

Declarative manifests for the two orchestrator routines:

- `sales-pack.json` — skills the `accelerate-opportunity-bootstrap` routine copies into a new opportunity workspace
- `delivery-pack.json` — skills the `accelerate-win-stage` routine copies in when an opportunity is won (and the sales pack is archived)

Each entry declares:
- `name` — the skill's folder name (matches `name:` in its SKILL.md frontmatter)
- `source` — absolute path to the skill folder in this repo (source of truth)
- `purpose` — short description for human readers
- `status` — `implemented` (in active use) or `scaffold` (placeholder with frontmatter only, not yet built)

The routines read these manifests at runtime, so adding a new skill to a pack is just a one-line edit here — no routine code changes needed.
