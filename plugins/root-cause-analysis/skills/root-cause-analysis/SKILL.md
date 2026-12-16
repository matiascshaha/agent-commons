---
name: root-cause-analysis
description: Investigate why something failed (a failing test, something that used to work, or a bug that reached the main branch) by establishing expected behavior, checking the test's validity when a test is involved, and evaluating causal explanations. Use for a root cause investigation or engineering diagnosis.
---

# Root Cause Analysis

Reasoning from first principles, root cause analysis comes down to three
questions. Each answer is a separate claim that needs supporting evidence:

- **Expectation: what should happen?** Establish the required observable result
  from an applicable requirement or an expectation its owners approved. A test's
  assertion shows what it checks; it doesn't establish that the check is correct.
- **Observation: what happened?** Establish the actual inputs, conditions and
  results from recorded execution evidence. Intended test steps and inspected
  source aren't proof that those operations occurred in the failed run.
- **Explanation: why did it happen?** Establish a mechanism connecting the inputs
  and conditions to the observed result. Use evidence that supports those links
  and distinguishes credible alternatives; a plausible code path or a matching
  symptom alone doesn't establish the cause.

Assess support for each claim independently. An explained response doesn't
establish approved behavior. An unsupported assertion doesn't establish a test
defect. A demonstrated difference from an established expectation doesn't by
itself explain its cause. Preserve what is known, label inferences and gaps, and
choose a conclusion no stronger than the evidence supports. Revisit these
questions as evidence changes; they are not a fixed sequence of steps.

## Target reader

Unless the caller names another audience, write for an engineer on the team who
understands general engineering and testing concepts, but may not know this test,
its code, its helpers, or this part of the system. Give the context needed to
follow the conclusion instead of assuming that knowledge. Use file, function and
other code references as supporting detail when they point to a concrete behavior
or likely fix, not as a substitute for an explanation.

## 1. Expectation: establish what should happen

Behavior is defined by the people who own it. Applicable requirements and
approved decisions express that intent. A test implements a check against it; application
code implements the behavior. Either implementation can be wrong. Establish which
expectation applies, rather than treating the test or the current code as the
authority by default.

Sources of expected behavior, roughly in order of priority:

1. The project's requirements, especially any requirement the test or change cites.
2. The test's own documentation: what it checks, and why.
3. Linked issues, tickets and recorded decisions: their scope, acceptance criteria
   and the decisions made in them.
4. The project's other documentation and design records.

These are strong sources, but not infallible: they can be out of date. Don't treat
them as settled truth, and don't jump to "there is no defined expected behavior"
either. Weigh them. When the best source is missing, use the others rather than
giving up, and say in the report which sources you used and which were missing.
Say plainly when intended behavior is inferred from documentation or code rather
than established by its owners or an applicable requirement.

Explicitly call out uncertainty about expected behavior or the test's usefulness:
what rule or risk the test is meant to check, and whether its steps and assertions
meaningfully check it. If the evidence is too unclear to explain the scenario and
its intended outcome, withhold a causal diagnosis: the root cause is undetermined
and the expected behavior needs clarification. State that the intent is not
understood well enough, and report only established observations, the missing
clarification and the next useful check. Don't invent a cause or propose a fix.
Unclear documentation alone doesn't prove a test defect.

Judge support for the specific expectation, not the source's label alone: does it
establish this result for these inputs and conditions, and does its version apply
to this version, environment and configuration? Record what it supports and what
remains assumed. A general rule doesn't establish an unspecified error response.
Resolve conflicting sources rather than choosing the one that agrees with the
test. Assumptions the user approved remain labeled assumptions.

### When the test and implementation disagree

Compare the test and the implementation independently against the established
expectation, under the same inputs and conditions:

| Evidence | What it supports |
| --- | --- |
| Recorded behavior violates the applicable rule | A defect in the code; the mechanism still needs explaining. |
| The test requires a result that conflicts with the applicable rule | A test-expectation defect; this alone doesn't establish that the code is correct. |
| The test and implementation disagree, but the applicable rule is unresolved | A clarification of expected behavior, not a verdict that either side is correct. |

Both the test and the code can be wrong. Source code shows what an inspected
implementation can do; runtime evidence is needed to connect it to the failure.

Describe the disagreement precisely: under the same inputs and conditions, what
result does the test require, and what result does the inspected implementation
produce? Distinguish behavior derived from source from observations of the failed
execution.

Don't stop at "expected behavior is unclear." Look for evidence that could resolve
the disagreement: applicable requirements, meaningful test documentation, relevant
changes to the test or implementation, and related issues or decisions. Follow the
specific behavior in question rather than reviewing unrelated history. A code
change explains implementation history; it doesn't by itself establish approval of
the resulting behavior.

