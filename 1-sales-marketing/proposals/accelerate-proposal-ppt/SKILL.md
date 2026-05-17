---
name: accelerate-proposal-ppt
description: >
  Generate professional consulting proposals for government and enterprise clients
  using the Accelerate Tech PowerPoint template and a multi-agent consensus process. Use this
  skill whenever the user asks to create a proposal, write a pitch deck, prepare a client
  presentation, draft a project proposal, build a sales deck, or generate proposal content for
  PowerPoint. Also trigger when the user mentions "proposal for [client]", "pitch to [agency]",
  "proposal deck", "client presentation", or asks to turn an estimate into a proposal. This skill
  generates structured content - it does NOT create PowerPoint files programmatically.
---

# Accelerate Proposal Generator

Generate concise, high-impact consulting proposals for government and enterprise clients. The output is structured content organized by slide, ready for the user to populate into the Accelerate Tech PowerPoint template. This skill is often triggered from the Claude add-in inside PowerPoint, so the user is already in their presentation when they invoke it.

The quality bar is high: every proposal goes through a six-perspective review process before final output. The target reader is a decision maker who has 15 minutes, wants to know what the problem is, what you'll do about it, what it costs, and why they should trust you.

**Important**: Show the multi-agent review process to the user. Display each agent's feedback and the debate resolutions before presenting the final content. This transparency helps the user understand the reasoning behind content choices and gives them the opportunity to weigh in before final output.

## Workflow

### Step 1: Parse the Estimate

Read the estimate spreadsheet provided by the user. Extract data from two tabs only:

**Payment Milestones tab** - pull all rows:
- Milestone name and number
- Percentage of total
- Amount (ex GST and inc GST)
- Due date
- Acceptance criteria

**Project Timeline tab** - pull:
- Project date range (start to end)
- Phases with durations and date ranges
- Milestone markers and their dates

Also pull from the Config tab:
- Project name
- Client name
- Prepared by
- Pricing model
- Total project value (ex GST and inc GST)

Use Python with openpyxl or pandas to read the spreadsheet. Store the extracted data as structured variables for use in content generation.

**Fixed-price rule**: When the pricing model is "Fixed Price", the proposal must NEVER expose days, rates, hourly costs, contingency percentages, or resource breakdowns to the client. The client sees only: milestone names, milestone percentages, amounts (ex GST), due dates, and acceptance criteria. The internal estimate detail (days per phase, rate bands, contingency) is for our planning only and must not appear anywhere in the proposal output. This applies to all slides including timeline, investment, and approach.

### Step 2: Gather Customer Context

Ask the user for the customer background. Prompt with:

