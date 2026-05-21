---
name: ado-card
description: >
  Single entry point for every interaction with an Azure DevOps card (Bug, User
  Story, Feature) — create, update, comment, post a resolution note, audit,
  transition state, reassign, link, bulk update. Use whenever the user says any
  of "create a bug", "raise a defect", "file a story", "comment on #NNNN", "post
  a resolution note", "audit these stories", "close #NNNN", "resolve", "reassign
  to", "re-parent under", "link this commit to #NNNN", "@mention X in", "tag
  with", "bulk update", "move iteration", or any other operation that touches
  card content, fields, comments, state, parent / iteration / area path, tags,
  or links. Routes internally by what the user asked for. Replaces the older
  per-action skills `azure-devops-work-item-update` and `devops-project-manager`
  by absorbing all of their procedures plus the ones they were missing (create
  story, free-form comment, transition state, reassign, link, bulk update).
  Does NOT touch pipelines, repo files, wiki pages, or test plans — those have
  their own skills.
---

# ado-card

Single entry point for every interaction with an Azure DevOps card in the configured project. One skill that knows the lifecycle of a card end-to-end, rather than separate skills for "update" / "create-bug" / "audit-story" / "post resolution note".

## When to use

- The user wants to create, update, comment, transition, link, reassign, audit, or bulk-update one or more Azure DevOps work items (Bug, User Story, Feature).
- The action touches card *content*, *fields*, *comments*, *state*, *parent / iteration / area path*, *tags*, or *links*.
- The intent is a one-off action or a batched action over a queried set.

## When NOT to use

- **Pipeline runs / build triggers** — use the pipelines tooling or the ADO portal.
- **Repo file operations** (commit, branch, PR creation/voting) — use the git CLI or the repo MCP tools.
- **Wiki page edits** — separate API path.
- **Test Plans** — separate workflow with its own MCP tools.
- **Attachments on work items** — not covered here.
- **Sprint reporting** — use `azure-devops-sprint-report`.

## How this skill is structured

1. **Action router** — table mapping user phrasing to a procedure. Decide once, run the right procedure, skip the others.
2. **Shared conventions** — every cross-cutting rule (auth, custom fields, plain-English voice, tag safety, comment-edit rules). Every procedure honours these.
3. **Procedures** — one section per concrete action.

Don't read the whole file before acting. Land on the right procedure via the router, then read just that procedure plus the Shared conventions block.

---

## Action router

Match the user's phrasing to one procedure. If they're asking for two things in one breath ("audit these and post resolution notes on the done ones"), run them sequentially, audit first.

| If the user says… | Run procedure |
|---|---|
| "create a bug", "raise a defect", "file this against #NNNN" | **Create Bug** |
| "create a story", "raise a User Story", "file a story for…" | **Create User Story** |
| "comment on #NNNN", "add a comment", "leave a note on", "@mention X on #NNNN" | **Free-form Comment** |
| "add a resolution note", "post the fix details", "tell UAT what to test on #NNNN" | **Post Resolution Note** |
| "audit #NNNN", "are these stories ready", "check this story is well-formed" | **Audit Story** |
| "close #NNNN", "resolve", "move to Testing / Active / Closed", "set state to" | **Transition State** |
| "reassign #NNNN to X", "re-parent under #NNNN", "move to iteration X", "set area path" | **Reassign** |
| "link this commit to #NNNN", "associate PR with #NNNN", "link #1234 to #5678" | **Link** |
| "tag with X", "add tag", "remove tag from #NNNN" | **Reassign** (tag handling lives there) |
| "bulk update", "across all bugs tagged X", "for every story in the current iteration" | **Bulk Update** |
| "find all items where…", "query for…", "WIQL" | **Bulk Update → Step 1 (query)** |

If the user's phrasing fits none of these cleanly, ask one focused question to disambiguate rather than guessing. Don't run a procedure on speculation.

---

## Shared conventions

**Every procedure below honours these.** Don't repeat them in each procedure — call them out only when a procedure overrides or extends one.

### Project configuration (one-time per project)

Both reads and writes need the same configuration. Store it in a `project_config.md` (or equivalent) in the working repo:

