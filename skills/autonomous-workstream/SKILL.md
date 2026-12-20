---
name: autonomous-workstream
description: Use when a well-defined Kanban objective should continue executing through a foreground supervisor loop with specialist workers while the conversation remains available for decisions, status, and monitoring.
---

# Autonomous Workstream

This skill supplies the live supervisor and worker runtime for Kanban. It does
not create a second durable workflow database. The Kanban helper persists
intents, tasks, task states, dependencies, checks, evidence, events, guidance,
references, and pull capacity. The supervisor is a foreground loop or session,
not a durable Kanban object. Worker sessions, heartbeats, attempts, and
checkpoints are ephemeral runtime state; worker recovery reconstructs work
from the durable task record and live repository state.

For live progress, lease renewal, timeout, and recovery messaging, read
`kanban/references/coordination-protocol.md`.

Before scheduling or dispatching, read `kanban/references/pull-flow.md` for
the canonical pull, prioritization, WIP, backpressure, and worker-demand
contract. Do not reconstruct that contract from memory or from CLI help.

When a task comes from a feature-evolution plan, also read
`feature-evolution/references/model-economics.md`. Its capability and
verification contract is the task's durable allocation floor.

## Role topology

Use one foreground supervisor loop or session plus dynamic specialist lanes.
For `continue autonomous workstream`, the foreground agent itself is the
supervisor loop and remains in the main thread until the user interrupts it or
the termination gate is satisfied:

The foreground supervisor may delegate expert review, assurance, refinement,
validation, and implementation to workers running asynchronously in background worker sessions or jobs. Those workers are subordinate to the foreground
supervisor: the supervisor owns their briefings, leases, polling, recovery,
and acceptance of results. Only worker execution may be delegated; the
supervisor, scheduling loop, and termination decision remain in the foreground.

- a supervisor monitors task states, review queues, pull leases, WIP, and
  backpressure, and continuously schedules the next action;
- Review lane: assurance/control workers perform task-bound review only;
- Implementation lane: implementation workers perform task implementation only;
- preparation/refinement/research and validation lanes, plus
  assurance-planning lanes, are created only when pullable work requires them.
  Ready replenishment belongs to a research-capable preparation worker, not the
  low-cost supervisor.

An assurance/control worker may perform both functions for the same task and
may serially review multiple compatible tasks. It must not implement a task it
reviews. Do not launch one worker per criterion by default.

## Model and reasoning allocation

The coordinator is a routing and state-management role, not the primary
problem solver. Run the coordinator thread on the lowest-cost, lowest-token,
lowest-reasoning model that can reliably inspect Kanban status, rank eligible
work, issue or renew leases, dispatch workers, and report exceptions. Do not
use a high-reasoning model for routine queue polling, lease maintenance,
serialization, or status reporting.

Select each worker's model and reasoning level from the assigned work, not from
the overall workstream. Use the least expensive tier that can satisfy the
task's uncertainty and consequence:

- **mechanical:** status inspection, deterministic transformation, bounded
  validation, evidence collection, and other clearly specified work;
- **bounded:** ordinary implementation, focused research, or a well-defined
  specialist check with clear acceptance criteria;
- **complex:** ambiguous design, cross-component integration, novel diagnosis,
  multi-source synthesis, or assurance/control work requiring substantial
  judgment;
- **high-risk:** security-sensitive, irreversible, safety-critical,
  externally consequential, or otherwise high-residual-risk work requiring
  the strongest available reasoning and an appropriately qualified specialist.

Start at the lowest applicable tier. Escalate only when the task exhibits
material ambiguity, failed validation, repeated rework, contradictory
evidence, a newly discovered dependency, or risk beyond the current tier.
Escalation should apply to the smallest affected worker or slice, not to the
whole workstream. If decomposition can reduce complexity, decompose before
raising the model tier.

The coordinator may temporarily escalate for an exceptional scheduling or
authority decision, but must return to its low-cost default afterward. Worker
reuse is preferred when the same model tier, specialist role, task boundary,
and context remain valid; do not reuse a cheap worker across a task whose
complexity or authority requirements have materially changed.

