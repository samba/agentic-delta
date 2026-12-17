---
name: kanban
description: Use when capturing intents, refining and prioritizing tasks, maintaining project state, coordinating pull-based work, or recording assurance, control, research, guidance, and evidence.
---

# Kanban Coordinator

Kanban is the durable work-state kernel for the project. It records intents,
tasks, customizable task states, dependencies, research inputs, assurance and
control checks, evidence, guidance, task events, and short-lived pull capacity.
It does not persist worker runs or attempt histories.

Use `scripts/kanban.py` for all Kanban state changes. Do not edit the SQLite
database directly. A coordinating runtime owns live worker sessions, worker
reuse, scheduling, queue draining, and recovery decisions.

Kanban does not verify runtime worker liveness or own dispatch handshakes. The
supervisor and selected runtime adapter own live supervisor/worker identities,
acknowledgements, checkpoints, fencing, and replacement idempotence. Kanban
persists only durable workflow state and meaningful outcomes; do not add worker
registries, checkpoint tables, or run history to compensate for live
coordination.

## Durable model

An intent is an objective or problem, classified by an extensible type such as
`feature`, `use-case`, `capability`, or `problem`. A task is actionable work;
bugs are tasks with `task_type=bug`. Tasks may serve multiple intents through
`task_intents`.

Every task has a foreign-key `state_id` into the project’s `task_states` table.
The default linear states are:

```text
Backlog → Ready → Active → Review → Done
```

Projects may add or customize states. Each state records predecessor and
successor metadata, WIP, entry/completion policy, and readiness requirements.
State names are descriptive only: custom states are new process steps, not
aliases for Backlog, Ready, Active, Review, or Done. Backlog is a state, not a
second work-item artifact.

The database persists meaningful task events, not worker heartbeats. A future
session resumes from the task state, latest task events, dependencies, checks,
evidence, and current pull capacity. The supervisor is a long-lived live
process, not a durable database object; it may be replaced at any time.

## Pull and flow rules

Read [pull-flow](references/pull-flow.md) before scheduling or dispatching.
Its detailed contract is canonical. The local invariants are:

- downstream capacity pulls work; outcome advancement outranks task-local
  convenience, and shortest-job preference applies only among comparable work;
- WIP limits are soft flow budgets, not admission guards or agent-count caps;
  overage is allowed when parallelism advances the outcome;
- review WIP is additional to implementation WIP; a full or over-limit state
  interrupts the supervisor and drives the next-action priority, but does not
  create a fake blocked task status;
- pull-capacity leases reserve short-lived capacity, not specific tasks;
- scale only from actual demand, reuse compatible workers serially, and keep
  assurance/control independent from implementation;
- every assignment has one bounded next action and an expected checkpoint.

Queues are not static holding areas. Every state transition is an active
pull-and-handoff process with predecessor exit criteria, successor entry
criteria, a responsible lane, required evidence, and an explicit rework path.
Moving a task with a direct state command does not substitute for that process.
Read [pull-flow](references/pull-flow.md) for the default transition processes
and apply the equivalent contract to custom states.

## Assurance and control

`specialist_roles` is the reusable role catalog. Before a task enters a state
whose policy requires assurance, a dedicated assurance-planning worker must
review the task incrementally from every active specialist perspective and
persist one task-specific assurance plan. Every active specialist must
contribute an assessment, but only applicable requirements become checks; a
specialist that identifies no applicable requirement contributes that judgment
without creating a `not_applicable` check.

One worker may perform multiple assurance and control checks for a task, but
the implementation lane remains separate. Every required check must pass or be
explicitly marked not applicable with a rationale before Done.

Guidance is one versioned `guidance` table containing the former principles
and tenets. `guidance_references` links guidance versions to the research
references supporting them. Guidance is baseline input, not a review-policy
engine.

Design agents must inspect references linked to the intent and task, gather
additional authoritative references when needed, and bind consequential design
decisions to those sources.

Research is part of task refinement, not an optional postscript. Before a
Backlog task is moved to `Ready`, the refining agent must review relevant
intent/task references, select sensible authoritative material, and determine
whether the task should adopt an existing pattern or deliberately extend it.
The refinement record should identify the selected pattern and why it fits;
new or reviewed sources should be linked to the intent or task. If no suitable
existing pattern applies, record that conclusion and the evidence supporting
the proposed approach.

When the task may benefit from reusable software, open-source library
selection is an explicit precursor to bespoke implementation. Research
maintained candidate libraries first and compare capability fit, compatibility,
integration cost, license, provenance, security, and replacement risk. Record
the selected library and rationale, or record why no candidate is suitable,
  before refining implementation work into `Ready`.

## Capability allocation metadata

Kanban may persist task-level allocation metadata, but it does not choose a
provider, model, or swarm topology. For delegated work, the task contract may
record `required_capability_tier` (`T0`–`T3`), `reasoning_effort`, specialist
roles, parallelism, escalation triggers, verification requirements, bounded
output, and an economics rationale. A coordinating runtime maps that durable
contract to available workers. The required tier is a floor; cost pressure or
worker availability alone does not justify a downgrade. Any escalation or
downgrade must be recorded with its evidence and realized outcome.

## Operating sequence

1. Capture the intent and its type, success criteria, constraints, authority,
   and stop conditions.
2. Research the intent and link reviewed sources.
3. Create bounded Backlog tasks linked to one or more intents.
4. Research and refine tasks into the configured pullable entry state only
   when relevant references have been reviewed, an existing pattern has been
   selected or consciously extended, any applicable open-source library
   candidates have been evaluated, and scope, ownership, acceptance,
   validation, dependencies, bounded work units, and a specialist-generated
   assurance plan are present.
   Every task brief must include the project's active guidance principles and
   tenets; workers evaluate them before beginning the task.
