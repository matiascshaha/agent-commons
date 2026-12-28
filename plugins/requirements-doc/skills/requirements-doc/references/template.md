# <Product or system name>: Requirements

<Date> · <Owner>

## 1. Summary

One paragraph: what this is, for whom, and what it lets them achieve.

**[assumed]** = worked out by the author, not said by a person. In a Decided requirement it marks the
part that a person did not say.

## 2. Motivation and user story

**Motivation.** Why this is worth building now: the problem, who has it, and what is
painful today. A short list of the main benefits is fine.

**User story.** One paragraph, first person, end to end: what the user does, what happens,
and where they step in.

## 3. Goals

What the person wants to achieve, not the product itself. Each requirement in section 5 sits
under exactly one goal.

| ID | Goal | Requirements under it |
| --- | --- | --- |
| G1 | <What the person wants to achieve> | R1–R4 |
| G2 | <Another thing they want to achieve> **[assumed]** | R5, R7 |

## 4. Non-goals

What this deliberately does not do, each with the requirement that settles it.

- <Not doing X> (R3).

## 5. Requirements

What the software must do, measurably and without design choices. Open points for each
requirement are in section 8. **Status:** Decided = a person said it; Proposed = the author
assumed it; Open = a question only a person can answer.

### G1 <Goal name>

| ID | Requirement | Acceptance criteria | Status |
| --- | --- | --- | --- |
| R1 | <What it must do, in a few words> | <How anyone can tell it does: numbers and what a user sees, not how it is built> | Decided |
| R2 | <Short name> | <Criteria> | Proposed |

### G2 <Goal name>

| ID | Requirement | Acceptance criteria | Status |
| --- | --- | --- | --- |
| R5 | <Short name> | <Criteria> | Open |

## 6. Alternatives considered

Requirements that were considered and not taken. Design choices are in
[design decisions](design-decisions.md).

| Alternative | Decision | Why |
| --- | --- | --- |
| <Requirement that was considered> | Rejected / Replaced / Merged / Left out | <Reason, with the requirement that replaced it> |

## 7. Risks and mitigations

- **<The risk, in one line.>** <What could go wrong and what limits it.>

## 8. Unresolved questions

### Per requirement

| ID | What was assumed, or the question |
| --- | --- |
| R2 | <What you assumed, why, and what would change it> |
| R5 | <The question only a person can answer> |

### Cross-cutting

- <Questions that span several requirements.>

## 9. Future possibilities

Ideas that are not commitments.

- <Idea> (R7).

## Sources for this structure

- Design Docs at Google (Malte Ubl): https://www.industrialempathy.com/posts/design-docs-at-google/
- Kubernetes Enhancement Proposals (KEPs): https://www.kubernetes.dev/resources/keps/
- Rust RFC template: https://github.com/rust-lang/rfcs/blob/master/0000-template.md
- Oxide RFD 1, Requests for Discussion: https://oxide.computer/blog/rfd-1-requests-for-discussion
