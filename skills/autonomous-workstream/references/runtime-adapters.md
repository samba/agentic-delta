# Worker Runtime Contract

Use this reference when the selected platform provides runtime APIs for
launching, monitoring, messaging, isolating, and cleaning up specialist
workers. The supervisor always remains the foreground main-thread loop.
Workers may run asynchronously in background sessions or jobs, but they remain
owned and polled by that foreground supervisor.

## Boundary

The worker runtime owns platform-specific worker lifecycle. Kanban remains the
source of truth for task eligibility, state, WIP, leases, claims, evidence,
review independence, and completion. Worker identities, liveness, fencing,
retry counts, and assignments remain live runtime state; they are not durable
run records. These remain live runtime concerns, not durable workflow state.

## Minimum operations

An adapter should provide the closest available equivalent of:

```text
probe_workers(worker_ids) -> workers, observed_at
submit_worker(task, briefing, environment) -> worker_id
acknowledge_worker(worker_id, task, lease) -> acknowledgement
status_worker(worker_id) -> state, progress, outputs, failure
follow_up(worker_id, message) -> acknowledgement
cancel_worker(worker_id) -> acknowledgement
collect_artifacts(worker_id) -> artifacts
release_worker(worker_id) -> cleanup result
provision_workspace(task, revision_scope, lane) -> workspace_id, path, branch, revision
verify_workspace(workspace_id) -> writable, repository, branch, revision, failure
```

The adapter must expose or document worker and task identity, task/lease
binding, repository/workspace identity, isolation, network access, execution
limits, follow-up, cancellation, cleanup, artifacts, status, and failure
semantics. It must not create a second supervisor lifecycle.

For implementation or revision-bound review work, provision an isolated writable worktree
or repository clone before dispatch. Bind its workspace ID,
path, branch, repository, and revision scope to the worker assignment. Verify
Git metadata writes and test/artifact locations before dispatch.

Before a worker claims a task, perform repository capability preflight covering
workspace writes, branch creation, Git metadata, and test/artifact locations.
A failed preflight leaves the task in `Ready` with a concrete environment
blocker; it does not create an `Active` claim.

## Dispatch sequence

1. The foreground supervisor selects or claims work through Kanban, consuming a
   lease when required.
2. Provision and verify the isolated writable workspace. If provisioning
   fails, leave the task `Ready`, suppress only the affected lane using the
   environment fingerprint, and continue independent work.
3. Build the live briefing from current task state, criteria, evidence,
   revision, authority limits, model tier, bounded next action, and expected
   checkpoint.
4. Submit exactly one worker for the task and verify its live identity.
5. Require the worker to acknowledge the task and lease, plus the workspace. Before any
   `Active` transition, the worker must complete capability preflight and emit
   a first live checkpoint containing its verified worker ID, task/lease IDs, start
   time, bounded next action, and environment result.
6. Only after that checkpoint may the worker invoke `task claim` using its
   verified runtime ID as actor. The supervisor must not claim implementation
   or emit worker checkpoints on the worker's behalf.
7. Monitor and follow up only within the task's authority and bounded
   objective. Collect artifacts and meaningful results before recording task
   events or moving state.
8. On success, failure, cancellation, or timeout, close and release the worker
   before admitting a replacement, then renew or release Kanban capacity using
   the recovery protocol.

## Recovery and evidence

If worker status is unavailable, a worker times out, or the runtime disappears,
stop dispatching through its lease and follow the coordination protocol. Fence
the worker before replacement. Do not mark a task complete from a missing or
partial response; inspect repository state and durable evidence, record the
meaningful recovery decision, and issue a fresh briefing before resuming or
reassigning.

When a worker reports a confirmed external-capability blocker, keep the task in
`Ready` but suppress it until the capability or environment fingerprint
changes. Re-test before clearing suppression; do not repeatedly redispatch the
same unavailable work.

For implementation completion, return the exact committed revision, workspace
identity, changed paths, and validation evidence. A review worker receives that
revision-bound artifact set in a different isolated workspace and validates the
committed revision, not an uncommitted parent checkout.
