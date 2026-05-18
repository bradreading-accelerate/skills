---
name: azure-devops-work-item-update
description: >
  Update Azure DevOps work items — change state, add discussion comments, assign,
  or bulk close. Handles the Task-vs-Story state-rule difference (Closed vs
  Resolved), uses the `az boards work-item update` CLI, and writes natural-sounding
  comments (no AI-tells). Use when closing/resolving tickets after work, adding
  progress comments, or bulk updating multiple related items.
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
