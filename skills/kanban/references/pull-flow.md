# Pull Flow, Capacity, And Worker Demand

Read this reference when dispatching background work, selecting the next task,
scaling workers, or handling a full downstream WIP buffer.

## Pull contract

Each stage advertises pull capacity before upstream work is admitted. A pull
request contains the stage, lane, available task slots, eligibility criteria,
required output, owner, issuance time, expiry, and idempotency key. It reserves
capacity, not a specific task. A task becomes committed only when a worker
claims it.

Pull requests are short-lived and renewable. Renewal requires a live lane and
recent meaningful progress. Expiry releases capacity without moving the task to
`Blocked` and without creating a capacity-status task event.

Choose the next task by downstream eligibility first, then critical-path or
unblock impact, then outcome advancement, then shortest estimated job, then age,
then task priority. Outcome advancement means choosing the task that most
advances an intent toward a concrete, usable, and independently verifiable user
capability. Prefer one bounded task for a coherent, usable, independently
verifiable outcome. Keep implementation steps inside that task as declared work
units; split only when the resulting tasks have separate outcomes, ownership,
review contracts, or useful independent pullability. Use shortest-job-first
only among otherwise comparable outcome tasks and apply aging so longer tasks
are not starved. Pull only work that satisfies the next stage's entry contract
and has a bounded handoff to its required output.

## Stage transition processes

A queue is a waiting area, not a completion state. Every transition is an
active pull-and-handoff process: the downstream stage requests eligible work,
the responsible lane performs the predecessor exit work, evidence is assembled,
and only then is the task moved and handed to the next stage. A state change by
itself is not evidence that the transition process occurred.

The default workflow defines these processes:

| Transition | Responsible process | Required handoff | Failure or rework |
| --- | --- | --- | --- |
| Backlog → Ready | Research-capable refinement worker reviews linked research, selects or extends a pattern, evaluates applicable open-source libraries, applies guidance, defines an outcome-sized task and bounded work units, and dispatches an assurance-planning worker to synthesize every specialist contribution into applicable requirements. | Ready task contract, work-unit plan, assurance manifest, and refinement rationale. | Remain in Backlog with the missing refinement input recorded. |
| Ready → Active | Implementation demand pulls an eligible task; a worker receives a verified writable workspace, completes preflight, emits its first checkpoint, and claims the task. | Worker/lease identity, workspace, bounded action, and active checkpoint. | Remain in Ready; release capacity and suppress only a confirmed environment blocker. |
| Active → Review | Implementation worker completes the bounded slice, commits the revision, runs validation, records revision-bound evidence, and hands off the current artifact set. | Exact revision, changed paths, tests, evidence, and review brief. | Rework in Active or requeue to the predecessor with a concrete reason. |
| Review → Done | Independent assurance/control worker pulls the review, evaluates all task-bound checks and evidence against the current revision, and qualifies terminal criteria. | Passed or justified checks, evidence, findings, and completion decision. | Rework to the configured predecessor; never silently mark Done. |

For custom workflows, define the equivalent process between every predecessor
and successor using the predecessor's exit criteria, successor's entry
criteria, responsible lane, handoff evidence, and rework destination. State
names, WIP values, or a direct `move` command do not define that process. If
the process or handoff is unclear, do not advance the task; ask for refinement
or record the concrete missing input.

In `complete workstream` mode, Backlog is never treated as an excluded source
queue. Each iteration inventories its remaining tasks, dispatches bounded
research/refinement work for eligible candidates, even when Ready is at its
soft WIP target. Any resulting Ready overage is exposed as downstream pressure
and cleared by pull priority. Completion requires the in-scope Backlog to be
empty and all admitted work to reach a terminal state.

## WIP and worker demand

Column WIP limits are soft flow budgets: they indicate desired buffering and
parallel task flow, but do not reject task admission or prescribe worker count.
Review/validation-state WIP is independent from implementation-state WIP. A review slot may
use multiple agents when the task demand requires it; several compatible tasks
may share one persistent worker serially.

Every non-serial task declares a worker-demand contract:

- `serial`, `partitionable`, or `fan-out` parallelism;
- bounded work units with role, scope, ownership, dependencies, and output;
- minimum, target, and maximum worker demand;
- worker reuse and isolation policy;
- completion aggregation and acceptance rules.

The supervisor scales only from necessity: eligible work is waiting, existing
workers cannot meet the queue-age or service target, additional work units are
already defined, and the increase fits the task, run, host, and authority
limits. It does not scale merely because parallelism is possible.

## Backpressure

Observe pressure independently for implementation, review, validation, and
delivery. Use occupancy, overage, oldest-item age, arrival and completion rates,
worker demand, and predicted time to WIP breach. A full downstream buffer raises
the priority of completing, validating, repairing, or reviewing that state; it
does not itself reject upstream admission. Tasks retain their ordinary `Ready`,
`Active`, or `Review` state.

If downstream work is independently executable, scale its workers when pressure
shows that capacity would reduce delay. If it is waiting on an approval,
dependency, shared write, or unavailable artifact, do not scale; leave the
work in its ordinary state until the downstream condition changes. Parallel
implementation may continue past a soft downstream WIP budget when its defined
work units advance a valuable outcome and the supervisor continues to
prioritize clearing the overage.

## Stage hunger

Treat each configured non-terminal stage as a pull point. A stage is hungry
when it has available downstream worker or lease capacity and eligible work in
its predecessor has satisfied the predecessor's exit criteria. Hunger flows
upstream: Review hunger asks Active work to advance; Active hunger asks Ready
work to advance; Ready hunger asks bounded research/refinement workers to
advance eligible Backlog tasks into Ready. A full or over-limit stage is not
hungry for more upstream work; it creates a priority request to clear,
validate, repair, or review the stage.

The supervisor should report stage hunger separately from occupancy and worker
count. Occupancy is durable task state, worker count is live runtime state, and
hunger is a scheduling judgment derived from downstream capacity, eligibility,
and exit criteria. Proactive Ready replenishment is permitted when Ready is
hungry or below target, but it remains bounded by refinement demand and the
available pull path; it must not flood the board.

## Completion priority

The coordinator prioritizes completing, validating, and repairing in-flight
work before pulling new backlog work. A completed slice is a scheduling event:
route its result, release or renew pull capacity, and reevaluate every affected
stage before admitting more upstream work. Refinement may prepare candidates,
but must not flood `Ready` or `Active` beyond the available pull path.

## Review independence

A reviewer may perform both assurance and control for a task when the review
criteria and evidence are task-bound, but the reviewer must not implement that
task. A reviewer may be reused across tasks serially with a fresh task-scoped
briefing. Use a fresh worker identity whenever implementation ownership,
specialist authority, artifact isolation, or required independence changes.