- **Org URL** — `https://dev.azure.com/{org}`
- **Project name** — `{Client} - {Project Name}`
- **Custom-field reference names** — many projects use custom fields for state descriptions (e.g. `Custom.CurrentState`, `Custom.FutureState`) instead of `System.Description`. Capture the exact field reference names.
- **Acceptance Criteria field** — usually `Microsoft.VSTS.Common.AcceptanceCriteria`, but worth confirming for non-Agile process templates.
- **Common parent IDs** — work-item IDs for umbrella stories under which defects/work get parented (e.g. one per phase / release).
- **Solution tags** — board tags used to group items by sub-product.
- **Severity / Users Impacted picklist values** — some orgs customise the wording (e.g. `"2 - Major Feature Broken (No workaround)"` instead of `"2 - High"`). Capture the exact picklist strings the org accepts.
- **"Tasks enabled?"** flag — some orgs disable Tasks; in that case `Bug` and `User Story` are the only valid defect/work types.

If no project config exists yet, the first invocation should ask the user for these and write the config so future invocations can read it.

### Auth — write identity matters

ADO writes (creating items, posting comments, state changes, linking, mentions, attachments) often need to be attributed to a *specific human user*, not a service principal. The default ADO MCP server typically authenticates as the org's SPN — that's a read identity on many tenants, and write operations attributed to it appear on the board under the SPN's name (which is rarely desired).

- **Reads** (queries, getting work items, listing comments) — fine via the MCP / SPN. No PAT needed.
- **Writes** — use a Personal Access Token (PAT) for the desired user identity, against the REST API directly. Don't delegate to a SPN-authenticated MCP for writes unless you've explicitly briefed it to use the PAT.

Convention:

- **PAT location**: configured per operator (local secrets store, env var, etc.).
- **Auth header**: `Authorization: Basic ` + base64 of `":<PAT>"` (empty username, colon, PAT).
- **Expiry tracking**: PATs expire. If your local secrets store tracks expiry, warn at 60 / 30 / 14 / 7 / 3 / 1 days remaining at session start.

### Comments cannot be retroactively re-authored

ADO returns `VS403664: you must be a creator of the comment to update it` on PATCH and DELETE for comments not authored by the calling identity. Consequence:

- If a comment was posted by the SPN, **only the SPN can delete it**. The user's PAT can't.
- If you need to swap a comment's content AND its author, the only path is: **delete-as-original-creator + post-new-as-desired-author**. There is no in-place identity swap.
- Best practice: always write comments through the right identity the *first* time. A wrong-author comment costs a delete + repost cycle.

### Plain-English voice on all field content and comments

ADO work items serve a mixed audience — UAT tester, PM, developer. Default voice is plain English the user would use about the app. This applies to:

- The Current State / Future State custom fields (or `System.Description` where used)
- Acceptance Criteria
- Every discussion comment (including `@mention` summary comments on parents)
- `Microsoft.VSTS.TCM.ReproSteps`, `Microsoft.VSTS.TCM.SystemInfo` on Bugs

**Avoid**: file paths, function names, library/framework references, CSS class names, internal GUIDs, technical jargon ("useCallback", "FormAccessDeniedError", "OData", "React Portal").
**Prefer**: what the user sees, what they tap, what they expect to happen. "Tap the Filter button" not "trigger the disclosure".

**Technical footnote when warranted** — at the bottom of a comment, in italics or as a smaller paragraph, with surprising constraints / library-version pins / reverted decisions. Skip entirely if the commit message already tells the story. The plain-English body must stand alone — a tester should never need the footnote to verify the fix.

### Parent linking via the relations API, NOT `System.Parent` on create

Setting `System.Parent` during item creation is silently ignored on many ADO process templates. Always:

1. Create the item without a parent reference.
2. Follow up with a relations API call (relationship type `System.LinkTypes.Hierarchy-Reverse`, target = umbrella ID).
3. Verify the link appears on the new item's "Related Work" tab before considering the create done.

### State semantics

