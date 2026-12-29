---
name: test-plan
description: List the cases that must be tested before the code is written, in plain words, saying what happens and what should come of it. Use when planning a change, splitting work into pieces, or handing a piece of work to someone else to build.
---

# Test plan

A test plan is a short list of cases, written before the code. Whoever builds the change can forget
the same case twice, once in the code and once in its tests. A list made beforehand catches that.

It says what to test, not how. The builder knows the code, so they choose the tests.

## Finding the cases

Start from what was asked and from the project's requirements, not from the code. A requirement's
acceptance criteria are its first cases. For each thing the change should do, ask yourself:

- **Does it work?** The ordinary use, once.
- **Where does the answer change?** Each limit, on both sides: day 30 and day 31.
- **What must be refused?** And what stays unchanged when it is.
- **What if it happens twice, or at the same time?** A second refund, two people buying the last one.
- **What if something is missing or fails?** An empty list, an unknown id, a service that is down.
- **What worked before and could break?** Only what this change touches.

Skip a question that doesn't fit. Leave out a case that can't happen, and one that only repeats
another.

## Writing a case

One line: what happens, then what should come of it.

- Good: `A refund on day 31 → refused, and the order is unchanged`
- Too vague: `Refunds work correctly`, because no test could show it wrong
- Too close to the code: `refund_order() raises RefundRefused`, because a rename would break it

Someone who has never seen the code should be able to say whether it passed. When a case comes from a
numbered requirement, end the line with its ID.

When nobody has said what should happen, don't stop to ask. Choose the most sensible outcome, go on,
and end the line with **[assumed]**, so that a person can see which outcomes are not theirs.

## Arranging the list

Group the cases by piece of work, under the piece's name, so each builder knows which are theirs. Cases
that need several pieces go in a group of their own, **Together**, because no single builder sees them.
Name who writes those tests, and do it once the pieces are in place.

```
### refunds
- A refund on day 30 → the full amount is paid back (R2)
- A refund on day 31 → refused, and the order is unchanged (R3)
- A second refund of the same order → refused (R4)
- A refund of 0 → refused, and nothing is paid back [assumed]

### Together
- An order is placed, refunded and then exported → the export shows the refund
```

Keep it as long as the change needs. One line is enough for a tiny change. When a change doesn't alter
what the software does, such as a fix in a text, write that instead of a list.

The list is a minimum. The builder adds the cases they find on the way.
