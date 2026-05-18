---
name: contractor-agreement-review
description: Review an Accelerate Tech / Sentient Dynamics Pty Ltd contractor agreement PDF before James signs it. The template is approved and reused for every new subcontractor, so the review focuses on instance-specific data (parties, ABNs, day rate, term, schedule, dates), typos and template-fill errors that slip through, internal cross-reference and numbering integrity, and consistency between the parties named in the body and on the execution page. Use whenever the user asks to review a contractor/subcontractor agreement, asks "look at this before I sign", references a Contract Review folder under Personnel, or supplies a PDF named like "Accelerate Tech - Contractor Agreement - <Company> Pty Ltd.pdf".
---

# Contractor Agreement Review

Reviews a finalised contractor agreement PDF generated from Accelerate Tech's approved template, against the known template constants and the instance-specific data that varies each time. Produces a structured markdown review the user can scan before signing.

The template itself is not under review — only this specific filled-in copy. Don't suggest restructuring clauses or rewriting language the template already commits to.

## When to run

- The user shares a contractor agreement PDF and asks to review it.
- A file like `Accelerate Tech - Contractor Agreement - <Company> Pty Ltd.pdf` shows up in the conversation.
- The user says "before I sign", "review this contract", "check this subcontractor agreement".

If the file isn't obviously a contractor agreement generated from this template (e.g. it's an NDA, MSA, employment contract, or a contractor agreement for a *different* principal), stop and tell the user — this skill is scoped to Accelerate Tech contractor agreements.

## Template constants (always true unless the user says otherwise)

Use these as the source of truth. Anything in the PDF that contradicts them is a defect.

- **Principal name**: `Sentient Dynamics Pty Ltd`
- **Principal ABN**: `34 643 245 229` (format: `XX XXX XXX XXX`, 11 digits)
- **Principal trading name**: `Accelerate Tech`
- **Principal address**: `level 26, 44 Market Street, Sydney NSW 2000`
- **Principal signing director**: `James Diekman`
- **Standard term**: 6 months
- **Standard notice period**: 1 week (either party)
- **Standard restraint**: 12 months non-solicit
- **Standard invoice cadence**: fortnightly
- **Standard equipment arrangement**: BYOD — contractor provides their own equipment (Clause 3). If Accelerate is supplying a laptop/hardware to this contractor, that needs to be reflected either by amending Clause 3 or by an explicit equipment list in the Schedule.
- **Governing law**: NSW
- **Clause count**: 18 numbered clauses + Schedule + Execution page

If any of these have changed for this contractor (e.g. a longer term was agreed, a different rate structure), the user will tell you — otherwise treat deviations as suspect.

## Australian ABN rule

An ABN is **11 digits** displayed as `XX XXX XXX XXX` (2-3-3-3). If the contractor's ABN is shown in any other grouping (e.g. `4-4-3`), or has fewer/more than 11 digits, flag it as a formatting issue **and** as needing verification — the underlying digits may also be wrong. The user should sanity-check against [abr.business.gov.au](https://abr.business.gov.au) before signing.

## Workflow

1. **Read the PDF** using the `Read` tool. PDFs come back as page-by-page document content — read every page including the Schedule and Execution page.

2. **Extract the variable data** into a mental table before scanning for issues:
   - Contractor entity name + ABN + trading name + address
   - Contractor signing director name(s)
   - Agreement date
   - Day rate / fee structure (from Schedule)
   - Term length (Clause 1)
   - Notice period (Clause 8)
   - Invoice cadence (Clause 4)
   - Equipment arrangement (Clause 3 — BYOD by default; flag if Accelerate is supplying anything)
   - Restraint period (Clause 11)
   - Description of Services + Scope of Services (Schedule)
   - Any non-standard terms in the Schedule (hours, location, probation, anything beyond the three template fields)

3. **Run the checklist** in the next section. Don't skip items even if early checks pass — typos and numbering bugs hide in the middle of long clauses.

4. **Produce a 1-page Word report** using the bundled script — see "Generating the Word report" below. Save it alongside the source PDF (same folder) with filename `<original PDF basename> - Review.docx`.

5. **Echo a short summary in chat** — the section headings (🔴 / 🟡 / 🟢) with counts, plus the verdict line. Don't repeat the whole table inline; the .docx is the artefact. Tell the user where the file was written.

## Checklist