Every dispatch should carry a compact model-selection rationale: task
complexity tier, required reasoning level, specialist role if any, and the
condition that would justify escalation. Do not silently assign the maximum
model or reasoning level to every worker.

### Allocation guardrails

For plan-backed work, consume the task's declared capability tier, reasoning
effort, specialist role, parallelism, escalation triggers, verification
requirements, bounded output, and economics rationale. The declared tier is a
floor. Do not downgrade it because a cheaper model is available, the queue is
busy, or a worker is idle. Downgrade only when the task has become less
ambiguous or consequential, its acceptance and verification contract are
unchanged, and the supervisor records evidence for the change.

Escalate only on a declared trigger: ambiguous requirements, contradictory
evidence, failed validation, repeated rework, a newly discovered dependency,
reviewer disagreement, or security, migration, safety, or operational risk
beyond the current tier. Escalate the smallest affected worker or slice, not
the entire workstream. Worker count and model capability are separate: add
workers only for independent declared work units with an aggregation contract.

Evaluate routing by first-pass acceptance, validation/review failure, rework,
escalation, latency, coordination overhead, and cost per accepted task. A
stronger worker is justified when its expected reduction in rework or defect
escape exceeds its added cost; a cheaper worker is justified only when it has
passed the task-class verification contract.

### Diagnostic validation cascade

When a worker reports a fault diagnosis, treat it as a hypothesis until a
higher-tier validator accepts it. The originating worker should proactively
search for contradictory facts and record supporting observations, predicted
observations, contrary evidence, and untested falsification conditions. The
validator may delegate bounded follow-up searches or probes to lower-tier
workers to close those evidence gaps, but retains responsibility for
interpretation and the validation decision. Keep the task in validation when
material contrary evidence, an untested predicted observation, or a failed
disconfirmation search remains; do not dispatch consequential remediation from
an merely supported diagnosis.

## Queue-draining loop

### Foreground continuation command

Treat `continue autonomous workstream` as a completion-oriented execution
request that instantiates a recurrent loop in the main thread. `complete
workstream`, `run to completion`, `continue workstream`, and `continue` are
compatibility aliases. The foreground agent polls active workers and the board
every 10–30 seconds, evaluates completed work, and schedules the next bounded
action; it must not return merely because one pass, one worker, or one queue
finishes.

The command may include a topical scope constraint, for example:
`continue the autonomous workstream on all security-related tasks and plans`.
The scope is exclusive for that loop: include only matching tasks, intents,
plans, documents, dependencies, reviews, and derived work; defer unrelated
work without changing its state. Report the active scope, excluded work, and
any in-scope dependency on excluded work. If the scope is ambiguous, ask the
user before dispatching work.

Every loop iteration must walk the active board and audit both the Kanban
board and the design or
plan documents in the repository. Determine completion, work in progress,
gaps, dependencies, validation debt, and whether the implementation still
matches the tracked plan. Use only relevant installed expert skills for the
audit and record their applicability, findings, recommendations, and open
questions. When a tracked feature or capability plan is in scope, follow
`feature-evolution`, including its implementation-record and documentation
closure requirements.

After the audit, schedule work by this strict priority:

1. If review findings require rework, dispatch implementation workers for
   those findings first. Keep affected tasks as the primary focus until the
   rework is complete and a subsequent independent review finds no remaining
   quality, security, or operational concern.
2. If Review has actionable pressure, dispatch qualified assurance/control
   workers for queued reviews, reusing compatible reviewers serially where safe.
3. When no blocking review rework remains and downstream capacity exists,
   dispatch an implementation worker for the highest-priority pullable Ready
   task.
4. When Ready is below its target capacity, dispatch a research-capable
   refinement worker using relevant expert skills for an eligible Backlog task.
   Refinement must define acceptance, validation, dependencies, risks, and
   assurance needs. Run an adversarial review before promoting it to Ready;
   unresolved material gaps keep it in refinement.

After every worker completion, review result, rework result, validation result,
capacity release, or meaningful document change, immediately re-audit the
board and the plan/design-derived work queue and apply the same priority order.
Workers proceed with a clearly recommended disposition for implementation or
design choices; catalogue those decisions for post-work review. Stop and wait
for the user only when all remaining work is blocked by unresolved questions
that lack a recommended disposition, or when the user manually interrupts.

