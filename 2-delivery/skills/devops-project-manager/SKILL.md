---
name: devops-project-manager
description: >
  Multi-mode Azure DevOps project-management skill. Audits User Stories for
  completeness (mode: audit-story) and creates well-formed Bugs (mode:
  create-bug) with a consistent shape (Current State / Future State /
  Acceptance Criteria, parent linking, tagging, state). Works across any
  Azure DevOps project — org URL, project name, and custom-field names are
  configuration, not baked in. Use when the user says "audit story #1234",
  "are these stories well-formed?", "create a bug for X", "raise an ADO
  defect", or "file this defect against #1234".
---

# devops-project-manager

A multi-mode skill for Azure DevOps work-item hygiene: keep User Stories well-formed before they enter delivery, and create Bugs with a consistent, reviewable shape when defects come in. Both modes use the same per-project configuration so the skill applies cleanly across projects with different field schemas.

## Modes

| Mode | What it does | When to use |
|------|--------------|-------------|
| `audit-story` | Read-only audit of one or more User Stories — flags missing Current State, Future State, Acceptance Criteria, plus surface inconsistencies between fields. | "audit story #1234", "check whether these stories are ready", "review the backlog for missing AC". |
| `create-bug` | Create a new Bug with Current State / Future State / Acceptance Criteria populated, parented under an umbrella story, tagged, in the right state. | "create a bug for X", "raise an ADO defect", "file this against #1234". |

If the user's request is ambiguous which mode applies, ask before running.

## Project configuration (one-time per project)

Both modes need the same configuration. Store it in a `project_config.md` or similar reference file in the working repo, or read it from a `team.json`:

- **Org URL** — `https://dev.azure.com/{org}`
- **Project name** — `{Client} - {Project Name}`
- **Custom-field names** — many projects use custom fields for state descriptions. Capture the field reference names (e.g. `Custom.CurrentState`, `Custom.FutureState`) AND a friendly label. If a project uses the stock `System.Description` instead, configure that.
- **Acceptance Criteria field** — usually `Microsoft.VSTS.Common.AcceptanceCriteria` but worth confirming for non-Agile process templates.
- **Common parent IDs** — work-item IDs for umbrella stories under which bugs get parented (e.g. a "Phase N UAT" story per release).
- **Solution tags** — board tags used to group items by sub-product (e.g. `Frontend`, `Backend`, `Mobile`).
- **Tasks enabled?** Some projects disable Tasks — Bugs become the only defect type. Configure so the skill doesn't try to create Tasks where they're prohibited.

If no project config exists yet, the first invocation should ask the user for these and write the config so future invocations can read it.

---

## Mode: audit-story

Audit a User Story (or set of them) and report whether each one is well-formed and ready for delivery. **Read-only** — the skill does not modify work items.

### What "well-formed" means

A story is well-formed when all four are true:

1. **Current State** field is populated with a plain-English description of how things work today (1–3 sentences).
2. **Future State** field is populated with a plain-English description of how things will work after the story ships (1–3 sentences).
3. **Acceptance Criteria** has 2+ bullet points, each testable in the running system.
4. Title and Tags are consistent with the story's content.

Optionally also check:

- Parent / Iteration Path / Area Path — set, and consistent with siblings.
- Linked artifacts (commits, PRs) if the story is in a post-delivery state.

### Inputs

1. **Target story IDs** — explicit list, or a query (e.g. "every active story tagged `Frontend` in the current iteration").
2. **Audit depth** — quick (the four-point check only) or thorough (also surface inconsistencies between Title, Description, and the state fields).

If unspecified, default to quick + all stories in the current iteration. Confirm before running on more than ~20 items.

### Procedure

1. **Resolve targets.** Use the explicit IDs given, or run a WIQL query against the project's API.

2. **For each story, read these fields:**
   - `System.Title`, `System.State`, `System.Tags`, `System.Description`
   - The configured Current State and Future State field reference names
   - The configured Acceptance Criteria field
   - Parent / Iteration Path / Area Path
   - Linked commit / PR relations

3. **Score against the four-point check.** One row per story:

   | ID | Title | Current State? | Future State? | AC? | Notes |
   |----|-------|----------------|---------------|-----|-------|

   Use ✅ for "populated and substantive", ⚠ for "present but thin / placeholder", and ❌ for "missing or empty". The Notes column captures material issues (e.g. *"AC are non-testable / sound like CRs"*, *"Current State copy-pasted from Future State"*).