**Use the Git history of the test or application code when it could add useful
context.** Relevant test, application, configuration or deployment history may
reveal earlier assumptions, changes in behavior, or conditions worth
investigating. It can strengthen or weaken an explanation, suggest another
possibility, or leave the uncertainty unchanged. Don't inspect history by default
or expect it to settle the question. An old assertion shows that a behavior has
been checked for a long time, not that it still applies; neither an old assertion
nor a recent implementation change establishes which behavior is correct.

Use source inspection when it can help explain the result, following "Use source
code to explain observed behavior" below. An explanation of implementation
behavior doesn't resolve whether that behavior is intended.

If the expected behavior remains unresolved, keep any supported explanation and
conclude that the expected behavior needs clarification; don't call either side
defective from the disagreement alone. In the conclusion, propose a focused
clarification for whoever maintains the test to settle with the developers and
the owner of the expected behavior. Include:

- **Decision needed:** the precise behavior that must be established.
- **Evidence:** the competing expectations, the observed result, and the relevant
  sources or history.
- **Ownership:** the responsible owner, if known; otherwise name the role without
  inventing an assignee.
- **Completion criteria:** record the agreed behavior and its authoritative basis,
  update the test's documentation and checks to match, and link any needed
  application fix.

Drafting this follow-up doesn't authorize creating a ticket, changing
requirements, or editing the test.

## 2. Observation: establish what happened

This is evidence collection. Decide what to inspect: test results, logs, error
output, timestamps, source code, configuration, stored data, responses, anything
that helps identify the cause.

### Pass and fail history

When the failure involves a check that runs repeatedly (a test, a CI job, a
scheduled run), include its history under Observation, from whatever records those
runs. Render it as a short timeline. Look far enough back to see when it passed
and when it failed: whether it is flaky, streaks of failures or passes, the first
observed failure and the last recorded pass. History can show when a failure
started, which points to the changes worth investigating.

### Logs

Read the test or check to understand what it verifies, then read the logs and
error output relevant to the failure: what ran, in what order, and where it
stopped. The useful detail is often in the output of the calls underneath the one
that failed; follow them before concluding that something was not recorded.

### Trace the run

Find what the run actually did: what it executed and the context it used, such
as identifiers, inputs and configuration. State where each value
came from. When a value was not recorded, separate what you can derive from the
test source from what remains unknown.

### Source code

Read the source logic that handled the failing behavior, following the path the
run took. It shows why the behavior happened: which code path ran,
and which file and block it may have failed in.

## 3. Explanation: establish why it happened

Choose evidence for the question it can answer, rather than visiting every source
in a fixed order:

- **History** can identify a last comparable pass, a first observed failure or a
  recurring signature. Match the exact environment, test, configuration and
  revisions, and keep retries separate. Retained history and clipped messages
  limit conclusions; don't invent a start date when no comparable pass is kept.
- **Source and Git history** can connect the tested interaction to the observed
  result. Use the guidance below to focus the source inspection, and Git history
  when it could explain a relevant change in behavior.
- **Logs** can establish what handled an operation. Correlate them by component,
  environment, time and identifiers; missing logs aren't proof that the operation
  never happened.

For each plausible explanation, identify the supporting and contradicting
evidence, and what observation would weaken it. Choose the smallest useful check
that separates the explanations, considering likelihood, information gained, cost
and permitted access. Use comparable passing cases when available, after checking
the differences that matter before treating them as controls. Don't manufacture
alternatives, or keep collecting evidence after the diagnosis answers the
question. When a check stops adding information, change the question rather than
repeating it.

Distinguish the symptom, the input or change that triggered it, and the mechanism
that produced the failure. Include contributing conditions when they are
evidenced; one symptom can have several causes. An exception name, a failed
assertion, a recent commit or "human error" alone isn't an explanation. Describe
the behavior and conditions that made the failure possible, without blaming a
person.

Support the causal chain: trigger or state, then the executed path, then the
effect, then the violated rule. Mark inferred links, and explain the relevant
successful observations as well as the failing ones. A controlled intervention
under comparable conditions is strong evidence; a recorded trace through matching
code can establish a deterministic mechanism without a new run. For intermittent
failures, separate the suspected cause from background variation. A passing rerun
or a rollback may remove the symptom without isolating the cause. Stop at the
mechanism and evidence needed for a useful fix or next check; don't speculate
about deeper organizational causes or require a fixed number of "whys."

### Use source code to explain observed behavior

Start from the expectation: **given these inputs and conditions, the code should
produce this observable result.** A failure means something in
that relationship needs explaining. Inspect the source that handled it to
understand why that result was produced. Source explains behavior; it doesn't
establish whether the behavior is correct.

Use what the run recorded to decide which parts of the code it touched, and
follow the logic beyond them, including the stored state, configuration and
caches that may decide which branch runs.

1. **Did the test exercise the intended situation?** An input may select a
   different path, a default may change the request's meaning, or a prerequisite
   may be missing.
2. **How could the code produce this result?** The implementation may explain
   an output, a missing state change, or an interaction between components. Use it to develop and check a causal explanation.