Typical lifecycle (verify against your project's actual configuration):

- `New` — raised, not yet started.
- `Active` — work in flight.
- `Testing` — fix shipped to dev/UAT, ready for UAT verification. **`Doing` is not a valid state on the standard process templates** — confirm `Active` or `Testing` is what you want before invoking.
- `Resolved` — UAT-passed (Bug only on most templates).
- `Closed` — done, no further action.

When transitioning, the API may require a `System.Reason` value. Bugs and Stories have different allowed Reason values. If a PATCH fails with a Reason-required error, retry with a reasonable default (`Fixed and verified`, `Completed`, `Won't fix`, `Duplicate`) and surface to the user.

### Tag safety

Tags is a **semicolon-separated text field** (`System.Tags`). To add a tag without blasting existing ones:

1. GET the work item, read `System.Tags` (could be `""`, `"A; B; C"`, etc.).
2. Split on `;`, trim each, lowercase-compare to check the new tag isn't already present.
3. Append the new tag with `; ` separator.
4. PATCH with the full updated string.

To remove a tag: same pattern, filter out the matching entry (case-insensitive), join, PATCH.

**Never PATCH `System.Tags` with just the new tag value** — it overwrites the entire field.

### Title sanitisation

Some shell-based tool paths in the ADO MCP have encoding quirks with em-dashes (—) and ampersands (&) in titles. When invoking via shell-encoded paths, substitute:

- em-dash (—) → ` - ` (hyphen with spaces)
- `&` → ` and `

When invoking via the REST API with a JSON body, this is not necessary — UTF-8 passes through cleanly. Document the substitution in your report-back if you made one.

### Solution tags default from context

Default the solution tag (where the project uses them) based on which app / repo / discussion is in scope. Ask if uncertain — wrong solution tag means the item lands on the wrong board view.

---

## Procedure: Create Bug

Create a Bug with the canonical fields populated, parented under an umbrella, tagged, and in the right state.

### Inputs

1. **Title** — short, specific, under ~120 chars. Lead with the affected app/area to make the board scannable.
2. **Current State** — plain English; what the user sees, on which screen, with what trigger.
3. **Future State** — plain English; what should happen after the fix.
4. **Acceptance Criteria** — 2–5 testable bullets a UAT reviewer can tick off.
5. **Parent** — umbrella work-item ID. Suggest from configured common parent IDs based on the affected area.
6. **Tags** — default to the solution tag based on the affected app.
7. **Area Path / Iteration Path** — copy from the parent unless told otherwise.
8. **Initial state** — `New` if not started; `Active` if work in flight; `Testing` if the fix has already shipped.
9. **Severity / Users Impacted** — optional. Use the org's exact picklist values from project config.
10. **Linked commit** (optional) — if user says "fix is in `<sha>`", include a Fixed-in-Commit link.

### Workflow

1. Restate the inputs as a single block. Get user confirmation if anything was inferred.
2. Sanitise title per Shared conventions if invoking via a shell-encoded path.
3. POST to `_apis/wit/workitems/$Bug?api-version=7.1` with the field set. Use the user's PAT (Shared conventions / Auth).
4. After create, PATCH the new item to add the parent link via the relations API (type=parent).
5. Verify state, tags, parent link, and severity all stuck.
6. If a commit SHA was provided, link it explicitly (see **Link** procedure for the SHA-link pattern).
7. Report: new Bug ID, URL, parent confirmation, state, tags, any sanitisation deviations.

### Error handling

- **Acceptance Criteria not testable** — push back at draft time rather than POSTing. Reject aspirational AC ("the app should work well").
- **Multiple defects in one input** — push back and create two bugs. One bug per defect.
- **State `Testing` without shipped fix** — refuse. Don't put a bug into `Testing` unless the fix is committed AND pushed AND deployed.

### Quality checklist

- [ ] Title leads with the affected app/area
- [ ] Current State / Future State / AC all populated in plain English (not jargon)
- [ ] Parent link verified on Related Work tab
- [ ] Solution tag applied
- [ ] Severity / Users Impacted use exact picklist strings from project config
- [ ] Commit linked if provided

---

## Procedure: Create User Story

Create a User Story — typically a feature, work-tracking parent, or sprint epic. Stories almost always sit as a child of a Feature umbrella and a parent of multiple Bugs/Stories.

### Inputs

Same canonical fields as Bug, **except**:

1. **Severity / Users Impacted** — do NOT set on Stories. These are Bug-only fields. Setting them on a Story causes board-level confusion.
2. **Initial state** — almost always `New` (backlog) or `Active` (in flight). Stories don't enter `Testing` directly on creation — they progress through their children.
3. **Story Points / effort** — optional. Leave blank unless the user specifies.
4. **Stack Rank / Priority** — leave to the board owner unless the user specifies.

Current State / Future State / Acceptance Criteria apply to Stories the same way they apply to Bugs — populate them. A Story without AC is not deliverable.

### Workflow

Same as Create Bug except the work-item type is `User Story` and Severity / Users Impacted are omitted from the field set.

### Error handling

- **Story describes implementation tasks, not outcomes** — push back at draft time. Stories should describe an outcome the user gets, not a list of tasks. AC bullets describe how to verify the outcome happened, not the implementation steps.
- **8+ AC bullets** — push back; split the Story into two. AC count is a signal of scope.

### Quality checklist

- [ ] Outcome-focused title and Future State (not implementation-focused)
- [ ] AC bullets verify outcomes, not steps
- [ ] Parent is a Feature (or equivalent umbrella), confirmed before linking
- [ ] Severity / Users Impacted omitted (Bug-only fields)

---

## Procedure: Free-form Comment

Post a discussion comment that doesn't fit the resolution-note template. Most general-purpose ADO commenting flows here: status updates, @mentions, summaries on parents, hand-off notes, requests for clarification.

### Inputs

1. **Work-item ID(s)** — explicit list, or "the items we just actioned" (infer from session context, ask if uncertain).
2. **Comment body** — the user may dictate it; you may draft it from session context.
3. **@mention target(s)** — optional. Capture display name and VSID if known.

### Workflow

1. **Draft the comment in plain English first.** Apply the voice rule from Shared conventions strictly. If you find yourself writing component names or file paths, stop — that's the technical footnote bucket, not the main body.

2. **Structure** for a typical mixed-audience comment:

   ```html
   <p>Plain-English summary — one or two sentences in the language the user would use about the app.</p>

   <p>What to verify:</p>
   <p>1. Step one.</p>
   <p>2. Step two.</p>

   <p><em>Technical detail (optional, footnote):</em> short paragraph for the next dev.</p>
   ```

   The "What to verify" block is only relevant when announcing a fix to a tester. For status updates, hand-offs, or clarifications, omit it.

3. **@mention markup.** Mentions use a specific HTML pattern that triggers ADO's notification system:

   ```html
   <a href="#" data-vss-mention="version:2.0,<VSID>">@Display Name</a>
   ```

   The `<VSID>` is the user's Visual Studio identity ID (a GUID). Resolve via the identities API if not already known. The mention must use the API's POST path (not PATCH) for the `data-vss-mention` attribute to be preserved and the notification to fire.

4. **Work-item refs inline.** To link other work items inside the comment body, use `<a href="#" data-vss-id="NNNN">#NNNN</a>` — survives the POST and renders as a clickable card link.

5. **POST as the desired identity** via REST `POST /workItems/{id}/comments?api-version=7.1-preview.4` with `{"text": "<html>"}`. Use the PAT (Shared conventions / Auth). If posting many comments, batch via a small script with the PAT.

6. **Don't change state.** Posting a comment never auto-transitions the work item. If the user wants a state change too, run the Transition State procedure separately.

7. **Report** comment IDs and the author identity. Confirm at least one comment shows the desired human author, not the SPN — otherwise the PAT auth path didn't work.

### Error handling

- **Length.** ADO comments accept long HTML, but readers skim. Keep the plain-English body under ~150 words; if you need more, you probably want a Wiki page instead.
- **Existing duplicate.** Before posting, list comments on the target and skip if the same content already exists.
- **Quoting in shell.** Don't try to pass HTML comment bodies through shell strings — write a Python script with the content as triple-quoted raw strings, then execute. Saves rounds of escaping.

### Quality checklist

- [ ] Plain-English body stands alone without the footnote
- [ ] @mention markup uses the `data-vss-mention="version:2.0,<VSID>"` pattern
- [ ] Posted as the human author (verified in the response), not the SPN
- [ ] No state change side effect

---

## Procedure: Post Resolution Note

A *specific* shape of comment, used after a fix has shipped and the linked work item needs a structured plain-English note for UAT.

### Inputs

1. Work-item ID(s).
2. Commit SHA(s) on the branch.
3. Branch name (default to current branch).

### Output shape — strict template

```html
<p><strong>Resolution notes</strong></p>

<p><strong>What was happening:</strong> [plain-English description of the bug as the user experienced it]</p>

<p><strong>What we changed:</strong> [plain-English description of the fix from the user's point of view]</p>

<p><strong>What to test:</strong> [2–3 specific things a UAT reviewer should try]</p>

<p><strong>Commit:</strong> <code>&lt;sha&gt;</code> on <code>&lt;branch&gt;</code></p>

<p><em>Technical detail (optional, footnote only when warranted):</em> [next-dev note]</p>
```

The four bold sections are mandatory and in this order. The technical detail line is a footnote — italic, supplementary, skip entirely when the commit message already tells the story.

### Workflow

1. Confirm the target IDs and the commits.
2. For each target, list comments — if a Resolution notes comment with the same commit SHA already exists, skip.
3. Read each work item's title / description to draft the plain-English body. Read the commit message and (if needed) the diff to fill "What we changed". Convert into user-perspective language.
4. POST as the desired identity (Shared conventions / Auth). Don't change state.
5. Report a table: ID, title, comment ID, author.

### Error handling

- **Closed items.** Sometimes the user wants the note on an already-Closed item for the audit trail. Fine — post, flag in the report so the user can decide whether to remove it.
- **Umbrella stories** rarely warrant per-item resolution notes — they're not specific defects. Skip and flag.
- **Items not actually fixed by the cited commit.** If the diff doesn't touch the area the bug describes, push back rather than posting a misleading note.

### Quality checklist

- [ ] Four bold sections in the exact order: What was happening, What we changed, What to test, Commit
- [ ] Plain-English filter passed (no file paths, framework names, internal jargon)
- [ ] "What to test" steps are clickable actions a non-technical reviewer can take
- [ ] Posted as the human author, not the SPN
- [ ] Existing duplicate check ran before posting

---

## Procedure: Audit Story

Read-only. Score a User Story (or set of them) for completeness. Reports a gap list; doesn't modify anything.

### Inputs

1. **Target IDs** — explicit list, or a WIQL query (e.g. "every active story tagged `<tag>` in the current iteration").
2. **Audit depth** — quick (four-field check) or thorough (cross-checks + plain-English voice review).

Default: quick + the configured default tag + current iteration. Confirm before running on >20 items.

### What "well-formed" means

A story is well-formed when all four are true:

1. The configured Current State field is populated with plain English (1–3 sentences) describing how things work today.
2. The configured Future State field is populated with plain English (1–3 sentences) describing how things will work after the story ships.
3. Acceptance Criteria has 2+ bullets, each testable in the running system.
4. Title and Tags consistent with the story's content.

### Workflow

1. Get the target list via explicit IDs or WIQL.
2. For each story, read: `System.Title`, `System.State`, `System.Tags`, `System.Description`, the configured Current State and Future State fields, the Acceptance Criteria field, parent / iteration / area path, linked commit/PR relations.
3. Score each row:

   | ID | Title | Current State? | Future State? | AC? | Notes |
   |---|---|---|---|---|---|

   Use ✅ for "populated and substantive", ⚠ for "thin / placeholder", ❌ for "missing / empty".

4. **Thorough mode** also checks:
   - Does the Title align with what Future State describes?
   - Does AC cover the gap between Current State and Future State?
   - Tags consistent with siblings?
   - If state is `Testing`, are commits/PRs linked?
   - Plain-English voice — flag developer-jargon Current/Future State (file paths, library/framework references, component names).

5. **Report** three sections:
   - **Summary** — N audited, M well-formed, K with gaps. One sentence on the dominant gap pattern.
   - **Table** — the scoring table.
   - **Recommended actions** — one line per story with a gap, with the specific fix.

6. **DO NOT MODIFY.** This is read-only. If the user wants to fix the gaps, run a follow-up procedure explicitly (or create follow-up Bugs via Create Bug).

### What counts as "thin / placeholder"

- Sentences that just restate the title.
- "TBD", "TODO", "see description", "as discussed".
- Future State identical to Current State (one is wrong).
- AC bullets that are aspirational ("the app should work well") rather than testable.

Flag as ⚠ even if technically populated.

### Error handling

- **State `Testing` with no linked commit** is the most common red flag. Elevate in the recommended actions.
- **Description filled, custom fields blank** suggests someone audited the wrong field. Flag explicitly.
- **Don't audit Bugs through this procedure** — Bugs have a different shape (Repro Steps, System Info). If the user points this at a Bug, decline and suggest a Bug-specific audit instead.

### Quality checklist

- [ ] Read-only — no PATCH calls issued
- [ ] Scoring table includes ID, Title, the three populated-or-not columns, and a Notes column
- [ ] Recommended actions are specific per-story, not generic
- [ ] Thin/placeholder content flagged ⚠ rather than ✅ even when the field is non-empty

---

## Procedure: Transition State

Move a work item through its lifecycle. Most state changes are one PATCH; some require a Reason field.

### Inputs

1. **Work-item ID(s)** — explicit list.
2. **Target state** — must be a state the item's type and current state allow transitioning to.
3. **Reason** (optional, often required by the org's process) — if you don't supply one, the API may reject the PATCH with a reason-required error. Common defaults: `Fixed and verified`, `Completed`, `Won't fix`, `Duplicate`.

### Workflow

1. PATCH `_apis/wit/workitems/{id}?api-version=7.1` with body:

   ```json
   [
     { "op": "add", "path": "/fields/System.State", "value": "Testing" }
   ]
   ```

2. If the PATCH returns a `reason required` error, retry with an added `System.Reason` op:

   ```json
   [
     { "op": "add", "path": "/fields/System.State", "value": "Closed" },
     { "op": "add", "path": "/fields/System.Reason", "value": "Fixed and verified" }
   ]
   ```

3. Use the user's PAT (Shared conventions / Auth). State transitions are writes.
4. Verify the new state on the response. Report each transition as Updated / Failed.

### Error handling

- **`Doing` is not a valid state** on standard process templates (Bug and Story both expect `Testing`). API will reject — use `Active` or `Testing` instead.
- **Bulk transitions** — for >5 items, batch via a script. See **Bulk Update** procedure.
- **State + comment** — if the user wants a transition + a comment ("close #1234 with a note explaining why"), run Transition State then Free-form Comment.
- **Resolved vs Closed** on Bug. Resolved usually means UAT-passed but not yet swept; Closed means audit-trail final. Ask if uncertain which the user wants.

### Quality checklist

- [ ] Target state is valid for the item's type and current state
- [ ] Reason field included on the second attempt if first PATCH was rejected
- [ ] Each item's new state verified on the response, not assumed
- [ ] No accidental comment or assignment side effects

---

## Procedure: Reassign

Change ownership, parent, iteration, area path, or tags on an existing work item.

### Inputs

1. **Work-item ID(s)**.
2. **What to change** — one or more of:
   - **Assignee** — display name or email (resolve to user ID via the identities API if rejected)
   - **Parent** — new umbrella work-item ID. Old parent link must be removed first, then new one added.
   - **Iteration Path** — full slash-separated path string
   - **Area Path** — slash-separated, same shape as Iteration Path
   - **Tags** — add or remove specific values (see Shared conventions / Tag safety)

### Workflow

1. For **assignee**: PATCH with `[{"op": "add", "path": "/fields/System.AssignedTo", "value": "<email or unique name>"}]`.

2. For **iteration / area path**: PATCH with the slash-separated string under `/fields/System.IterationPath` or `/fields/System.AreaPath`.

3. For **parent change**:
   - GET the item, find the existing parent link (relation type `System.LinkTypes.Hierarchy-Reverse`).
   - Remove it via the relations API.
   - Add the new parent link with the relations API (type=parent).
   - Verify both: old link gone, new link present.

4. For **tags**:
   - GET the item, read `System.Tags`.
   - Split on `;`, trim, compare case-insensitively.
   - Append or remove as needed.
   - PATCH the full new string.
   - **Never overwrite without read-first** — Tags is a shared field that other automations may write to.

5. Use the user's PAT for all writes (Shared conventions / Auth).
6. Report what changed per item.

### Error handling

- **Bulk tag operations** — see **Bulk Update** procedure for the WIQL-driven batch pattern.
- **Iteration path typos** — copy from a known-good sibling rather than hand-typing.
- **`System.AssignedTo` values** — some endpoints want the email, others want the descriptor or VSID. If a value is rejected, try the email first; if that fails, resolve via the identities API and retry with the descriptor.

### Quality checklist

- [ ] Tags read-modify-write completed (no blanket overwrite)
- [ ] Parent change: old link removed AND new link added AND both verified
- [ ] Iteration path matches a sibling's exactly (copy/paste, don't retype)
- [ ] Assignee verified on the response

---

## Procedure: Link

Create a relationship between a work item and another item, a commit, or a PR.

### Inputs

1. **Source work-item ID** — the item to add the link to.
2. **Target** — one of:
   - Another work-item ID (with a relationship type: parent, child, related, predecessor, successor, etc.)
   - A commit SHA on a known branch in a known repo
   - A pull request ID

### Workflow

1. **Work-item-to-work-item**: relations API with the source ID, target ID, and relationship type. For parent: type=parent.

2. **Work-item-to-commit** — explicit linking is rare because commit messages with `AB#NNNN` auto-link. Use explicit linking only when:
   - The commit was already pushed before someone realised which item it fixed
   - The commit message format didn't include `AB#NNNN`

   API: PATCH the work item with a new relation of type `ArtifactLink`, attributes `name=Fixed in Commit`, URL `vstfs:///Git/Commit/<projectId>/<repoId>/<sha>`.

3. **Work-item-to-PR**: same pattern as commit, but attributes `name=Pull Request` and URL `vstfs:///Git/PullRequestId/<projectId>/<repoId>/<prId>`.

4. Use the user's PAT (Shared conventions / Auth).
5. Verify the link appears on the work-item's Related Work tab.

### Error handling

- **`AB#NNNN` in commit messages is the easy path.** If you're about to do explicit linking, check whether amending the commit message to include `AB#NNNN` would be simpler — but only if the commit isn't yet pushed.
- **Hierarchy-Reverse vs Hierarchy-Forward.** Parent relations exist as a *pair* — the parent has a Forward link to the child, the child has a Reverse link to the parent. Adding a parent link on the child does both sides automatically.

### Quality checklist

- [ ] Link verified on the source item's Related Work tab
- [ ] For commit links, project + repo IDs in the vstfs URI are correct
- [ ] For parent links, the reverse link appears on the parent (not just the child)

---

## Procedure: Bulk Update

Apply a change (state, tag, parent, iteration) across a queried set of work items. Used for sprint hygiene, end-of-iteration cleanup, batch closes.

### Inputs

1. **WIQL query** OR an explicit list of IDs.
2. **The change** — one or more PATCH operations to apply.

### Workflow

1. **Resolve the target set.**
   - If WIQL: build the query, run it, get the ID list. Show the count to the user.
   - If explicit IDs: use as given.
2. **Preview before mutating.** Show the user the IDs and the change you're about to apply. Wait for confirmation if the set is >10 items or the change is irreversible (close, parent change, tag removal).
3. **Apply.** For batchable ops (state, simple field updates), use the work-items batch endpoint to reduce REST chatter. For ops that require pre-read (tag add/remove, parent change), iterate one-by-one.
4. **Read-modify-write for tags.** Never blast `System.Tags` — read each item, modify the semicolon-separated string, write back.
5. Use the user's PAT for the writes.
6. **Report per-item outcome.** Summary table: ID, before, after, status (Updated / Failed / Skipped + reason).

### Error handling

- **Idempotency.** If the user re-runs the same bulk update, items already in the target state should be skipped, not re-PATCHed. Check current value before writing.
- **Iteration / area path bulk moves** — common cause of breakage when the path doesn't exist in the target. Verify the path is valid first.
- **Parent change in bulk** — moving N items to a new parent means N unlinks + N links. The unlink/link pair must succeed *together* per item — track failures atomically.
- **State transitions in bulk** — some Reason values are state-pair-specific (e.g. `Won't fix` is typically only valid Active→Closed). Pre-validate per current state before batching.

### Quality checklist

- [ ] Target set previewed to the user before mutating
- [ ] Confirmation taken for >10 items or irreversible changes
- [ ] Idempotent — items already in the target state skipped, not re-PATCHed
- [ ] Per-item outcome reported, not just aggregate success

---

## Relationship to existing skills

This skill **supersedes** the older `azure-devops-work-item-update` and `devops-project-manager` skills:

- `azure-devops-work-item-update` covers a subset (state, comments, assignment, bulk close) — `ado-card` covers the same surface plus the procedures it was missing (resolution-note template, link, free-form @mention, tag safety).
- `devops-project-manager` covers a subset (audit-story, create-bug) — `ado-card` covers the same surface plus create-story, free-form comment, transition state, reassign, link, bulk update.

For new project bootstraps, `ado-card` is the single skill to include for Azure DevOps card operations. The older skills can be retained for backwards compatibility or removed in a follow-up cleanup.

`azure-devops-sprint-report` is a separate concern (sprint-aggregated reporting) and is NOT superseded by this skill. Use it alongside `ado-card`.