### A. Parties block (top of agreement)

- [ ] Label says "**Contractor**" not "Contactor", "Contracter", "Contracto". The missing-r typo is a known recurring defect in this template.
- [ ] Principal block matches the template constants exactly (name, ABN, trading name, address).
- [ ] Contractor entity name, ABN, trading name, and address are all filled in (no placeholder text like `[Company]`, `<ABN>`, `XXX`).
- [ ] Contractor ABN passes the format rule above.

### B. Clause-by-clause integrity

For each numbered clause 1–18:

- [ ] Subclauses go `(a), (b), (c), …` with no repeats and no gaps.
- [ ] Sub-items under a subclause go `(i), (ii), (iii), …`.
- [ ] Every cross-reference of the form "clause N" or "clause N(x)" points to the **right** clause. A common bug: the dispute-resolution clause (15) references "this clause 14" because it was renumbered without updating cross-refs. Walk every cross-reference and confirm.
- [ ] No dangling references to clauses, schedules, or defined terms that don't exist.

### C. Defined terms

- [ ] Any capitalised term used as if defined (`Client`, `Services`, `Schedule`, `GST Law`) is actually defined or unambiguously refers to a labelled section.
- [ ] Lowercase usages of would-be defined terms (e.g. "the client" in clause 2(d)) — flag as ambiguous but classify as **minor** unless materially affecting an obligation.

### D. Schedule

- [ ] Service fee is filled in with a concrete number and currency, and states whether GST is inclusive or exclusive (template default is GST exclusive).
- [ ] Description of Services and Scope of Services are filled in with the actual contractor's role, not placeholder text from a prior contractor.
- [ ] Any acronyms used in the Schedule (e.g. "AT team") are either obvious from context or defined elsewhere — flag undefined acronyms as **minor**.
- [ ] If the user has mentioned hours/days, work location (remote/onsite), probation, or any other special arrangement when sharing the contract, confirm it is reflected somewhere in the Schedule or body. The template's Schedule only captures fee + description + scope — extra arrangements need to be explicitly added.

### E. Equipment (Clause 3)

- [ ] Clause 3 reads as the standard BYOD clause: contractor provides own equipment, Principal-supplied equipment (if any) remains Principal's property.
- [ ] If Accelerate is actually providing a laptop or other hardware to this contractor, that arrangement should be reflected — either by amending Clause 3 or by adding an explicit "Equipment provided by Principal" item to the Schedule. Otherwise the BYOD default applies.
- [ ] Mark as 🟡 "verify with user that BYOD is the agreed arrangement for this contractor" unless the user has already confirmed equipment provision either way.

### F. Execution page