5. Pull eligible work within state WIP and downstream capacity, executing the
   defined transition process rather than treating the queue as passive.
6. Keep implementation isolated from assurance/control work.
7. Move completed output into the configured review/validation state only after
   the implementation-to-review handoff process produces its required revision,
   validation, and evidence. Review workers claim that existing review state
   without moving it or replacing the implementation owner, then build a fresh
   brief from current checks, evidence, revision, and task events.
8. Move work into a terminal state only after the review-to-terminal process
   satisfies that state’s required checks and evidence.
9. Re-evaluate the queues after every completion, review result, rework, or
   capacity release. A coordinating runtime may wait when no pullable work
   remains, but must continue auditing while any nonterminal or Backlog task
   remains.

The coordinating runtime may walk the board using `status --json` and may
probe live workers through its runtime channel. Kanban state alone cannot
establish runtime liveness. A board audit must account for all configured
states, including Backlog and terminal states; the runtime may focus
prioritization on active states while still inspecting Backlog for
replenishment, dependency release, and completion. Occupancy, WIP limit,
fullness, and overage are durable flow facts; worker liveness and dispatch
remain runtime concerns.

For a continuation request, report each active stage's live worker count and
durable queue pressure separately: queued and pullable tasks, WIP occupancy and
overage, oldest queued age, and hunger for eligible predecessor work. A hungry
stage pulls from its predecessor after exit criteria are met; a full stage
prioritizes clearing its own pressure instead of admitting more upstream work.

Completion-oriented runtimes must keep a recurrent loop across all non-terminal
states, including Backlog, and must not stop merely because no task is
currently pullable. The runtime owns the completion predicate, including the
requirement that Backlog is drained and all required checks, evidence, and
handoffs are complete.

An execution request is not complete when `Ready=0`, when one worker finishes,
or when the foreground turn is ending. Before stopping, the coordinating
runtime must run a final scheduling pass that accounts for Backlog tasks whose
dependencies and entry requirements are now satisfied, every actionable review
item, and every recoverable stale or failed worker.

Reaching any apparent completion gate requires a fresh board read. If any
in-scope Backlog task remains, the coordinating runtime must arrange refinement
before terminal completion. Do not terminate because no task is pullable at
that instant or because Ready is at its soft WIP target. Completion requires
zero Backlog tasks and every task in a configured terminal state after the
fresh read.

When a worker is recoverable but cannot continue, use `task requeue` with a
truthful reason and the appropriate predecessor state. Do not use Review as a
generic holding state, and do not invent a blocked status for full capacity.

The coordinating runtime should read `references/pull-flow.md` before
dispatching work. It should reuse compatible review workers serially, avoid one
worker per review criterion by default, and preserve Kanban leases, task claims,
evidence, and review independence as authoritative durable facts.

## Interaction modes

Distinguish the requested operating mode before changing state:

- **status:** inspect and report; do not start or change work;
- **planning/refinement:** clarify, research, split, prioritize, and prepare
  work; do not implement;
- **execution:** pull, dispatch, implement, review, validate, and continue
  until the runtime's completion gate is satisfied or an explicit authority,
  dependency, external, or user stop condition prevents further progress.

Do not treat a completed slice as completion of an execution request.

## Purge discipline

Task purge is explicit and destructive, even though associated task records
are cascaded. Before purging a task, confirm that it is terminal, required
checks and evidence are complete, task events have been reviewed, and no
follow-up, validation debt, or residual-risk decision still depends on it.

## Legacy migration and repair

Opening a legacy Kanban database may invoke schema and data migration. Treat
that migration as a durable state change even when the requested command is
otherwise read-only. The migration contract is:

- preflight legacy references before changing the database;
- preserve every valid dependency edge;
- skip orphaned, self-referential, duplicate, or otherwise invalid edges
  without weakening foreign-key enforcement;
- report every skipped edge deterministically, including its source row or
  endpoint identifiers and the reason it was skipped;
- complete schema changes, row migration, validation, and legacy cleanup as
  one atomic operation, or leave the original database untouched on failure;
- never require an agent to repair migration state with direct SQL.

The preferred implementation migrates into a temporary database, validates
the result, and atomically replaces the original only after success. An
in-place implementation is acceptable only if its transaction boundary also
covers schema changes, migrated rows, validation, and cleanup. Toggling
`PRAGMA foreign_keys` to make invalid legacy data insertable is not a repair
strategy.

Migration diagnostics must be available through the public helper, with a
read-only check mode and a repair mode when repair is needed. After migration,
`status`, `intent list`, and `validate` must work without direct database
access. Add regression fixtures for valid edges, missing endpoints,
self-edges, duplicates, and injected migration failure; verify that failed
migrations leave the source database unchanged.

## Commands

See [commands](references/commands.md) for the compact helper interface.
Read that reference before invoking the helper; its common command examples
are the tested operational cookbook, so routine CLI discovery is unnecessary.
Use `status --json` for scheduler-oriented state and `validate` for an explicit
integrity audit.

The command service has a deliberately narrow boundary: it provides
transactional durable state changes, pull selection and claiming, capacity
reservation, task events, checks, evidence, and scheduler-readable status.
The supervisor owns ranking policy, worker dispatch, reuse, liveness, and
inter-agent messages. Do not add persisted worker sessions or a general
command bus to compensate for live coordination.