4. **Cross-check (thorough mode)** — does the Title align with what Future State actually describes? Does AC cover the gap between Current State and Future State? If the story is in a `Testing` state, are commits / PRs linked?

5. **Report** in three sections:
   - **Summary** — N stories audited, M well-formed, K with gaps. One sentence on the most common gap.
   - **Table** — the four-point scoring table.
   - **Recommended actions** — one line per story with a gap, specific fix per line.

### What counts as "thin / placeholder"

- Single sentences that restate the title.
- "TBD", "TODO", "see description", "as discussed".
- Future State identical to Current State (one of them is wrong).
- AC bullets that are aspirational ("the app should work well") rather than testable ("clicking Approve sets the status to Approved within 5 seconds").

Flag these as ⚠ even though the field is technically populated.

### Things to watch for in audit-story

- **Custom field names differ across projects.** If a configured field isn't in the API response, report "field not found" rather than "blank" — the project may have changed schemas.
- **State `Testing` with no linked commit** is the most common red flag. Elevate in the recommended-actions section.
- **Bugs have a different shape** (Repro Steps, System Info) — if the user points audit-story at a Bug, decline and suggest filing a follow-up.

---

## Mode: create-bug

Create a Bug populated with the right fields, parented correctly, tagged, in the right state.

### Inputs

1. **Title** — short and specific (under ~120 chars). Lead with the affected app/area for board scannability.
2. **Current state** — plain-English description of what's happening. Avoid jargon.
3. **Future state** — plain-English description of what should happen after the fix.
4. **Acceptance criteria** — 2–5 bullets, each testable in the running app.
5. **Parent** — work item ID. Suggest from the configured "common parent IDs" list based on the affected area.
6. **Tags** — default to the configured solution tag for the affected area.
7. **Area Path / Iteration Path** — copy from the parent unless told otherwise.
8. **Initial state** — `Testing` if the fix has already shipped; `Active` if work is in flight; `New` if the bug has just been raised.
9. **Severity / Users Impacted** — optional; populate if obvious from the description.

If any required field is unclear, ask one focused question. Don't guess Title / Current State / Future State / AC.

### Procedure

1. **Restate inputs back as one block** for confirmation. The cost of a wrong title or parent is a re-keyed item; the cost of one confirmation is seconds.

2. **Sanitise the title.** If invoking via shell-based MCP tools that have encoding quirks on some organisations, replace em-dashes with ` - ` and `&` with ` and ` before sending. Mention any substitution in the report-back.

3. **Create the Bug.** Pass:
   - Title, type=`Bug`, state, tags
   - Area Path / Iteration Path
   - Custom State fields and Acceptance Criteria populated
   - Parent link to the umbrella
   - Severity / Users Impacted if known

4. **Link the fix commit** if there is one. If the commit message uses the auto-link token (e.g. `AB#<id>` for Azure DevOps), the tracker picks it up automatically — mention this. Otherwise, add a Fixed-in-Commit link explicitly.

5. **Report back** with:
   - New Bug ID and URL
   - Parent confirmation
   - State + Tags applied
   - Any deviations from input (e.g. *"Title sanitised: 'X & Y' → 'X and Y'"*)

### Things to watch for in create-bug

- **Title length.** Some boards truncate at ~80 chars in list views. Keep the most important keywords up-front.
- **State `Testing` vs `Active` vs `New`.** Don't put a bug into `Testing` if the fix isn't actually committed and pushed.
- **Acceptance criteria must be testable.** "Approve flow works" is not an AC. "As an approver, click Approve — confirm the form's status becomes Approved and the dashboard updates without manual refresh" is.
- **One bug per defect.** If the user describes two defects, push back and create two bugs.

---

## When NOT to use this skill

- **Posting a resolution note** on an existing work item — use the resolution-note mode in `azure-devops-work-item-update`.
- **Creating a User Story** (feature/work tracking, not defect tracking) — different shape; ask whether the user is sure they want a Bug or a Story.
- **Sprint reporting** — use `azure-devops-sprint-report`.
- **Updating state / assignment on existing items** — use `azure-devops-work-item-update`.