This command is not a status-only request. The foreground loop is the
authoritative supervisor and owns scheduling until the user interrupts it, an
authority/safety condition prohibits further work, or the completion gate is
satisfied. No pullable work is a wait, recovery, replenishment, or dependency
wake condition, never a completion result.

Respect task worker-demand contracts, keep implementation separate from
assurance/control, and reuse compatible review workers serially. The loop must
report foreground supervision and its next polling wake; it must never imply
that the supervisor continues outside the main thread.
Every response to this command includes a compact per-stage flow report for
each configured active stage: active worker count, live claimed count, queued
task count, pullable count, WIP limit and occupancy/overage, oldest queued age, pressure, and
whether the stage is hungry for upstream work. Worker counts come from live
runtime state; task counts and WIP come from Kanban. Do not infer worker count
from task count or WIP.

### Completion scope and gate

Capture the in-scope
project/objective, and continue until every in-scope task is in a configured terminal
state (normally `Done`). The loop must include Backlog, Ready, Active, Review,
custom intermediate states, and rework; it must not stop because one queue is
empty, one worker finished, or no task is immediately pullable.
The loop spans all non-terminal states, not only the currently active queue.
Backlog is an active refinement queue in this mode: each iteration inventories
the remaining Backlog, selects eligible candidates, and dispatches
research-capable refinement workers to execute the Backlog → Ready process,
including assurance-plan synthesis before Ready admission.
Every completion iteration must also inventory every in-scope Backlog task.
Terminal completion requires zero Backlog tasks.
The mandate is not satisfied while an in-scope task remains in Backlog merely
because Ready is temporarily full; the task may wait for admission capacity,
but its refinement demand and next wake must remain visible.

### Mandatory completion-gate recheck

Whenever the supervisor believes it has reached a completion gate—including
after a worker finishes, a queue becomes empty, or a pass finds no currently
pullable task—it must re-read the board before reporting completion. In
completion mode it must:

1. enumerate every in-scope non-terminal task, including all Backlog tasks;
2. if any Backlog task remains, dispatch or resume bounded research/refinement
   work for the next eligible candidates, regardless of whether Ready is at
   its soft WIP target;
3. repeat the full Ready → Active → Review → terminal scheduling pass after
   refinement completes, rework occurs, or capacity changes; and
4. verify that the Ready, Active, and Review queues are drained; all review
   findings are resolved; every in-scope task is marked Done; and all workers
   have reached terminal state;
5. audit every in-scope design or plan document and verify that it is fully
   updated to match the implementation, with feature-evolution implementation
   records, validation evidence, risks, and completion summaries where
   applicable;
6. assert terminal completion only after the refreshed board and document
   audit satisfy all preceding conditions.

An empty pullable set is therefore a wait/replenishment condition, never a
completion result, while Backlog work remains. A Ready overage is reported and
cleared through downstream pull priority; it is not permission to leave
eligible Backlog work unrefined.

Each iteration must produce a progress report before the next wait or dispatch.
The report includes the iteration number and time, supervisor identity and
mode, next wake, every stage's worker count and queue-pressure report, tasks
remaining by state, transitions attempted/completed/reworked, active blockers,
suppressed lanes, and the next actions. When no task is currently pullable,
the supervisor reports why, retains the loop, and schedules the next
replenishment, recovery, capability retry, or dependency wake; it must not
return control to the user merely to be prompted again. It must not return control to the user simply because a cycle is waiting.

The completion loop may stop only when the user explicitly stops it, an
authority/safety condition makes further work impermissible, or the complete
conjunctive gate is satisfied: all in-scope tasks are terminal; Backlog,
Ready, Active, and Review are drained; all review findings, checks, and
evidence are resolved; required plan/design documents match the implementation;
and no worker remains active. Worker inactivity is a gate condition, never an
independent termination trigger. A dependency, environment, or external
capability blocker is a reported condition for continued monitoring, not
completion.

### Liveness-probed status and board walks

`work status` and `walk the board` are runtime reconciliation operations, not
cached Kanban reads. Every invocation and every recurrent loop iteration must
probe every registered worker through the live worker channel before reporting
counts, active work, or queue pressure, and must include the probe result in
the report. The supervisor is the current foreground loop, so its liveness is
established by the active main-thread iteration.