- [ ] Principal company name on execution page = Principal in parties block.
- [ ] Contractor company name on execution page = Contractor in parties block.
- [ ] Signing director on Principal side = `James Diekman` (preprinted is fine; verify spelling).
- [ ] Signing director on Contractor side matches the director(s) the user expects for that company.
- [ ] If either company has more than one director, both signature blocks are usable (i.e. the second block isn't accidentally removed or marked unused).
- [ ] s.127 Corporations Act 2001 (Cth) reference appears for both parties.

### G. Date sanity

- [ ] Agreement date is reasonable relative to today (not months in the past, not far in the future). If it's a few days in either direction, note it for the user to confirm — sometimes intentional, sometimes a leftover from a draft.

### H. Known template features (NOT defects — only mention if the user specifically asks)

These are baked into the approved template. Don't flag them as issues:

- Asymmetric remediation periods in clause 9 (Contractor gets 7 days, Principal gets 14 days).
- 12-month non-solicit restraint (clause 11).
- IP automatic vest in Principal + irrevocable power of attorney (clause 7).
- "Notices deemed received at time of sending" by email (clause 18(e)).
- No moral-rights consent or waiver.
- Dispute resolution requires mediation under NSW Law Society rules before court/arbitration.

You can mention them in a *brief* "Template features worth being aware of" appendix only if the user asks for a deeper review.

## Severity rules

- **🔴 Issues to fix** are objective defects: typos, broken cross-references, wrong ABNs, missing fields, numbering bugs, parties not matching between body and execution page. These should be fixed in the source document before signing.
- **🟡 Items to verify** are correctly-filled fields whose *correctness* the skill can't determine on its own: was the day rate $950/day actually agreed? Is the 6-month term right? Is BYOD the right equipment arrangement? Is the date intentional?
- **🟢 Minor observations** are nits and template artefacts that don't block signing but the user might want to know — undefined acronyms, lowercase would-be defined terms, formatting inconsistencies.

The **verdict** is one sentence: whether, in your view, the document is ready to sign once 🔴 items are fixed and 🟡 items are confirmed. No long sign-off paragraph.

## Generating the Word report

The deliverable is a **1-page .docx** produced by `scripts/generate_report.py` (bundled with the skill).

### Report data shape

Build a JSON object with this shape and write it to a temp file:

```json
{
  "contractor_entity": "ConsultantVision Pty Ltd",
  "principal_entity": "Sentient Dynamics Pty Ltd (Accelerate Tech)",
  "agreement_date": "21 May 2026",
  "review_date": "18 May 2026",
  "reviewer": "James Diekman",
  "verdict": "One sentence summarising readiness to sign.",
  "issues_to_fix": [
    {"location": "Clause / page", "issue": "One-line description"}
  ],
  "items_to_verify": [
    {"item": "Field name", "found": "What the PDF shows", "verify": "What to confirm"}
  ],
  "minor_observations": [
    "Bullet point",
    "Another bullet"
  ]
}
```

Any list can be empty — the script writes "None." in that section.

### Running the script

1. Write the JSON spec to a temp file, e.g. `%TEMP%\<contractor>-review.json`.
2. Decide the output path: same folder as the source PDF, filename `<original PDF basename> - Review.docx`.
3. Run:

   ```powershell
   python "C:\Users\JamesDiekman\.claude\skills\contractor-agreement-review\scripts\generate_report.py" `
     --input  "<json-path>" `
     --output "<docx-path>"
   ```

4. Confirm the file was written (the script prints the output path on success) and tell the user where it is.

The script is tuned to keep everything on one page — A4, 1 cm vertical / 1.4 cm horizontal margins, Calibri 8.5–10.5pt, tight tables. If the report would clearly overflow (e.g. more than ~10 🔴 items + ~10 🟡 items + ~6 🟢 bullets), trim wording rather than letting it wrap to page 2. Be concise in the `issue` / `verify` / bullet text — full sentences are fine, but no paragraphs.

### Don't dump the full report in chat

After generating the .docx, the chat summary is just:

- Counts per section: `🔴 N  🟡 M  🟢 K`
- The verdict line
- The absolute path to the written .docx

If the user wants details, they open the file. The .docx is the artefact, not a duplicate of an inline report.

## Examples of issues this skill has caught in past reviews

These are real defects from prior runs. Use them to calibrate what counts as a 🔴 vs 🟡 vs 🟢.

- 🔴 Party label spelled "Contactor" instead of "Contractor".
- 🔴 Contractor ABN displayed as `3562 3050 233` (4-4-3) instead of `35 623 050 233` (2-3-3-3) — needs format fix AND digit verification.
- 🔴 Clause 14 has two subclauses labelled `(a)` ("Definitions" and "Prices exclude GST"), shifting every downstream subclause and breaking the internal cross-reference at 14(c)(i) which points to "clause 14(b)".
- 🔴 Clause 15(a)(i) says "comply with this **clause 14**" — should be clause 15 (self-reference to the dispute-resolution clause itself).
- 🟡 Agreement dated 4 days in the future — confirm intentional.
- 🟡 Day rate of $950 GST exclusive — confirm matches what was negotiated.
- 🟡 6-month term — confirm matches what was agreed.
- 🟡 Clause 3 leaves contractor on BYOD — confirm Alex is bringing his own laptop, or amend if Accelerate is supplying hardware.
- 🟡 Invoice cadence fortnightly — confirm this matches what was agreed (some contractors run weekly or monthly).
- 🟡 Notice period 1 week — confirm acceptable to both sides.
- 🟢 "AT team" used in Schedule without being defined as Accelerate Tech.
- 🟢 Clause 2(d) refers to "the client" (lowercase, undefined) — meaning is contextually clear but technically ambiguous.

## After the review

After producing the report, ask the user if they want you to:
1. Draft a short list of changes to send to whoever maintains the template / generates the PDF (useful when 🔴 items are template-fill errors rather than one-off mistakes).
2. Move on to something else.

Don't auto-draft the change-list — wait for the user to ask.
