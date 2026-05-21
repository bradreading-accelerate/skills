---
name: accelerate-lead-intake
description: Background routine that watches the Accelerate Tech shared sales distribution list / mailbox for new inbound leads (website form submissions, referrals, warm outreach replies). Drafts a lightweight CRM record, posts a summary to the sales-ops Teams channel for triage, and queues the lead for the human qualification call. Triggered on a Cron schedule.
metadata:
  status: scaffold
  routine: true
  pack: (external) — installed at user/org level via CronCreate, not per-opportunity
---

# accelerate-lead-intake

A scheduled routine that turns inbound emails on the sales distribution list into queued, triaged leads — without auto-qualifying them. The human qualification call is still the gate; this routine just ensures nothing slips through and that every lead arrives with a draft record and a clean Teams notification.

## What this routine does (per Cron tick)

1. Read new (unread) messages from the shared sales DL since the last run.
2. For each message:
   - Extract sender, subject, body, attachments.
   - Classify the source: referral / existing customer / warm outreach / website form / webinar.
   - If from website form: parse the structured fields.
3. Draft a lightweight D365 lead/contact record (Account stub + Contact + capture the message body as a note).
4. Post an adaptive card to the sales-ops Teams channel: "New lead — <Client> — <Source> — Reply or run `/qualify`".
5. Mark the message read; record the lead ID in a state file so duplicates are not re-processed.

## Inputs

- Cron schedule (default: every 15 minutes during business hours, hourly otherwise)
- Shared mailbox address (TBC — pending the org's DL routing change)
- Sales-ops Teams channel ID

## Outputs

- Draft D365 lead/contact records
- Teams notifications to the sales-ops channel

## Dependencies (open questions)

- Shared DL address — the org is still configuring this
- Microsoft Graph mailbox read permissions (delegated or app)
- D365 lead vs contact entity preference for inbound leads

## Reusable patterns

- Use the `claude_ai_Microsoft_365` MCP tools (`outlook_email_search`) for read access
- Mirror the D365 connectivity pattern from `accelerate-d365-opportunity`

## Verification

- Send a test email to the shared DL → confirm Teams card appears within one Cron tick
- Confirm draft D365 record created (without auto-promoting to opportunity)
- Confirm second tick doesn't duplicate the lead

## Status

**Scaffold** — lower priority per the plan. Implement after Phase 1–5.