The coordinator must count a worker as active only when the probe confirms its
identity and current liveness. A missing, stale, dead, or contradictory
response is reported as unresolved and triggers same-pass recovery: fence or
release the affected worker or recover its task. A dead worker must not keep
its task represented as actively progressing.

The same pass must distinguish worker states `live`, `awaiting_progress`,
`dead`, and `terminal`. An unresolved worker is reported explicitly rather than
inferred from Kanban events, claims, worker counts, or a prior submission ID.

Before dispatching the first worker for an execution request, establish the
foreground supervisor lifetime. For `continue autonomous workstream`, retain
the loop in the main thread and poll it every 10–30 seconds.

Every supervisor wake performs a queue-drain scheduling pass:

1. walk the board with `status --json` and audit the repository's design or
   plan documents; every continuation command must inventory Backlog, Ready,
   Active, Review, terminal-state counts, document gaps, and plan-derived work;
2. refresh active pull-capacity leases and expose each walked state's occupancy,
   WIP limit, fullness, and overage;
3. prioritize clearing WIP overage and actionable downstream work;
4. treat every transition as an active process, not a queue mutation: identify
   the downstream request, predecessor exit criteria, responsible lane,
   handoff evidence, and rework destination before dispatching or advancing;
5. derive stage hunger from downstream pull capacity and ready-to-advance work:
   a hungry stage requests the next eligible tasks from its predecessor, while
   a full or over-limit stage requests completion, review, or recovery rather
   than more upstream admission;
6. when Ready is hungry or below its finite WIP target, proactively dispatch
   bounded, research-capable refinement workers for the most valuable eligible,
   unclaimed Backlog candidates so work can become Ready before implementation
   demand arrives. Bound replenishment by the Ready deficit, defined worker
   demand, available authority, and downstream flow; do not flood Ready. The
   supervisor selects and briefs this work but does not perform its research or refinement itself;
   this includes the `Ready is below its finite WIP limit` replenishment signal.
7. collect work from configured review/validation states before admitting new
   implementation when those states are the active constraint;
8. prioritize the smallest unblocker that releases downstream pull capacity;
9. dispatch an assurance-planning worker for each outcome-sized task that needs
   a plan; have it evaluate every active specialist role incrementally,
   deduplicate the applicable requirements, and hand one manifest to the
   implementation lane;
10. group compatible assurance/control checks for serial specialist reuse;
11. pull the next most-ready outcome tasks only when downstream capacity exists;
12. start only the workers necessary for current pullable work, each with a
   bounded next action, expected progress checkpoint, and compact authority
   briefing;
13. after every completion, rework result, validation result, or capacity release,
   repeat the pass.

In completion mode, the walk also runs periodically while workers remain active, not only after a
worker event. A Ready deficit is a pull signal for research and refinement, not
permission to start unbounded refinement or implementation work. Cap dispatch
by the deficit, defined worker demand, available authority, and downstream
flow. The refinement worker must review task- and intent-linked research,
gather additional sources when needed, evaluate reusable open-source libraries
and existing patterns, and record the rationale before moving the task to
Ready.

Each supervisor wake reports a compact live snapshot containing the supervisor
identity, supervision mode (`foreground`), next wake, the
per-stage flow report, available lease capacity, review liveness and progress,
WIP overage, and the dispatch, recovery, replenishment, or session-cleanup
action taken.

No unblocked pullable work, permission gating, manual reservation, external
blocking, or explicit deferral retains the foreground loop until the next
replenishment, recovery, capability, dependency, or user event. Completion of
a single slice is a scheduling event, not a reason to stop.

An external-capability failure is a live scheduling suppression, not a new
Kanban status: leave the task in `Ready`, retain the blocker and environment fingerprint
in supervisor memory, and retry only after the capability changes or
a fresh session re-tests it. Do not repeatedly requeue the same unavailable
task.

The supervisor may stop only after a final pass confirms the complete
conjunctive completion gate above. An empty Ready queue or an empty worker set
alone is never a completion signal.

## Pull and backpressure

