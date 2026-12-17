# Tracked Feature Plan

Use one document for the proposal context, refined design, implementation
status, and eventual handoff. Keep sections that are not yet known marked
`TBD` or `not applicable` with a reason; do not manufacture certainty.

```markdown
# <Feature or capability>

- Status: proposed | refined | in progress | partially complete | complete
- Owner / decision-maker:
- Source proposal: [document](../...)
- Last reviewed: YYYY-MM-DD
- Current revision / commit:

## Outcome and scope

### Desired outcomes

### Users and use cases

### In scope

### Non-goals

### Constraints and decisions needed

## Existing context

- Relevant code paths, interfaces, data, tests, and conventions:
- Reusable paths considered:
- Evidence and assumptions:

## Refined design

### Behavior and contracts

### Architecture and boundaries

### Data, state, migration, and compatibility

### Security, privacy, and abuse controls

### Operations, observability, rollout, and rollback

### Alternatives rejected

## Specialist review

| Specialist class | Applicability and examined scope | Constraints / findings | Disposition and evidence |
| --- | --- | --- | --- |
| <class> | <why it applies or N/A> | <material result> | <accepted, superseded, or N/A> |

## Adversarial review

- Risks and failure modes:
- Needless complexity or redundant paths:
- Missing use cases, abuse cases, or regression coverage:
- Plan changes made in response:
- Remaining accepted risks:

## Implementation plan

| Slice | Dependencies | Capability / economics | Artifacts / code paths | Tests and evidence | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | — | T1; serial; low; escalation triggers: ... | ... | ... | planned |

For every delegated slice, record the full allocation contract from
`references/model-economics.md`: required tier, reasoning effort, specialist
roles, parallelism, escalation triggers, verification requirements, bounded
output, and economics rationale.

## Implementation record

### YYYY-MM-DD — <slice or revision>

- Implemented:
- Code paths / artifacts:
- Tests and validation:
- Capability tier and reasoning effort used; escalation or downgrade decision,
  evidence, and realized cost/latency/rework outcome:
- Deviations, risks, and deferred work:

## Completion summary

Add only when major completion is reached.

- Outcomes achieved:
- Artifacts and code paths changed:
- Tests and evidence aligned to outcomes:
- Rollout, migration, and operational result:
- Incomplete work, accepted risk, and follow-up:
```

The template is a guide, not a reason to create empty ceremony. For a small
but consequential change, combine sections while retaining traceability,
specialist applicability, adversarial findings, and outcome-to-test mapping.
