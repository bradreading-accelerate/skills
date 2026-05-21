---
name: accelerate-opportunity-bootstrap
description: Provision a new opportunity workspace in one command — create the local code folder (with .claude/skills + git), create the Microsoft Teams Sales channel inside the existing Accelerate Tech Team (via Graph API), provision the channel's SharePoint Files area, write a project CLAUDE.md that links to the SharePoint sales folder and standard templates, open the D365 opportunity record, and post the "opportunity added" notification to sales-ops Teams + D365. Triggered once an opportunity passes initial qualification.
metadata:
  status: scaffold
  routine: true
  pack: sales
---

# accelerate-opportunity-bootstrap

Orchestrates the "Initial Qualification = Yes" stage of the non-RFP sales flow into a single command. After this routine runs, James (or anyone working the opportunity) has a fully provisioned, skill-scoped workspace and can move straight to discovery.

## Workspace model

Each opportunity has **two paired locations**:

1. **Local code folder** (default: `C:\Dev\Accelerate\Sales\<opportunity-slug>\`) — for scripts, code, generated artefacts, the `.claude/skills/` sales pack, and a git working tree (backed by a GitHub repo). This is the workspace Claude operates in.
2. **SharePoint sales folder** — lives inside the new Sales channel's Files area in the configured Microsoft Teams Team. This is where client-facing artefacts (executed SOWs, signed POs, the formal proposal copy) get filed for the sales team to access. The local folder pushes finalised artefacts here.

The local folder's `CLAUDE.md` contains direct links to:
- The SharePoint sales folder (this opportunity's Files area)
- Standard templates on SharePoint:
  - **2026 SOW template** — `https://acceleratetechau.sharepoint.com/:w:/g/IQALZZCnuXveT7hVE8CVWiQeAV3RdLvqsrcCxm5vbMmBbSQ?e=gNJ4qX`
  - Proposal template — bundled with `accelerate-proposal-ppt` skill
- The D365 opportunity record

## What this routine does (in order)

1. **Validate inputs** — client name, opportunity name, primary contact, target Team name/ID. Slug for folder + channel naming.
2. **Provision the local opportunity workspace** at the configured opportunities root:
   - Create folder skeleton: `discovery/`, `proposal/`, `sow/`, `correspondence/`, `executed/`, `scripts/`, `.claude/skills/`.
   - `git init` and connect to a new GitHub repo (`accelerate-sales-<opportunity-slug>` under the org). Initial commit with `.gitignore` (excludes `executed/`, secrets, large binaries).
3. **Copy the sales pack** — read `C:\Dev\skills\manifests\sales-pack.json` and copy each declared skill folder into `.claude/skills/` within the workspace.
4. **Create the MS Teams Sales channel** via Microsoft Graph API:
   - Resolve the target Team by name or ID.
   - Create a private channel named `<Opportunity> — Sales` (or per convention to be confirmed).
   - Add James + the account manager as owners; configured stakeholders as members.
5. **Resolve the channel's SharePoint Files folder URL** — needed for the CLAUDE.md link and for downstream skills to upload artefacts.
6. **Write the project CLAUDE.md** at the workspace root, containing:
   - Opportunity context (client, contact, stage, referral source)
   - Live links: SharePoint sales folder, 2026 SOW template, proposal template path, D365 opportunity URL
   - The sales pack skill list (with brief one-line descriptions)
   - Reminder: artefacts get uploaded to the SharePoint sales folder via the SOW / proposal skills
7. **Open the D365 opportunity** by invoking the existing `accelerate-d365-opportunity` skill with the captured inputs. Drafts Account, Contact, Opportunity (with SPICED defaults); presents for James to review and commit.
8. **Post the "opportunity added" notification** to the sales-ops Teams channel — adaptive card with opportunity name, client, owner, links to the local folder, SharePoint sales folder, and D365 record.
9. **Create a D365 activity** (Task or Phone Call) on the opportunity for the discovery meeting, due in N days, assigned to the owner.

## Inputs

```yaml
opportunity_name: string         # required
client_name: string              # required
client_abn: string               # optional, looked up if missing
primary_contact:
  name: string
  email: string
  role: string
referral_source: enum            # microsoft-partner | existing-customer | warm-outreach | website | webinar
owner_email: string              # defaults to jdiekman@gmail.com
account_manager_email: string    # optional, defaults to owner
target_team_id: string           # the existing Accelerate Tech Team ID where the Sales channel will live
target_team_name: string         # alternative to ID; resolved via Graph
discovery_meeting_target_date: date  # optional
additional_channel_members: [string] # optional, by email
```

## Outputs

- New local opportunity folder with git init, `.claude/skills/` populated, project CLAUDE.md with live SharePoint + D365 links
- A new GitHub repo (or skipped if `--no-git` flag)
- A new private Teams Sales channel inside the configured Team
- A new D365 Opportunity record (drafted, awaiting commit)
- A Teams notification post in the sales-ops channel
- A D365 activity scheduled for the discovery meeting

## Dependencies (open questions narrowed)

- **Opportunities root** — confirm default `C:\Dev\Accelerate\Sales\<opportunity-slug>\`
- **Target Team name/ID** — James supplies per opportunity (e.g., one Team per major customer segment, or a single "Accelerate Sales" Team)
- **Sales-ops Teams channel** — to be created (see one-time setup task below); James will supply email addresses for members
- **GitHub org name** — for new repo creation
- **Graph credentials** — app reg details (client ID, tenant ID, secret/cert path); permissions per the table in the implementation summary

## One-time setup tasks (run once, not per-opportunity)

- Create the sales-ops Teams channel for notifications. Skill scaffold: `accelerate-sales-ops-channel-setup` (not yet created — minor one-shot, can be inlined into bootstrap's first run).
- Grant the Graph app registration the permissions listed in the project plan.

## Reusable patterns

- D365 env setup: `C:\Dev\skills\accelerate-d365-opportunity\SKILL.md`
- Skill file copy: PowerShell `Copy-Item -Recurse` from manifest entries
- SharePoint sharing-link resolution: Graph `/shares/{shareId}/driveItem` endpoint — needed to resolve the SOW template link into a downloadable drive item

## Verification

- Dry-run mode: `--dry-run` flag prints planned actions without creating folders, channels, repos, or D365 records.
- Live run against a "TestCo Pty Ltd" fake opportunity in a test Team:
  - Confirm local folder + git + `.claude/skills/` populated
  - Confirm Teams channel created and visible
  - Confirm CLAUDE.md links resolve (SharePoint sales folder URL, SOW template URL, D365 URL)
  - Confirm D365 opportunity drafted (status: not yet committed)
  - Confirm Teams notification posted
  - Confirm D365 activity scheduled

## Status

**Scaffold** — Phase 1. Implementation work begins once the open dependencies (Graph creds + GitHub org + opportunities root + sales-ops channel) are in place.
