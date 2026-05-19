---
name: azure-devops-work-item-update
description: >
  Update Azure DevOps work items — change state, add discussion comments, assign,
  or bulk close. Handles the Task-vs-Story state-rule difference (Closed vs
  Resolved), uses the `az boards work-item update` CLI, and writes natural-sounding
  comments (no AI-tells). Also has a "resolution-note mode" that posts a structured
  four-section comment after a fix has shipped, written in plain English for a
  non-technical UAT reviewer. Use when closing/resolving tickets after work,
  adding progress comments, posting resolution notes, or bulk updating multiple
  related items.
---

# Azure DevOps Ticket Updater

Update Azure DevOps work items. Handles state changes, comments, assignments, and bulk operations.

## When to Use

- Closing/resolving work items after completing work
- Adding comments to tickets with progress updates
- Assigning work items to team members
- Bulk updating multiple related tickets

## Azure DevOps Config

Required from the user (or read from project config):

- **Org URL**: e.g., `https://dev.azure.com/{your-org}`
- **Project name**: e.g., `{Client} - {Project Name}`
- **Iteration path pattern** (if assigning to current sprint): e.g., `{Project}\Phase 1\Sprint N`

## State Rules

Work item types have different valid terminal states:

| Type | Done State | Notes |
|------|-----------|-------|
| Task | **Closed** | Tasks do NOT support "Resolved" |
| User Story | **Resolved** | |
| Feature | **Resolved** | |
| Bug | **Resolved** | |

Always check the work item type before setting state. Using "Resolved" on a Task will fail.

## CLI Commands

### Update state and add comment

```bash
az boards work-item update --id {ID} --state "{state}" --discussion "{comment}" --org {ORG_URL}
```

Note: `az boards work-item update` does NOT take a `--project` flag. Only use `--org`.

### Assign to someone

```bash
az boards work-item update --id {ID} --assigned-to "{email}" --org {ORG_URL}
```

### Query items

```bash
az boards query --wiql "SELECT [System.Id], [System.Title], [System.State], [System.WorkItemType], [System.AssignedTo] FROM WorkItems WHERE ..." --org {ORG_URL} --project "{PROJECT_NAME}"
```

## Team Members

Read the team roster from the project's config or a `team.json` file. Avoid hardcoding emails in this skill — they change per project.

Typical structure:

| Name | Email |
|------|-------|
| {person} | {email} |
| ... | ... |

## Comment Style

Comments should sound human and natural. Avoid:
- AI-sounding language
- Em dashes
- Overly formal or corporate tone
- Bullet-heavy structure

Good: "Done. All 41 sites loaded with capacity and usage data. Cross-checked against source."
Bad: "This task has been completed — all 41 sites have been successfully loaded with their respective facility capacity and usage data into the platform."

## Resolution-Note Mode

Use this mode when a fix has been committed and a work item needs a clear plain-English note for a non-technical UAT reviewer — they need to know what changed and what to test, not implementation detail.

### When to use

- The user says "add a resolution note to #1234", "comment with the fix details", or "post resolution notes to the items we just actioned".
- A fix has just been pushed and the linked work item(s) need to communicate the change to UAT.

Do NOT use this mode for routine status updates ("moved to Active") or for filing new bugs — those are different shapes.

### The four-section template

For each target work item, post **one** comment in this exact shape (markdown renders as HTML on the ADO side):

> **Resolution notes**
>
> **What was happening:** [plain-English description of the bug as the user experienced it — no jargon, no file paths]
>
> **What we changed:** [plain-English description of the fix from the user's point of view]
>
> **What to test:** [2–3 specific clickable actions a UAT reviewer should try]
>
> **Commit:** `<sha>` on `<branch>`

The four section labels are fixed. Don't rename or reorder them — consistency across items is the point.

### Plain-English filter

The comment must not mention:

- File paths, function names, GUIDs, technical class names
- Framework error codes ("React error #310", "useCallback", "HTTP 412")
- Internal terminology like "OData", "service principal", "Dataverse plugin" — say "the database" or "the system"

The "What to test" section must be **clickable actions** in the running app, not technical assertions.

### Procedure for resolution-note mode

1. **Gather inputs.** Work item IDs, commit SHA(s), and branch. Read `git log --oneline -10` if commits weren't given. Don't guess work item IDs.

2. **Check for existing resolution notes.** Before posting, list each target's comments. If one already starts with "Resolution notes" or cites the same commit SHA, do not duplicate — report it and move on.

3. **Draft each comment from source material.** Read the work item's title and description for the bug context; read the commit message and diff for what changed. Convert both into the plain-English filter above. Use the exact four-section template.

4. **Post.** Add the comments. Posting a resolution note does NOT change state — leave State, Tags, and Assigned-To alone unless the user explicitly asks for a state change.

5. **Report back.** A short table:

   | # | Title | Comment posted | Comment ID |
   |---|-------|----------------|------------|

### Things to watch for

- **Closed work items.** Sometimes a resolution note is wanted on an already-Closed item for audit trail. That's fine — post it, but flag it in the report.
- **Umbrella stories** that aggregate other items usually shouldn't get individual resolution notes. Skip them and flag.
- **Items not actioned by the cited commit.** If the diff doesn't actually fix the item, push back — don't post a misleading note.

### Example

> User: "Add resolution notes to #1290, #1301, #1628. Fixes are in commits 1b0e69 and d5c859 on `feature/uat-fixes`."

You then:

1. Read each work item title to confirm scope.
2. Map each item to the commit that fixed it.
3. Check existing comments to avoid duplicates.
4. Draft four-section comments per item in plain English.
5. Post them via `az boards work-item update --discussion` (or your preferred API path).
6. Report back with the table.

## Encoding Workaround

Azure DevOps JSON output on Windows often hits cp1252 encoding issues. When parsing output:

1. Write to temp file: `> "$TEMP/wi_result.json"`
2. Read with `encoding='cp1252'` in Python
3. Or just check the first few lines of raw output with `| head -3` to confirm success

## Inputs to Gather

Ask the user:

1. **Which items?** — Work item IDs (single or list)
2. **What action?** — Close/Resolve, add comment, assign, or combination
3. **Comment content?** — What to say (or derive from recent work in the repo)

If the user says "mark done" or "close these", look up each item's type to determine correct state (Closed for Tasks, Resolved for Stories/Features/Bugs).

## Bulk Operations

When updating multiple items, run commands in parallel where possible. Group by action type:
- All state changes together
- All comment additions together
- Check results after each batch
