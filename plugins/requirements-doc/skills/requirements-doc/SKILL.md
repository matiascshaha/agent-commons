---
name: requirements-doc
description: Write or update a requirements document for a product, system or feature, in a fixed structure with goals, numbered requirements, acceptance criteria, statuses, alternatives, risks and unresolved questions. Use when someone asks for requirements, a requirements doc, a PRD or a spec of what to build, or wants an existing requirements doc reorganized or brought up to date.
---

# Requirements doc

A requirements doc says what to build and why, so that people can decide on it, build it and
check it. It does not say how.

## Goal, requirement, design

- **Goal:** what the person wants to achieve. Not the product itself.
- **Requirement:** what the software must do to get them there.
- **Design:** how it does it. Keep it out of this document.

For example, for a shopping list app:

| | Right | Wrong |
| --- | --- | --- |
| Goal | We never come home without something we needed. | A shopping list app. (That is the product.) |
| Requirement | An item one person adds shows on the other's phone within 5 seconds. | The list syncs well. (Nobody can measure that.) |
| Design, not for this doc | Phones sync over a WebSocket. | |

## Check every requirement

1. **Can you measure it?** Someone else can test it and say pass or fail.
2. **Is it free of design choices?** Two different designs could both meet it. Check the
   acceptance criteria too: they say what a user would see, not how it is built or tested.
3. **Which goal does it serve?** Name one. The product is not a goal.

If one fails, rewrite it or take it out.

**Then check them together:** if the software did all of this and nothing else, would the
person reach every goal? If not, add what is missing as Proposed.

## Where design choices go

In the project's design decisions: `design-decisions.md` next to this document, unless the
project keeps them somewhere else. A design choice the person made themselves goes there too,
marked as theirs, and still has to be followed.

## How to work

1. **Start with the goals.** Ask the person what they want to achieve, who it is for, why
   now, and what is already decided. Someone who names a product has not told you the goal
   yet. Read any notes, chats or docs they point to. Ask only what you cannot find; group
   questions, and offer a recommended answer for each.
2. **Lay out the structure** (the headings in [the template](references/template.md)), then
   fill each section. If the person is watching, say which section you are on.
3. **Write the requirements each goal needs,** and run the checks above on every one.
4. **Mark status honestly.** Decided = the person confirmed it. Proposed = your wording,
   not yet confirmed. Open = the person still has to choose what they want.
5. **List every open point in section 8**, under the requirement it belongs to. Do not
   leave open questions scattered in the text.
6. **Resolve, don't accumulate.** Before finishing, walk the person through section 8 and
   the Proposed requirements, with a recommendation for each. When they decide, update the
   requirement, set it to Decided and remove the open point.
7. **Never remove an open point or change Decided wording on your own.** If something
   looks already decided elsewhere, or a Decided requirement fails a check, ask the person
   first and offer the new wording.

## Rules for the content

- **IDs never change.** Requirements are R1, R2, ...; goals are G1, G2, .... A removed
  requirement keeps its number retired; a new one takes the next free number. Other
  sections refer to requirements by ID, for example "(R16)".
- **One requirement, one idea.** Split a requirement that needs "and also".
- **Group requirements under goals.** Section 3 lists the goals and which requirements
  sit under each; section 5 has one table per goal.
- **Tag wording that is not confirmed,** goals too: **[placeholder]** for your proposed wording,
  **[restated]** for text taken from earlier decisions that the person should confirm.
  Remove a tag once the person confirms.
- **Record rejected requirements** in section 6 with the reason, so they are not proposed
  again. Rejected designs go with the design decisions.
- **Risks name a consequence and a mitigation** in two sentences or so: a bold one-line
  risk, then what limits it.
- **Plain words.** Short sentences, no jargon the reader would not use, no marketing.
  Explain an acronym the first time.

## Structure

Use the headings and table columns in [the template](references/template.md), in that
order. Keep the numbering, even when a section is short; write "None yet." rather than
dropping a section.

## Before you hand it over

- Every requirement passes the three checks, and together they reach every goal.
- Every requirement has an ID, a goal, acceptance criteria and a status.
- Every Proposed or Open requirement has its question in section 8.
- Section 3's goal table lists every requirement exactly once.
- Non-goals and rejected alternatives do not contradict any requirement.
- Tell the person how many requirements are Decided, Proposed and Open, and offer to go
  through the open ones.
