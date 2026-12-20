---
name: rethink
description: "Adversarially review recent proposals, designs, and implementation work for mismatches, false assumptions, integration errors, operational or security risks, and other logical or technical defects; recommend a better approach and implement it only after explicit approval."
---

# Rethink

Use this skill when recent work may be internally inconsistent, based on uncertain
assumptions, headed toward the wrong integration point, or insufficiently tested.
Review the recent thread and the actual artifacts together. The purpose is to
recover confidence and improve the direction, not to manufacture objections or
reopen settled work without evidence.

## Operating boundary

Separate review, recommendation, and implementation:

1. Review the recent conversation, objectives, proposals, design decisions,
   changed files, tests, and available runtime or repository evidence.
2. Produce an adversarial assessment with findings and their consequences.
3. Recommend whether to proceed, make a bounded correction, redesign a slice,
   or rework the objectives.
4. Stop for explicit approval before implementing a materially different
   approach, changing objectives, or making consequential external changes.
5. If the user approves, implement the accepted approach within the approved
   scope, then validate the result and report residual uncertainty.

A request to use this skill authorizes examination and recommendation; it does
not by itself authorize redesign, destructive changes, external communication,
or implementation. If the recent work is sound, say so and identify the
evidence rather than forcing a change.

## Review method

Build a compact trace from objective to outcome:

```text
objective → assumptions → proposal → design contracts → implementation
          → integration points → validation evidence → operational outcome
```

For each link, check that the next artifact actually preserves the prior
artifact's intent and constraints. Distinguish observed facts, interpretations,
and unresolved hypotheses. Prefer repository evidence, tests, schemas, API
contracts, runtime probes, and authoritative sources over confidence or
recency.

Use the lenses that apply:

- objective fit: does the work solve the stated problem, and did scope drift?
- logical consistency: do requirements, decisions, invariants, and examples
  contradict one another?
- technical correctness: are data flows, state transitions, failure paths,
  concurrency, compatibility, and edge cases sound?
- integration path: is the change made at the owning boundary, and are callers,
  consumers, migrations, versioning, and rollback handled?
- operational readiness: can it be observed, deployed, recovered, retried,
  rolled back, and supported without hidden manual steps?
- security and privacy: are trust boundaries, authorization, input handling,
  secrets, data exposure, dependency risk, and fail-open behavior addressed?
- evidence quality: do tests and validation exercise the risky behavior, or
  merely confirm construction and happy paths?

Do not treat every difference as a defect. Rank findings by consequence and
confidence. A useful finding identifies the affected artifact or contract, the
evidence, the failure mode, severity, and the smallest decision that resolves
it. State when a conclusion is an inference and what evidence would falsify it.

## Reviewer capability allocation

Adversarial review requires specialist judgment. Assign it to at least a `T2`
reviewer with medium or high reasoning effort; do not route it to a mechanical
or merely bounded worker because the review is document-shaped. Use the
lowest-cost available model that has passed representative evaluations for
that review class, while preserving the capability floor.

Escalate the review to `T3` reasoning when it covers architecture, security,
privacy, migration, safety, operational readiness, irreversible decisions,
contradictory evidence, material ambiguity, or repeated rework. For a
high-consequence review, use T2 preparation followed by an independent T3
review or adjudication when the evidence cannot resolve disagreement. Keep
implementation separate from review, and record the selected tier, reasoning
effort, specialist role, escalation trigger, and verification evidence in the
workstream or Kanban allocation record.

When reviewing a fault diagnosis, treat the originating explanation as a
hypothesis. Require the validator to identify predicted disconfirming facts and
to direct bounded searches or probes for them. Lower-tier workers may gather
that evidence, but the validator owns interpretation; distinguish `supported`
from `validated`, and do not approve consequential remediation while material
contradictory evidence or an unsearched falsification condition remains.

## Recommendation contract

End the review with a decision-oriented result:

- verdict: proceed, correct in place, redesign, or rework objectives;
- findings, ordered by impact and confidence;
- assumptions that remain unverified;
- proposed target approach and why it is better;
- bounded implementation slices, dependencies, and validation evidence;
- risks accepted or deferred;
- explicit approval needed before material implementation.

When the recommendation changes a durable objective, task, acceptance
criterion, architecture boundary, security control, or operational contract,
call out that change explicitly. Use the project's governing skills and
workflow records when present; do not create a parallel project-state system.

## Approved implementation

After approval, translate the recommendation into the smallest independently
verifiable slice. Preserve unrelated user changes, establish a rollback point
when the change is consequential, and validate both the corrected path and the
failure modes that motivated the rethink. Re-check the original objective and
integration boundary after implementation. Do not silently implement a
different redesign than the one approved; surface newly discovered blockers or
scope changes and pause for direction when they materially alter the plan.

The final handoff must identify what changed, what evidence supports it, what
was not verified, and whether any residual risk or follow-up remains.
