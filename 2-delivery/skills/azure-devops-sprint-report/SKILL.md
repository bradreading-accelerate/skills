---
name: azure-devops-sprint-report
description: >
  Generate a markdown sprint status report from Azure DevOps showing completion %,
  per-person breakdown, outstanding items, and items that could be closed based on
  evidence in the working repo. Use for sprint stand-ups, end-of-sprint review, or
  whenever someone asks "how are we tracking" or "what's left".
---

# Azure DevOps Sprint Status Report

Generate a markdown sprint status report for an Azure DevOps project. Shows completion percentage, breakdown by person, outstanding items, and items that could be closed based on evidence in the working repo.

## When to Use

- Sprint stand-ups or status checks
- End of sprint review
- When asked "how are we tracking" or "what's left"

## Azure DevOps Config

Required from the user (or read from project config):

- **Org URL**: e.g., `https://dev.azure.com/{your-org}`
- **Project name**: e.g., `{Client} - {Project Name}`
- **Iteration path pattern**: e.g., `{Project}\Phase 1\Sprint N`
- **Team name**: e.g., `{Project} Team`

## How to Generate the Report

### Step 1: Identify Current Sprint

Query team iterations to find the current sprint based on today's date:

```bash
az boards iteration team list \
  --team "{Team Name}" \
  --org {ORG_URL} \
  --project "{PROJECT_NAME}"
```

### Step 2: Query All Sprint Items

```bash
az boards query --wiql "SELECT [System.Id], [System.Title], [System.State], [System.WorkItemType], [System.AssignedTo] FROM WorkItems WHERE [System.TeamProject] = '{PROJECT_NAME}' AND [System.IterationPath] UNDER '{ITERATION_PATH}' AND [System.State] <> 'Removed' ORDER BY [System.State], [System.Id]" \
  --org {ORG_URL} \
  --project "{PROJECT_NAME}"
```

Save output to `$TEMP/sprint_report.json` and parse with `encoding='cp1252'` (Windows encoding workaround).

### Step 3: Cross-reference with Repo

Scan the working directory for scripts, SQL views, and design docs that relate to open items. Look for:
- Scripts that implement functionality described in open tickets
- SQL views that correspond to activity-type stories
- Design docs that cover open design tasks
- Completed imports/migrations that match data-load tickets

### Step 4: Generate Report

Write the report to `{repo_root}/sprint-report.md` in this format:

```markdown
# Sprint N Status Report

**Date**: {today}
**Sprint**: {start_date} to {end_date}
**Overall**: {done}/{total} ({pct}%)

## Completion by Person

| Person | Done | Total | % | Status |
|--------|------|-------|---|--------|
| {name} | {done} | {total} | {pct}% | {bar} |

## State Breakdown

| State | Count |
|-------|-------|
| Closed | N |
| Resolved | N |
| Active | N |
| New | N |

## Outstanding Items

### {Person Name} ({count} items)

| ID | Type | State | Title |
|----|------|-------|-------|
| {id} | {type} | {state} | {title} |

### Unassigned ({count} items)

| ID | Type | State | Title |
|----|------|-------|-------|
| {id} | {type} | {state} | {title} |

## Recommended Closures

Items that appear to be done based on work in the repo:

| ID | Title | Reason |
|----|-------|--------|
| {id} | {title} | {why it can be closed} |

## Notes

- {any observations about sprint health, blockers, risks}
```

## Encoding Workaround

Azure DevOps JSON on Windows uses cp1252. Always:
1. Redirect output to `$TEMP/` file
2. Parse with Python using `encoding='cp1252'`
3. Don't pipe JSON through stdin (encoding breaks)

## Report Output

Save the report to `{repo_root}/sprint-report.md` and also display the key numbers to the user in the chat.
