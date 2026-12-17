---
name: feature-evolution
description: Review a repository feature, capability, or architectural-change brief and carry it through specialist-informed design, adversarial refinement, tracked planning, incremental implementation records, and outcome-based closure. Use when a user has written or identified a proposal document and wants a durable plan or implementation workflow; do not use for routine one-file changes or plan-free implementation requests.
---

# Feature Evolution

Use this skill for consequential repository changes whose intent begins in a
user-authored document. The proposal is the input; the refined plan is the
durable coordination artifact; code, tests, and evidence are the implementation
record.

For model capability, delegation, escalation, and cost-per-accepted-outcome
routing, read [model-economics.md](references/model-economics.md). Every
delegable plan task must carry that reference's capability and verification
contract; do not select a model from cost or task size alone.

## Governing rules

- Preserve the user's proposal as source context. Do not silently rewrite its
  intent, broaden scope, or convert an unresolved decision into an assumption.
- Inspect the repository, existing code paths, tests, conventions, and history
  before designing new mechanisms. Prefer extension or reuse over parallel
  implementations.
- Separate facts, user decisions, specialist recommendations, assumptions,
  risks, and open decisions. Cite files, symbols, revisions, and external
  sources where they materially support a decision.
- Activate only the specialist skills relevant to the change. For each
  specialist class considered, record applicability, constraints, findings,
  and unresolved questions; a specialist's recommendation is advisory until
  the user or governing workflow accepts it.
- Treat security, privacy, supply-chain, migration, rollback, observability,
  compatibility, accessibility, and operational ownership as design concerns
  when applicable, not as a final checklist surprise.
- Do not implement before the refined design and plan are coherent enough to
  bound the work, unless the user explicitly requests an implementation slice.
  A partial implementation must still link its scope to the plan and record
  what remains.
- Assign each planned task a required capability tier, reasoning effort,
  specialist role, parallelism, escalation triggers, verification requirements,
  bounded output, and economics rationale. The declared tier is a floor, not a
  suggestion.
- Optimize for expected cost per accepted outcome, including coordination,
  validation, delay, and rework. Use the cheapest tier that meets the task's
  ambiguity and consequence; do not add workers merely because capacity exists.

## Review and refinement workflow

When asked to review a proposal:

1. Locate the user-authored document and determine its status, intended users,
   outcomes, constraints, non-goals, affected code paths, and missing context.
   Inspect the repository and test surface before making design claims.
2. Draft a product/behavior contract: use cases, success measures, failure
   behavior, compatibility expectations, acceptance criteria, and explicit
   decisions needed from the user.
3. Draft a design and implementation plan with boundaries, interfaces, data
   or state changes, migration and rollout strategy, dependency order, test
   strategy, and a traceability map from outcomes to artifacts and tests.
   Assign the model-economics contract to every delegated task and distinguish
   independent work units from sequential dependencies.
4. Route the draft through applicable specialists. Typical reviewers include
   product discovery, software architecture, software delivery, security and
   compliance, supply chain, production readiness, systems compatibility,
   database architecture, data-source or geospatial modeling, statistical
   analysis, and local code-style review. Use the installed skill names when
   available; do not invent a specialist result. Record `not applicable` with
   examined scope when a class does not apply.
5. Conduct an independent adversarial pass using `$rethink` when available.
   Challenge both the proposal and the draft: look for needless complexity,
   duplicated paths, hidden coupling, unsafe defaults, migration and rollback
   gaps, missing abuse or failure cases, weak observability, untestable
   acceptance criteria, missing regression tests, over-parallelization, and
   work that can be removed or split into safer slices.
6. Resolve contradictions and refine the design and plan. Preserve rejected
   alternatives and the reasons for rejection. Escalate only material choices
   that inspection and specialist evidence cannot settle safely.
7. Persist the refined plan as a tracked Markdown document, normally at
   `docs/feature-plans/<slug>.md`, unless the repository or user specifies a
   different path. Use the structure in
   [references/tracked-plan-template.md](references/tracked-plan-template.md).
   Link the source proposal and all relevant artifacts. Do not hide the plan
   only in chat.

## Incremental implementation

For each implementation slice, read the tracked plan first and confirm its
scope is still valid. After work, update the same document with:

- status and date/revision;
- implemented behavior and exact code paths or artifacts;
- tests added or changed, with the outcome each test proves;
- validation commands and results;
- realized capability tier and reasoning effort, escalation or downgrade
  decisions with evidence, and cost/latency/rework outcomes when available;
- deviations, newly discovered risks, deferred work, and decisions that
  supersede earlier plan text.

Keep plan history append-oriented where practical: annotate or supersede
earlier decisions rather than erasing why the design changed. If implementation
reveals that the plan is wrong, stop at a safe boundary, record the discrepancy,
re-run the affected specialist and adversarial reviews, and refine before
continuing.

## Completion and handoff

When the plan is substantially complete, add a concise completion summary to
the tracked document. State the achieved outcomes, intentionally incomplete
items, changed artifacts/code paths, migrations or rollout actions, operational
and security posture, and follow-up owners or decisions. Map each material
outcome to the tests and validation evidence that support it. Do not claim
completion from code presence alone: unresolved validation debt, accepted
risk, rollback readiness, and user-facing behavior must be visible.

For a plan-only request, stop after the persisted refined plan and report the
open decisions and recommended next slice. For implementation requests, use
the repository's delivery, testing, and review conventions and leave the plan
usable by a future agent who has not seen this conversation.