3. **What observation would distinguish the possible explanations?** The source
   may point to a configuration value, stored field, request or timing condition
   worth checking, and its history to a change in that behavior.

Stop when the behavior is explained, or when you have identified the specific
evidence needed to distinguish the remaining explanations.

Keep the roles of the evidence distinct:

- **Requirements** establish what should happen.
- **Source code** shows what the inspected implementation can do.
- **Runtime evidence** establishes what happened in the recorded run.

Inspecting source and proposing observations don't authorize changes or new runs.

### When a new run is useful

Run something only within the caller's authorization, and only to answer a named
gap in the evidence: for example, to capture missing state, vary one suspected
cause, check a specific build, or verify an authorized fix. Before running, state
what it will newly show and how each outcome would change the diagnosis. Reuse an
existing recorded failure when it is enough; don't claim a new reproduction from
reading an old one. Don't run things just to get another pass or fail.

To find the change that introduced a failure, a check that fails now and passed
before can be run across the commits between them (for example with
`git bisect run`), when the check is reliable and the run is authorized.

Capture the inputs, outputs, state, revisions and timestamps the hypothesis
needs. Keep real user data and credentials out of the report.
For comparisons, verify or reset the starting state and vary one suspected cause
at a time. Wait for real completion signals, not arbitrary delays. When no
suitable way to run it exists, record the gap and continue with the evidence you
have; don't build new tooling during the investigation.

## 4. Deliver the diagnosis

Write plainly, for the target reader. The report has these sections:

- **Summary:** the outcome in a few sentences.
- **Expectation:** what should happen, and the sources that establish it.
- **Observation:** what happened, including the history when there is one.
- **Explanation:** the causal chain, and the alternatives considered and why they
  were ruled out or remain open.
- **Reproduction:** copyable commands and the concrete inputs, with the expected
  and observed results, and whether you actually ran them. State missing
  prerequisites plainly; don't claim an untested recipe works.
- **Conclusion:** the outcome, the details, the next action, and how to verify it.

Keep the observed error separate from the actual result, and say whether a
message was cut off; don't guess its completeness or reconstruct missing text.
Cite commits and file:line or runtime references. State what was actually
reproduced or observed. When analyzing one failure out of a group that shares a
message, explain why you chose it, and limit the diagnosis to it until evidence
supports applying it more broadly.

**Root cause status** describes the explanation:

- **Confirmed** when the mechanism and the distinguishing evidence are established.
- **Suspected** when a named gap in the causal chain remains.
- **Undetermined** when the evidence doesn't distinguish the explanations.

Name the missing observation instead of giving a confidence percentage. The
status describes the explanation, separately from whether the code or the test
is correct: a disputed expectation can coexist with a supported mechanism.

**Failure assessment** classifies what the evidence establishes: an application
bug, a test issue, a data or configuration issue, or several contributing issues,
when the evidence supports that; expected behavior needs clarification, when the
applicable behavior or the test's intent needs a decision by its owners; or
undetermined, when no classification is supported yet. Name what is missing and
why it matters. Don't call something a defect only because the implementation and
an assertion disagree.

Assess the failure separately from its cause. When a valid scenario demonstrably
violates established behavior, it is an application bug even if the root cause is
undetermined; don't downgrade an established failure because the faulty component
is unknown. A timeout or an unexpected status alone doesn't establish that the
request and its expected result were valid.

**Next action** is one of: more evidence needed, clarify expected behavior, fix
the test, fix the application, fix data or configuration, or no action. State the
specific observation, decision or correction with it. An established bug can still
need more causal evidence; missing causal evidence isn't the same as missing
evidence that the required behavior failed. These recommend work; they don't
authorize running anything, editing, or creating tickets.

Put the resolution in the Conclusion. Recommend fixes only as far as the evidence
supports them, and don't weaken assertions just to get a pass. Separate easing the
symptom from fixing the causal mechanism. Tie each proposed fix to that mechanism
and to an observable way to verify it, and propose new test coverage only for a
demonstrated gap. When a fix is authorized, verify the previously failing behavior
and the relevant behavior that already worked, including stored state when it
matters.

### Before you return the diagnosis

1. **Evidence:** have I established expected versus actual behavior, and named
   what remains uncertain?
2. **Investigation:** have I done the relevant read-only checks I can reasonably
   do with the access I have? Have I read the related source and used it to
   explain the behavior, separating confirmed code paths from possible ones? If
   access was blocked, have I named the attempted lookup and the gap it leaves?
   **Don't hand read-only work to the user when you can do it yourself.** Do it,
   inspect the results, and use them in the diagnosis.
3. **Conclusion:** does it follow from the evidence without overstating causality?
4. **Resolution:** have I named the concrete change, decision or missing evidence,
   including what it affects where known?
5. **Verification:** have I explained how to confirm the issue is resolved?

If a check is blocked, state what you tried and what stopped it, and complete the
other read-only checks that are still possible.
