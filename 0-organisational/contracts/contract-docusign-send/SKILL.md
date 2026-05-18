---
name: contract-docusign-send
description: Send an Accelerate Tech contractor agreement PDF to DocuSign to trigger e-signature by both parties (James Diekman + contractor director). Uses JWT-authenticated REST API calls against DocuSign Demo (sandbox) by default, flippable to production via env var. Signature and date fields are placed via invisible anchor tokens embedded in the contract template. Use whenever the user asks to "send for signing", "send to DocuSign", "trigger signing", "kick off the signature workflow", or supplies a contract PDF and asks to dispatch it for e-signature.
---

# Contract → DocuSign Send

Sends an Accelerate Tech contractor agreement PDF to DocuSign for e-signature. James Diekman signs first as Principal director (Sentient Dynamics Pty Ltd), then the contractor's director signs. Sandbox (demo) by default; production is one env-var flip.

This skill assumes the contract has already been reviewed (use the `contractor-agreement-review` skill first if not).

## When to run

- The user supplies a contract PDF and says "send for signing", "send to DocuSign", "kick off signing", or similar.
- The contract has been reviewed and is ready to go out.

## When NOT to run

- The contract still has unresolved 🔴 issues from review — fix those first.
- The PDF is missing the required anchor tokens (see "Template requirements"). The skill will detect this and stop with a clear message.

## One-time setup

The first run on a given machine needs DocuSign credentials. If `~/.docusign/.env` doesn't exist, run the setup script and follow the prompts:

```powershell
python "C:\Users\JamesDiekman\.claude\skills\contract-docusign-send\scripts\setup.py"
```

The setup script:

1. Walks the user through creating a DocuSign developer account at https://developers.docusign.com/ (if they don't have one).
2. Walks them through creating an Integration Key in **Admin → Integrations → Apps and Keys**.
3. Generates an RSA keypair locally (or asks the user to paste an existing private key).
4. Prints the consent URL — the user opens it once in a browser to authorise their app to impersonate them via JWT.
5. Tests the connection by calling `Users::getInformation` against the demo account.
6. Writes credentials to `C:\Users\JamesDiekman\.docusign\.env` and the private key to `C:\Users\JamesDiekman\.docusign\private.key`.

If setup has already been done, skip this step.

## Template requirements

For the skill to place signature/date fields correctly, the contract PDF must contain four invisible anchor tokens on the execution page. These should be **1pt, white font** so they don't appear in the rendered document but DocuSign can still find them.

| Token | Where to place it | Field placed |
|-------|-------------------|--------------|
| `\sd_sig\` | On the "Signature of director" line in the **Sentient Dynamics** signature block | Signature tab for James |
| `\sd_date\` | On the "Date" line in the **Sentient Dynamics** signature block | Date-signed tab for James |
| `\cv_sig\` | On the "Signature of director" line in the **Contractor** signature block | Signature tab for contractor |
| `\cv_date\` | On the "Date" line in the **Contractor** signature block | Date-signed tab for contractor |

These tokens go into the master contract template (the document that generates the per-contractor PDFs), not into each individual PDF. Add them once and every future contract will be auto-tagged.

The skill checks for these tokens before sending. If any are missing, it stops with a list of what's missing and asks the user to update the template.

## Workflow

1. **Locate the contract PDF.** The user supplies a path or references it from earlier in the conversation.

2. **Verify anchors are present.** Run the bundled `send_envelope.py --check-anchors <pdf>` first. If any tokens are missing, stop and tell the user which ones — don't try to send.

3. **Gather signer info from the user.** Ask via `AskUserQuestion` for the contractor signer's name and email. James's name + email come from `~/.docusign/.env` (set during setup). If a single question with multiple fields isn't clean, ask one question at a time.

4. **Send the envelope** using:

   ```powershell
   python "C:\Users\JamesDiekman\.claude\skills\contract-docusign-send\scripts\send_envelope.py" `
     --pdf            "<path-to-contract.pdf>" `
     --contractor-name "<Director Name>" `
     --contractor-email "<director@company.com>" `
     --subject        "<optional custom email subject>"
   ```

   Defaults if `--subject` omitted: `"Contractor Agreement for signature — <ContractorEntity from PDF>"`.

5. **Report back to the user**: envelope ID, the two recipient emails, and a one-line "sent — both parties will receive an email from DocuSign within ~1 min."

## Environment switch (sandbox vs production)

The `~/.docusign/.env` file holds:

- `DOCUSIGN_INTEGRATION_KEY`
- `DOCUSIGN_USER_ID`
- `DOCUSIGN_ACCOUNT_ID`
- `DOCUSIGN_PRIVATE_KEY_PATH`
- `DOCUSIGN_ENV` — either `demo` (default) or `production`
- `DOCUSIGN_SENDER_NAME` — defaults to "James Diekman"
- `DOCUSIGN_SENDER_EMAIL` — must be set during setup

To go live: change `DOCUSIGN_ENV=demo` to `DOCUSIGN_ENV=production` in `~/.docusign/.env` after promoting the integration key to production via the DocuSign Admin → Apps and Keys page, and re-running the consent URL against `account.docusign.com` (not `account-d.docusign.com`).

**Don't flip to production until you've sent at least one envelope in demo and confirmed the anchor placement is correct.** Wrong placement in production wastes envelopes and confuses recipients.

## Signing order

- Routing order 1: **James Diekman** (Sentient Dynamics director) — signs first.
- Routing order 2: **Contractor director** — receives the signing request only after James has signed.

This is the default for our agreements (Principal signs first). If a contractor insists on signing first, override by setting `--contractor-routing 1 --principal-routing 2` on the send command — but document why.

## After sending

Echo back to the user (don't dump the full envelope JSON):

- Envelope ID
- Recipient emails (both)
- Direct link to the envelope in DocuSign UI (the script prints this on success)
- One-line status: "Both parties will receive an email from DocuSign within ~1 min."

If they ask about status later, point them to `https://demo.docusign.net` (or `https://app.docusign.com` for production) → Manage → Sent. A `check_status.py` is bundled for programmatic checks but most of the time the UI is faster.

## Things this skill deliberately does not do

- **Doesn't modify the contract.** It only sends. If 🔴 issues exist from review, they must be fixed in the source PDF before sending.
- **Doesn't auto-fill the contractor name on the execution page.** That comes from the contract generator upstream — the contractor's name is already preprinted as text in the PDF.
- **Doesn't store contractor contacts.** Each send asks fresh. If you want a contacts source, that's a future enhancement.
- **Doesn't track or notify on completion.** DocuSign handles signing-complete notifications via email. If you want webhooks/automation on completion, that's a future enhancement.

## Errors and recovery

- **`Missing anchor tokens`** → update the source template, regenerate the PDF, retry.
- **`401 / consent required`** → user needs to re-open the consent URL (printed by setup script). This happens on first run and any time the integration key changes scopes.
- **`USER_LACKS_PERMISSIONS`** → the impersonated user doesn't have permission to send envelopes; fix in DocuSign Admin → Users.
- **`INVALID_REQUEST_BODY` with reference to recipient/tabs** → usually an email format issue or a misnamed anchor. Print the offending recipient block and ask the user to verify.

Don't silently retry on auth errors. Surface them with the underlying message so the user can fix.
