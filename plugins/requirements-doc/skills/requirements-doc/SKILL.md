---
name: requirements-doc
description: Write or update a requirements document for a product, system or feature, in a fixed structure with goals, numbered requirements, acceptance criteria, statuses, alternatives, risks and unresolved questions. Use when someone asks for requirements, a requirements doc, a PRD or a spec of what to build, or wants an existing requirements doc reorganized or brought up to date.
---

# Requirements doc

Write requirements the way the reader will use them: to decide what to build, to check
that it was built, and to see what is still undecided. Every requirement gets an ID, a
testable acceptance criterion and a status, and every open point is listed in one place
so nothing stays undecided by accident.

## How to work

1. **Gather before writing.** Ask the person what they want built, who it is for, why
   now, and what is already decided. Read any notes, chats or docs they point to. Ask
   only what you cannot find; group questions, and offer a recommended answer for each.
2. **Lay out the structure first** (the headings in [the template](references/template.md)),
   then fill each section. If the person is watching, say which section you are on.
3. **Write each requirement as an outcome, not a design.** "A crashed manager's work is
   picked up by another copy within a minute" is a requirement; "use a 30-second lease"
   is a design choice, which belongs in the acceptance criteria or in a design doc.
4. **Make acceptance criteria checkable.** Someone else should be able to say pass or
   fail. Prefer numbers, named commands and observable behavior over adjectives.
5. **Mark status honestly.** Decided = the person confirmed it. Proposed = your wording,
   not yet confirmed. Open = the direction is set but the mechanism is not chosen.
6. **List every open point in section 8**, under the requirement it belongs to. Do not
   leave open questions scattered in the text.
7. **Resolve, don't accumulate.** Before finishing, walk the person through section 8 and
   the Proposed requirements, with a recommendation for each. When they decide, update the
   requirement, set it to Decided and remove the open point.
8. **Never remove an open point or change Decided wording on your own.** If something
   looks already decided elsewhere, ask the person to confirm first.

## Rules for the content

- **IDs never change.** Requirements are R1, R2, ...; goals are G1, G2, .... A removed
  requirement keeps its number retired; a new one takes the next free number. Other
  sections refer to requirements by ID, for example "(R16)".
- **One requirement, one idea.** Split a requirement that needs "and also".
- **Group requirements under goals.** Section 3 lists the goals and which requirements
  sit under each; section 5 has one table per goal.
- **Tag wording that is not confirmed:** **[placeholder]** for your proposed wording,
  **[restated]** for text taken from earlier decisions that the person should confirm.
  Remove a tag once the person confirms.
- **Record rejected options** in section 6 with the reason, so they are not proposed
  again.
- **Risks name a consequence and a mitigation** in two sentences or so: a bold one-line
  risk, then what limits it.
- **Plain words.** Short sentences, no jargon the reader would not use, no marketing.
  Explain an acronym the first time.

## Structure

Use the headings and table columns in [the template](references/template.md), in that
order. Keep the numbering, even when a section is short; write "None yet." rather than
dropping a section.

## Before you hand it over

- Every requirement has an ID, a goal, acceptance criteria and a status.
- Every Proposed or Open requirement has its question in section 8.
- Section 3's goal table lists every requirement exactly once.
- Non-goals and rejected alternatives do not contradict any requirement.
- Tell the person how many requirements are Decided, Proposed and Open, and offer to go
  through the open ones.