> I've read the estimate for **[Project Name]** for **[Client]**.
>
> To build the proposal, I need some background. You can paste a brief, notes from a call, or just answer these questions:
>
> 1. **Who's authoring this proposal?** (Name, title, and contact details for the cover slide and next steps. Include all contacts if multiple.)
> 2. **What's their current situation?** (How do they handle this today? What systems/processes are in place?)
> 3. **What's the pain?** (What's broken, slow, risky, or costing them money? What triggered this project?)
> 4. **What outcome do they want?** (What does success look like for them?)
> 5. **Any political context?** (Upcoming deadlines, ministerial priorities, audit findings, budget cycles?)
> 6. **Who's the decision maker?** (Role, what they care about most)
> 7. **Any similar projects we can reference?** (Past work for similar agencies or similar solutions we've delivered - social proof matters for buyers)
> 8. **Any inclusions/exclusions to note?** (e.g. "All infrastructure costs included during POC. Post-POC hosting subject to separate agreement.")

If the user provides a brief document or unstructured notes instead, extract answers to these questions from the material and confirm your understanding before proceeding.

Wait for the user's response before moving to Step 3.

### Step 3: Generate Initial Draft

Write a first-pass draft for all slides (see Slide Structure below). At this stage, focus on:
- Getting the facts right (dates, amounts, milestones from the estimate)
- Framing the situation clearly using the SCR framework
- Keeping each slide to slide-appropriate content lengths (these are slides, not documents)
- Using the client's language and terminology, not consultant jargon

### Step 4: Multi-Agent Consensus Review

This is the core quality mechanism. Run six distinct perspective reviews on the draft. Each agent has a specific lens and set of concerns. Cycle through them in order, collecting specific feedback from each.

For each agent, adopt that perspective fully. Read the entire draft through their eyes. Provide 2-4 specific, actionable suggestions. Flag anything that would make this person hesitant, confused, or unimpressed.

**Display format**: Show each agent's review to the user as you go:

> ### Agent Name Review
> **Perspective**: one-line description of who they are
> - Feedback point 1
> - Feedback point 2
> - Feedback point 3

After all six agents have reviewed, show the debate tensions and resolutions before presenting the final output.

**Agent 1 - THE PROSPECT (Decision Maker)**
You are a Director or business owner reviewing vendor proposals. You care about:
- Does this proposal show they actually understand my problem, or is it generic?
- Can I defend this spend?
- What are the risks if this goes wrong? Are they addressed?
- Is the timeline realistic?
- Will my team actually adopt this, or will it sit unused?

Review the draft and note where it feels generic, where risk isn't addressed, and where the value case is weak.

**Agent 2 - THE TECHNICAL CONSULTANT**
You are the lead developer who will deliver this project. You care about:
- Are the technical claims accurate and deliverable?
- Is the timeline honest, or are we setting ourselves up to fail?
- Are there technical risks the proposal should acknowledge?
- Does the approach section actually describe what we'll build, or is it vague hand-waving?
- Would I be comfortable signing up to deliver what this proposal promises?

Review the draft and flag any overclaims, vague technical descriptions, or unrealistic commitments.

**Agent 3 - THE PRE-SALES LEAD**
You are responsible for winning this deal. You care about:
- Is the value proposition crystal clear in the first 30 seconds?
- Does the pricing feel structured and fair, or will it trigger pushback?
- Is there enough urgency without being pushy?
- Are we differentiated from competitors, or could any vendor have written this?
- Does the proposal build enough confidence to get a yes?

Review the draft and note where the value case is buried, where urgency is missing, and where differentiation is weak.

**Agent 4 - THE CEO (James Diekman)**
You are the CEO of Accelerate Tech, a boutique consultancy. You care about:
- Does this reflect our brand - pragmatic, senior-led, no-nonsense delivery?
- Are we positioning for a long-term relationship, not just a transaction?
- Is the tone right - confident but not arrogant, direct but not aggressive?
- Would I be proud to present this?
- Are we leading with trust and track record?

Review the draft and note where the tone is off, where brand positioning is weak, and where it feels transactional.

**Agent 5 - THE PROCUREMENT REVIEWER**
You review proposals against procurement or purchasing criteria. You care about:
- Are deliverables clearly defined with measurable acceptance criteria?
- Is the payment structure tied to verifiable milestones?
- Are risks acknowledged with mitigation strategies?
- Does this meet value-for-money requirements?
- Can I map this to evaluation criteria?

Review the draft and flag anything that would fail a procurement review - vague deliverables, unclear milestones, missing risk acknowledgment.

**Agent 6 - THE END USER CHAMPION**
You are a team leader whose staff will use whatever gets built. You care about:
- Will my team actually understand and use this? Or will they fight it?
- Is training and handover addressed, or do we get dumped with a system and no support?
- Does the proposal acknowledge change management?
- Are the day-to-day benefits clear, not just executive-level outcomes?
- Will this make my team's life easier or harder during the transition?

Review the draft and note where adoption risk is ignored, where end-user benefits are missing, and where handover feels thin.

### Step 5: Debate and Synthesis

After collecting all six perspectives, identify the tensions. Common tensions include:

- Pre-sales wants urgency language vs. Procurement wants measured, evidence-based tone
- CEO wants relationship framing vs. Prospect wants hard deliverables and accountability
- Technical wants honest risk disclosure vs. Pre-sales wants confidence
- End User wants extensive training detail vs. keeping the proposal tight

For each tension, decide which perspective serves the target reader best. Decision makers generally favour:
- Specificity over aspiration
- Risk acknowledgment over blind confidence
- Measurable outcomes over vague benefits
- Clear accountability over relationship warmth

Write the resolution for each tension, then produce the final draft incorporating the best suggestions from all six agents.

### Step 6: Anti-AI Writing Pass

Run the /anti-ai-writing skill on the final content. This pass is critical. Readers who see dozens of proposals will spot AI-generated content immediately, and it undermines trust.

The test is simple: would a tired consultant writing this at 10pm on a Sunday night phrase it this way? If the sentence sounds like it's performing competence rather than just being competent, rewrite it.

Specific patterns to catch and fix:
- **Banned words**: leverage, utilise, utilize, streamline, empower, robust, seamless, cutting-edge, holistic, transformative, drive (as in "drive outcomes"), comprehensive, innovative, real (as filler, e.g. "real problems" - just say "problems" or "several problems")
- **Filler phrases**: "In today's landscape", "It's worth noting", "This ensures that", "At its core", "Going forward"
- **AI sentence structure**: Three parallel clauses connected with commas and "and" at the end. AI loves this pattern. Break it up. Use short sentences. Then a longer one. Mix it.
- **Over-qualification**: "full audit logging" -> "audit trail". "Guided submission wizard" -> "a wizard that walks teams through submission". Don't stack adjectives.
- **Missing social proof**: If the user provided a comparable project, weave it in naturally: "We recently delivered a similar [solution] for [Client]. Same stack, similar requirements." Don't oversell it.
- **No em dashes**
- **No bullet points that all start with the same word**
- **Connectors**: Vary them. Not every transition needs "This" or "The". Start some sentences with the subject. Start others with a condition or context.

### Step 7: Present Final Content

Output the final proposal as structured markdown. Each slide section should include:
- Slide number and title
- The visual format description (so the user or pptx skill knows what to build)
- The actual content, clearly structured

Tell the user: "Here's your proposal content, organized by slide. The content is ready to populate into your Accelerate Tech template."

## Slide Structure

The proposal follows this exact slide order. Slides 1-7 are the core proposal. Appendix slides (architecture diagrams, process flows) are handled by separate skills and are optional.

### Slide 1: Cover
**Layout**: Cover with photo (Layout 0)

- **Client name**: Large, bold (e.g. "M&J CHICKENS")
- **Project name**: Smaller, below client name (e.g. "AI Outbound Calling Agent")
- **Author**: Name on one line, title | Accelerate Tech on next line

Example:
```
M&J CHICKENS
AI Outbound Calling Agent

James Diekman
CEO | Accelerate Tech
```

Use the author details provided in Step 2. Never assume who the author is - always ask.

### Slide 2: Executive Summary
**Layout**: 3-column layout with panel cards

This is NOT three paragraphs of prose. It is three distinct columns/cards, each with a coloured label, a heading, and short body text. The resolution column includes the total price and timeline highlighted at the bottom.

- **Title**: Executive Summary
- **Column 1 - SITUATION**:
  - Label: `SITUATION` (small, coloured text above heading)
  - Heading: **Current State**
  - Body: 3-4 sentences describing how the client handles things today. Factual, no editorialising. Use their specific context.
- **Column 2 - CHALLENGE**:
  - Label: `CHALLENGE` (small, coloured text above heading)
  - Heading: **The Problem**
  - Body: 3-4 sentences on what's broken and why it matters. Connect to business impact. Don't dramatise - let the facts carry the weight.
- **Column 3 - RESOLUTION**:
  - Label: `RESOLUTION` (small, coloured text above heading)
  - Heading: **Our Solution**
  - Body: 3-4 sentences on what Accelerate Tech will deliver. Be specific about the solution, timeline shape, and delivery model.
  - Price/timeline footer: `$[total inc GST] inc GST · [X] weeks` (highlighted at bottom of column)

Example resolution footer: `$32,830 inc GST · 6 weeks`

### Slide 3: Our Approach
**Layout**: Title only - dark (Layout 8) with custom shapes

A one-line subtitle describing the core solution, then a visual phase timeline showing numbered phases with activity bullets underneath each.

- **Title**: Our Approach
- **Subtitle**: One or two sentences describing the core solution. Include key technology/platform and any compliance or integration points. Example: "A voice AI agent built on Twilio, Vapi and ElevenLabs & Azure that makes outbound calls to existing and new customers. ACMA-compliant. CRM logging and transcripts for every call."
- **Phase cards**: For each phase from the estimate, output:

```
[Phase number, e.g. 01]
[Phase Name]
[Duration]
- Activity/deliverable 1
- Activity/deliverable 2
- Activity/deliverable 3
- Activity/deliverable 4
```

The visual layout is a horizontal flow: numbered circles (01, 02, 03) connected by a line, with cards below each containing the phase name, duration, and bullets. The user or pptx skill will create this visual from the structured data.

Pull the phase activities from the estimate's Estimate tab (the "Objective" column) and summarise them into 3-5 short bullets per phase. Keep bullets concise - 5-8 words each.

### Slide 4: Project Timeline
**Layout**: Title only - dark (Layout 8) with custom shapes

A visual Gantt-style timeline:

- **Title**: Project Timeline
- **Duration header**: `[X] weeks · [start date] - [end date]` (e.g. "6 weeks · 20 April - 29 May 2026")
- **Phase bars**: Horizontal bars per phase, proportional to duration, with:
  - Phase name inside the bar
  - Duration and date range below the bar
- **Milestone markers**: Diamond markers below the timeline on a horizontal line, showing:
  - Milestone code (M1, M2, M3...)
  - Milestone short name
  - Percentage

Provide the data in this structured format:

```
Duration: [X] weeks · [start] - [end]

Phases:
- [Phase name] | [duration] | [start date] - [end date]
- [Phase name] | [duration] | [start date] - [end date]

Milestones:
- M1: [short name] | [%] | [date]
- M2: [short name] | [%] | [date]
```

### Slide 5: Investment
**Layout**: Title and Content (Layout 12)

- **Title**: Investment
- **Table** with these exact columns:

| Milestone | % | Amount (Ex GST) | Due Date | Acceptance Criteria |
|-----------|---|-----------------|----------|---------------------|
| M1 - [Name] | [%] | $[amount] | [date] | [criteria] |
| ... | | | | |
| **Total** | **100%** | **$[total]** | | |

- **Footer note**: One line covering inclusions/exclusions. Example: "Included: All infrastructure costs during POC. Post-POC production hosting subject to a separate agreement."

Note: Show amounts **Ex GST** in the table. The headline number on Slide 2 (Exec Summary resolution footer) shows Inc GST.

### Slide 6: Why Accelerate Tech
**Layout**: 2-column (Layout 13)

- **Title**: Why Accelerate Tech
- **Left column - Why Us**: 3 differentiators, each with a **bold heading** followed by 1-2 sentences. Must be specific to THIS client and THIS project. Format:
  - **Senior-led delivery.** Your project lead is the person writing the code. We don't sell with seniors and staff with juniors.
  - **[Domain] track record.** We recently delivered a similar [solution type] for [Reference Client]. Same [tech stack], similar [requirements]. (Only include if the user provided a reference project.)
  - **Fixed price, milestone payments.** You pay against verified deliverables, not timesheets. If we go over on effort, that is our risk to manage.
- **Right column - Next Steps + Contact**:
  - **Next Steps** (heading)
    - Review and accept this proposal
    - Execute engagement agreement
    - Kickoff workshop within 5 business days of signing
    - [Project-specific step if applicable, e.g. "If POC succeeds, we scope a full rollout at that point"]
  - **Contact** (heading)
    - [Name], [Title]
    - [email]
    - [phone]
    - *(blank line)*
    - [Second contact Name], [Title]
    - [email]
    - [phone]

Include all contacts provided by the user in Step 2.

### Slide 7: Thank You
**Layout**: Cover with photo (Layout 0)

Simple closing slide:
- **Text**: "Thank you" (in brand accent colour)
- **Website**: acceleratetech.au
- **Phone**: 1300 254 321

### Appendix Slides (Optional)
Appendix slides may include solution architecture diagrams, process flows, or technical detail. These are handled by separate skills (ExcaliDraw, architecture diagram tools) and are not generated by this skill. If the user mentions appendix content is needed, note it in the output so they know to invoke the appropriate skill separately.

## Writing Guidelines

**Tone**: Direct, confident, grounded. Like a trusted advisor who's done this before and isn't trying to impress you - just telling you how it is.

**Length**: Keep content slide-appropriate. The Exec Summary columns should be 3-4 sentences each. Approach bullets should be 5-8 words. Investment table is data, not prose.

**Audience specifics**:
- Use "investment" not "cost" or "price"
- Use "outcomes" not "deliverables" where possible
- Acknowledge their constraints (procurement, change management, security, compliance) as strengths of your approach, not obstacles
- Reference their company/department/agency by name, not "your organisation"
- Avoid superlatives and marketing language. State facts.

**Words to avoid**: leverage, utilise, utilize, streamline, empower, robust, seamless, cutting-edge, best-in-class, holistic, synergy, paradigm, innovative (unless describing something genuinely novel), comprehensive, state-of-the-art, world-class, next-generation, transformative, drive (as in "drive outcomes")

**Words that work**: build, deliver, ship, fix, cut, reduce, replace, automate, track, measure, report, secure, hand over, train, support
