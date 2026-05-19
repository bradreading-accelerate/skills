---
name: weekly-project-report
description: >
  Generate a calendar-week project status report combining Azure DevOps work
  item activity and (optionally) git commits, with a per-person narrative
  summary written in past-tense factual style. Output is a markdown file ready
  to paste into a stand-up email or internal report. Different from
  azure-devops-sprint-report (which is sprint-aligned, not week-aligned) and
  azure-devops-work-item-update (which mutates items). Use when the user says
  "weekly project report", "Friday status update", "what did the team do this
  week", or "wrap up the week".
---

# weekly-project-report

Generate a calendar-week status report (Mon–Fri, or the user-specified range) that captures what each person on a project worked on. Pulls data from Azure DevOps and, optionally, git commits in the working repo. Output is a markdown file with a per-person section and a project-level summary.

## When to use

- End-of-week status updates ("Friday wrap-up")
- Steering-committee or status-meeting prep
- Anyone asking "what did the team do this week?"
- Generating an audit trail of activity per person across a week

Not the same as a *sprint* report — use `azure-devops-sprint-report` for sprint-aligned status. This skill aligns to calendar weeks, which often span partial sprints.

## Azure DevOps config

Required from the user (or read from project config):

- **Org URL**: `https://dev.azure.com/{org}`
- **Project name**: `{Client} - {Project Name}`
- **Iteration path filter** (optional): restrict to a phase or current iteration if the project runs multiple phases concurrently
- **Team members** (optional): if a known roster exists in a `team.json` or similar, group the report by it; otherwise, group by `AssignedTo` from the work items themselves

## Inputs to gather

1. **Week range** — defaults to the current week Mon–Fri based on today's date. Accepts "this week", "last week", or explicit dates.
2. **Repo path** for git commit harvesting — optional. If omitted, the report covers ADO activity only.
3. **Output path** — defaults to `{repo_root}/weekly-report-YYYY-MM-DD.md` (date = the Monday of the week).
4. **People to include** — defaults to everyone with activity in the range. The user can narrow it (e.g. "just my entries", "exclude contractors").

If a date is ambiguous (e.g. "last week"), resolve it explicitly using today's date and confirm in the final report.

## Procedure

### Step 1: Query the week's work item activity

Use a WIQL query to fetch every work item that changed state or had activity in the range:

```bash
az boards query --wiql "
  SELECT [System.Id], [System.Title], [System.State], [System.WorkItemType], [System.AssignedTo], [System.ChangedDate]
  FROM WorkItems
  WHERE [System.TeamProject] = '{PROJECT_NAME}'
    AND [System.ChangedDate] >= '{week_start}'
    AND [System.ChangedDate] <  '{week_end_plus_one}'
    AND [System.State] <> 'Removed'
  ORDER BY [System.AssignedTo], [System.ChangedDate]
" --org {ORG_URL} --project "{PROJECT_NAME}"
```

Redirect output to `$TEMP/weekly_report.json` and parse with `encoding='cp1252'` (Windows encoding workaround — Azure DevOps JSON on Windows uses cp1252; piping JSON through stdin breaks the encoding).

### Step 2: Optionally harvest git commits

If a repo path was given, run:

```bash
git -C <repo> log --since=<week_start> --until=<week_end> --pretty=format:"%H|%an|%ae|%ad|%s" --date=short
```

Parse the output into one record per commit. Use these for narrative enrichment in step 3, especially for commit-only work that has no linked work item.

### Step 3: Group by person and write narrative

For each person:

1. List the work items they touched in the range (deduplicated by ID).
2. For each work item, write a **one-line summary** in past-tense factual style. Format:

   ```
   <ado-id> - <past-tense factual description>
   ```

3. For git commits with no `#<id>` reference to a tracked work item, emit a single summary line:

   ```
   Untracked work in <area> - <short summary derived from commit subjects>
   ```

4. **Narrative style rules** — these are non-negotiable for tone consistency across reports:
   - Past-tense, factual, third-person. "Added", "wired", "refactored", "fixed", "migrated" — not "adding", "I added", "will add".
   - No conventional-commit prefixes (`feat:`, `fix:`, `docs:`, `refactor:`) — strip them.
   - Re-word ADO titles into action-language. Title: *"Procurement: request provisioning of dev/test/prod environments"* → line: `1613 - Procured dev/test/prod environments`.
   - Keep each line under ~100 chars. One line, not a paragraph.
   - No bullet markers or numbering — the ADO ID is the only prefix.
   - Don't invent context. If a commit subject is vague (`fix: bug`), say "misc bug fixes" rather than inventing detail.

### Step 4: Compose the report

Write the report to the output path in this format:

```markdown
# Weekly Project Report — {week_start} to {week_end}

**Project:** {PROJECT_NAME}
**Date generated:** {today}

## Summary

- Items touched: {n_items}
- People active: {n_people}
- States moved to "done": {n_done}  ({list of IDs})
- New items raised: {n_new}  ({list of IDs})

## By person

### {Person Name}

{narrative lines, one per item, in chronological order}

### {Person Name}

{narrative lines}

### Unassigned ({n} items)

{narrative lines for items without an AssignedTo}

## Notes

- {any observations about the week — blockers, missed deadlines, items at risk}
```

### Style examples (target quality)

Person with multiple ADO items:

```
1613 - Procured PPC dev/test/prod environments
1615 - Built Azure DevOps deployment pipeline for solution promotion
1616 - Configured environment variables and connection references per environment
1617 - Wired code-app build and push into the deployment pipeline
1641 - Flattened people-picker fields to Office 365 Users picker + text column pairs
```

Person with one ADO item:

```
1483 - Wired approver-to-approver reassignment end-to-end for Phase 9 UAT
```

Person with commits-only work in the week:

```
Untracked work in build pipeline - helper docs and architecture topology updates
```

## Output

Save the report to the configured path. Also display the summary (top section) inline to the user, so they get the headline numbers in chat without opening the file.

## Things to watch for

- **People with no activity in the range.** Don't fabricate entries. Either omit the person or include them with an explicit `(no recorded activity this week)` note — depending on whether the audience expects a complete roster or just a delta.
- **Items with multiple assignees.** ADO supports comma-separated AssignedTo in some configurations. Decide on a primary assignee (or list under both) and be consistent across the report.
- **Cross-week items.** A work item that's been in flight for three weeks shouldn't appear in three weekly reports with the same banner. Diff against last week's activity if possible — only surface items where the State / changes are new.

## When NOT to use this skill

- **Sprint-aligned reporting** — use `azure-devops-sprint-report`.
- **Daily standup notes** — too fine-grained for this skill; use a daily template instead.
- **Modifying work items** (closing, commenting, tagging) — use `azure-devops-work-item-update`.
- **Personal time-tracking** — this is a project-level view, not an individual timesheet.
