# Model Capability And Economics Contract

Use this reference when assigning model capability, reasoning effort, worker
count, or escalation policy to a feature-evolution task. The objective is the
lowest expected cost per accepted outcome, not the lowest token price:

```text
expected outcome cost = direct model cost
                     + coordination and validation cost
                     + expected rework cost
                     + delay cost when material
```

Do not choose a model from task size alone. Choose it from ambiguity,
consequence, required evidence, tool complexity, and the cost of a wrong or
reworked result.

## Capability tiers

| Tier | Use when | Examples |
| --- | --- | --- |
| T0 deterministic | The result is mechanically checkable and needs little judgment | status reads, inventory, formatting, test execution, linting, evidence extraction |
| T1 bounded | Scope, pattern, and acceptance are clear; failure is inexpensive to detect and correct | repository reconnaissance, routine documentation, simple implementation, ordinary validation |
| T2 specialist | The task needs domain judgment but has a bounded contract | normal feature implementation, design research, test diagnosis, specialist review, assurance synthesis |
| T3 strategic/high-risk | Ambiguity, consequence, disagreement, or irreversibility is material | architecture, security, migrations, novel diagnosis, disputed findings, final plan synthesis |

These tiers describe required capability, not a fixed provider or model. Map a
tier to the least expensive available model and reasoning effort that has
passed representative evaluations for the task class.

## Allocation rules

1. Start at the lowest tier allowed by the task contract.
2. Never downgrade below the declared required tier because of cost, queue
   pressure, or model availability alone.
3. A downgrade is allowed only after evidence shows that the task has become
   less ambiguous or consequential, its acceptance and verification contract
   are unchanged, and the supervisor records the reason and new tier.
4. Escalate only for a declared trigger: ambiguous requirements, contradictory
   evidence, failed validation, repeated rework, a newly discovered dependency,
   reviewer disagreement, or a security, migration, safety, or operational
   risk beyond the current tier.
5. Escalate the smallest affected slice or worker. Do not raise the entire
   workstream because one task is difficult.
6. Do not add workers merely because capacity exists. Parallel workers require
   explicitly independent work units and an aggregation contract.
7. Use a stronger synthesizer or adjudicator when independent workers produce
   conflicting designs, findings, or evidence; agreement alone is not proof.
8. When a low- or medium-tier worker proposes a fault diagnosis, let the
   higher-tier validator delegate bounded searches for contradicting facts to
   low-cost workers, but reserve interpretation and the validation decision for
   the higher-tier validator.
9. Use deterministic tools and low-cost workers for checks that do not require
   judgment. Reserve specialist reasoning for interpretation and decisions.

## Default task-shape routing

| Task shape | Default routing |
| --- | --- |
| Mechanical inspection or validation | One T0 worker or tool |
| Independent repository scans | Bounded T0/T1 fan-out, then one T1/T2 synthesizer |
| Clear implementation slice | One T1 worker plus deterministic validation |
| Ambiguous or cross-component implementation | One T2 worker plus independent T2 review |
| Architecture, security, migration, or high-consequence change | T2 preparation, T3 design or review, deterministic validation |
| Candidate fault diagnosis | Low-cost evidence gathering and hypothesis formation, then a higher-tier adversarial validator with targeted contradiction searches |
| Backlog refinement | T1 research/preparation, T2 adversarial review when risk warrants |
| Review disagreement | Preserve both findings; use T3 adjudication only when evidence cannot resolve it |

Prefer a sequential quality gate over a swarm. Use fan-out only when the work
units are independent, the expected delay reduction exceeds coordination cost,
and one owner can aggregate the outputs.

## Required allocation record

Every planned task that may be delegated must record:

```yaml
required_capability_tier: T0 | T1 | T2 | T3
reasoning_effort: low | medium | high | xhigh
specialist_roles: []
parallelism: serial | partitionable | fan-out
escalation_triggers: []
verification_requirements: []
expected_output: <bounded artifact or decision>
economics_rationale: <why this is the least costly safe route>
```

The plan may use a platform-specific model mapping, but the durable contract
must remain capability-based so it survives model changes.

For diagnosis work, also record whether validation is required, the originating
tier, the minimum validator tier, the contradiction-search budget, and the
mutation gate. A diagnosis supported by existing evidence is not validated
until predicted disconfirming facts have been searched or explicitly marked
unavailable.

## Outcome telemetry

Record enough runtime evidence to improve routing without treating one result
as a universal rule:

- first-pass acceptance rate;
- validation and review failure rate;
- rework and escalation rate;
- cost and latency per accepted task;
- worker count and coordination overhead;
- reviewer disagreement and defect escape rate.

When a task class repeatedly fails at a tier, raise that class's default tier
or improve its contract. When a stronger tier adds no measurable reduction in
rework or defect escape, test a downgrade on a bounded sample. Optimize for
cost per accepted outcome, not raw token or call count.

## Evidence basis

This contract is informed by:

- [FrugalGPT](https://arxiv.org/abs/2305.05176), for adaptive cascades and
  cost/quality trade-offs;
- [RouteLLM](https://arxiv.org/abs/2406.18665), for preference-based routing
  between stronger and weaker models;
- [Scaling LLM Test-Time Compute Optimally](https://arxiv.org/abs/2408.03314),
  for difficulty-sensitive inference allocation;
- [Mixture-of-Agents](https://arxiv.org/abs/2406.04692), for diversity and
  aggregation trade-offs;
- [Agentless](https://arxiv.org/abs/2407.01489), for the value of simple,
  bounded software workflows; and
- [OpenAI reasoning guidance](https://developers.openai.com/api/docs/guides/reasoning),
  for reasoning-effort selection and evaluation by task difficulty.

These studies motivate the routing principles but do not establish universal
model rankings. Repository-specific telemetry and representative evaluations
remain authoritative for tier mapping.
