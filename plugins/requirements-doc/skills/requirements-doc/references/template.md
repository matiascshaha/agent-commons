# <Product or system name>: Requirements

<Date> · <Owner>

## 1. Summary

One paragraph: what this is, for whom, and the shape of the solution in one sentence.

Tags: **[placeholder]** = proposed wording to replace; **[restated]** = taken from earlier
decisions, to confirm.

## 2. Motivation and user story

**Motivation.** Why this is worth building now: the problem, who has it, and what is
painful today. A short list of the main benefits is fine.

**User story.** One paragraph, first person, end to end: what the user does, what happens,
and where they step in.

## 3. Goals

Each requirement in section 5 sits under exactly one goal.

| ID | Goal | Requirements under it |
| --- | --- | --- |
| G1 | <Outcome the user gets> | R1–R4 |
| G2 | <Outcome> | R5, R7 |

## 4. Non-goals

What this deliberately does not do, each with the requirement that settles it.

- <Not doing X> (R3).

## 5. Requirements

Open points for each requirement are in section 8. **Status:** Decided = confirmed;
Proposed = acceptance criteria are still an early proposal; Open = direction set,
mechanism not chosen.

### G1 <Goal name>

| ID | Requirement | Acceptance criteria | Status |
| --- | --- | --- | --- |
| R1 | <Short name of the outcome> | <What must be true, checkably: numbers, commands, observable behavior> | Decided |
| R2 | <Short name> | <Criteria> | Proposed |

### G2 <Goal name>

| ID | Requirement | Acceptance criteria | Status |
| --- | --- | --- | --- |
| R5 | <Short name> | <Criteria> | Open |

## 6. Alternatives considered

| Alternative | Decision | Why |
| --- | --- | --- |
| <Option that was considered> | Rejected / Replaced / Merged / Left out | <Reason, with the requirement that replaced it> |

## 7. Risks and mitigations

- **<The risk, in one line.>** <What could go wrong and what limits it.>

## 8. Unresolved questions

### Per requirement

| ID | Open point |
| --- | --- |
| R2 | <The question that has to be answered to mark it Decided> |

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
