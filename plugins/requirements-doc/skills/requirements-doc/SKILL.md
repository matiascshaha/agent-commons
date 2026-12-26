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
person reach every goal? If not, add what is missing.

## Who decided it

Work from what you have: the request, notes, earlier decisions and the software as it is. Where
that leaves a gap, make the most sensible assumption, go on, and show that you made it:

- **Decided:** a person said it.
- **Proposed:** you assumed it. Section 8 says what you assumed and what it depends on.
- **Open:** you cannot make a sensible assumption. Section 8 has the question.
- A goal has no status, so mark one that you worked out yourself **[assumed]**. A request that
  only names a product has not said its goal: work out what the person wants it for.

Never mark your own assumption as Decided. It becomes Decided when a person says so. What is
Decided changes only when a person's request changes it.

If what a person said cannot be measured, such as "fast" or "real time", keep it as Decided and
add the measure yourself in the acceptance criteria, marked **[assumed]** and explained in
section 8. So every requirement can be tested, and it stays clear which part is theirs.

## Where design choices go

In the project's design decisions: `design-decisions.md` next to this document, unless the
project keeps them somewhere else. A design choice a person made goes there too, marked as
theirs, and still has to be followed.

## How to work

1. **Start with the goals.** Find what the person wants to achieve, for whom and why now.
2. **Write the requirements each goal needs,** and run the checks above on every one.
3. **Fill in the rest** of [the template](references/template.md).

## Rules for the content

- **IDs never change.** Requirements are R1, R2, ...; goals are G1, G2, .... A removed
  requirement keeps its number retired; a new one takes the next free number. Other
  sections refer to requirements by ID, for example "(R16)".
- **One requirement, one idea.** Split a requirement that needs "and also".
- **Group requirements under goals.** Section 3 lists the goals and which requirements
  sit under each; section 5 has one table per goal.
- **Every open point is in section 8,** under the requirement it belongs to, not scattered in
  the text.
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
- Everything you assumed is marked as assumed, and every Proposed or Open requirement is in
  section 8.
- Section 3's goal table lists every requirement exactly once.
- Non-goals and rejected alternatives do not contradict any requirement.
- Your report says how many requirements are Decided, Proposed and Open, and names the
  assumptions that matter most.