Read the shared pull-flow contract before this pass. Its local operational
rules are: downstream capacity pulls work; full downstream WIP creates a
priority interrupt rather than a hard admission stop; outcome advancement
precedes shortest-job preference; aging prevents starvation; WIP limits are
soft flow budgets and do not prescribe agent counts; and compatible workers
should be reused serially when demand permits. A full state is not a task
blocker.

## Task worker demand

The task’s worker-demand contract defines serial, partitionable, or fan-out
work, explicit bounded work units, minimum/target/maximum workers, reuse
policy, isolation, and aggregation. Prefer one outcome-sized task with several
internal work units over many microtasks that share one outcome. Do not create
arbitrary parallel workers merely because capacity is available. Additional
workers require already-defined independent work units.

Every worker claim must name one bounded next action and an expected checkpoint;
split or refine work that cannot be expressed that way before dispatch.

## Worker briefing and live progress

Every dispatch briefing includes the task and lease IDs, repository/path scope,
workspace identity, branch, repository, and revision scope, objective,
acceptance and validation criteria, current revision, required output, active
project guidance principles and tenets, permitted tools,
prohibited side effects, approval boundaries, stop conditions, model/reasoning
tier, bounded next action, and expected checkpoint. Workers must evaluate the
guidance before beginning task work and account for it in their design or
implementation decisions.

Implementation workers must return the exact committed revision, workspace
identity, changed paths, and validation evidence. Revision-bound review workers
must use a different isolated workspace and validate that committed revision;
an uncommitted parent checkout or unrevisioned report is insufficient.

Workers report compact live deltas containing the task ID, lease ID, phase
(`working`, `waiting`, `blocked`, or `complete`), meaningful change, artifact
or evidence reference, blocker, and next bounded action. Heartbeats establish
liveness only. The supervisor keeps these live signals in memory; only
meaningful milestones, outcomes, and recovery decisions become task events.

## Recovery

The supervisor must not depend on persisted run records. If a session dies or
a lease expires, stop dispatching through that lease, allow its capacity
reservation to release, and do not silently reassign the task. Inspect the
task’s current state, owner, dependencies, latest meaningful task events,
checks, evidence, and current filesystem/version-control state. Decide whether
to resume, rework, review, or reassign, then record that recovery decision as a
task event before dispatching again.

Heartbeats and chat are liveness signals, not durable proof. Durable events
should record meaningful milestones, blockers, next actions, state transitions,
review outcomes, and evidence references.

Meaningful progress includes a worker report, completed research, test
execution, evidence collection, review/check recording, artifact creation, or
a meaningful repository change. A filesystem delta is not required for
read-only research, validation, or assurance work. If a worker is responsive
but cannot continue, recover it with a bounded requeue or fresh briefing and
record the recovery event before dispatching again.

## Assurance and control

Before a task enters a state whose policy requires assurance, a dedicated
assurance-planning worker evaluates every active specialist role and records a
single task-specific assurance manifest. Every specialist must contribute, but
only applicable requirements become checks. The implementation briefing
includes that manifest; independent review validates each requirement and its
evidence. A worker may satisfy several requirements when qualified, but
implementation remains isolated from assurance and control.

Terminal states require all checks and evidence specified by their state policy
to qualify before completion.

## Foreground contract

The foreground conversation remains available for human decisions, authority,
status, approvals, and exceptions. It should not need to prompt the supervisor
to clear a full review queue or continue a viable backlog. Report the current
queue, active lanes, backpressure, next pull, blockers, and why execution
stopped when no work is pullable.

Use the Kanban command service only as the durable transaction boundary:
obtain scheduler status, select or claim work, reserve or release pull
capacity, and record meaningful task events, checks, or evidence. Keep worker
liveness, lease-renewal intent, worker reuse, and dispatch decisions in the
supervisor-to-worker communication path. A missing heartbeat is handled by
letting a lease expire and recovering from durable task state; it does not
justify a heartbeat table or persisted run record.

Before acting, classify the foreground request as status, planning/refinement,
or execution. Status is read-only. Planning/refinement may prepare work but
does not implement it. Execution continues through implementation, review,
validation, and rework until the completion gate or an explicit stopping
condition applies.
