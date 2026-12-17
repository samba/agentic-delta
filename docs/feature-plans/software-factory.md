# Software Factory Capability

- Status: refined
- Owner / decision-maker: User
- Source proposal: conversation request dated 2026-12-04
- Last reviewed: 2026-12-04
- Current revision / commit: working tree design
- Evidence manifest: [software-factory.json](../evidence/software-factory.json)

## Outcome and scope

### Desired outcomes

Create a reusable software factory that lets project teams move from intent to
verified, operable releases through self-service workflows, while preserving
team ownership of product decisions and code. The factory should reduce
cognitive load and repeated delivery work without becoming a mandatory central
bottleneck.

Success means a project can adopt a supported path and independently:

1. describe its product, architecture, ownership, risk class, and supported
   environments;
2. build and test from a known source revision;
3. produce an attributable artifact, SBOM, provenance, and evidence bundle;
4. promote through controlled environments with observable stop and rollback
   conditions; and
5. inspect delivery and runtime feedback, then improve the path or product.

### Users and use cases

- Product or project owner: define outcomes, risk, release authority, and
  acceptance evidence.
- Developer: create or update a project using a golden path and receive fast,
  actionable feedback.
- Platform engineer: publish, version, operate, and improve factory
  capabilities as an internal product.
- Security / supply-chain reviewer: verify identity, policy, provenance,
  dependencies, SBOM, and exception evidence.
- Operator / support owner: deploy, observe, recover, and roll back a release.
- Future agent or automation worker: perform bounded, auditable work using
  project-scoped authority; never become an unreviewed trust boundary.

### In scope

- project catalog and ownership metadata;
- reusable templates and golden paths;
- build/test/release orchestration;
- isolated execution workers and environment promotion;
- policy, assurance, evidence, provenance, and artifact metadata;
- observability, delivery metrics, feedback, and platform product management;
- migration and adoption patterns for heterogeneous projects.

### Non-goals

- forcing every project into one language, cloud, deployment model, or portal;
- replacing product discovery, architecture judgment, or team ownership;
- building a universal abstraction over every infrastructure service;
- claiming compliance from a scanner score or a generated document;
- making autonomous agents a privileged release authority by default.

### Constraints and decisions needed

- Initial project portfolio, languages, deployment targets, and risk classes are
  not yet specified.
- The first pilot must be chosen before selecting vendor-specific components.
- The user must decide which release classes require human approval, which may
  auto-promote, and where the factory may provision infrastructure.
- SLOs, cost ceilings, data residency, retention, and support hours are
  product-specific decisions, not universal platform defaults.

## Research and evidence

The evidence bundle records sources and claim provenance. The main findings
are:

- A platform should be treated as an internal product with self-service golden
  paths and feedback loops. CNCF describes internal platforms as interfaces,
  capabilities, and golden paths owned by a platform team; DORA's current
  platform guidance recommends a minimum viable platform, clear feedback,
  extensibility, and balanced delivery/experience measures. DORA also reports
  that platform outcomes can worsen when the platform adds handoffs or
  mandates exclusive use. This supports optional, user-centered paths rather
  than a central gate for every action. [CNCF Platforms White Paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/),
  [DORA platform engineering guidance](https://dora.dev/capabilities/platform-engineering/),
  [DORA 2024 research](https://dora.dev/research/2024/dora-report/)
- Secure development must cover organizational preparation, protection of the
  software, production of secure software, and response to vulnerabilities.
  [NIST SP 800-218 SSDF](https://csrc.nist.gov/pubs/sp/800/218/final)
- SLSA Build L1 establishes provenance; L2 adds signed provenance from a hosted
  build platform; L3 adds stronger isolation and tamper resistance. The factory
  should adopt levels by artifact risk instead of treating one level as a
  universal badge. [SLSA Build Requirements](https://slsa.dev/spec/v1.2/build-requirements)
- SPDX provides interoperable BOM metadata, while OpenTelemetry provides
  vendor-neutral telemetry signals. Neither, by itself, proves completeness,
  correct retention, security, or operational readiness. [SPDX](https://spdx.dev/specifications/),
  [OpenTelemetry](https://opentelemetry.io/docs/concepts/observability-primer/)
- Reliability should be defined through user-centered objectives, observable
  failure conditions, and explicit recovery actions. [Google SRE SLOs](https://sre.google/sre-book/service-level-objectives/)

## Refined design

### Operating model

The software factory is a platform product with a small platform team and
project teams as customers and co-owners. It publishes versioned capabilities,
templates, contracts, examples, migration guides, support channels, and
deprecation policy. A golden path is the easiest safe path, not the only path.

The default interaction is repository- and API-centric. A portal may provide
discovery and forms, but it must not be the only interface or the source of
truth. Project configuration, policy exceptions, and release intent remain
reviewable in version control or a durable control-plane record.

### Logical architecture

```text
 Project intent + source repositories
              |
              v
   Factory control plane / catalog
   - project metadata and ownership
   - workflow and policy evaluation
   - evidence and provenance graph
   - artifact / environment records
              |
      +-------+--------+
      v                v
 Isolated execution   Promotion controller
 workers              - environment policy
 - build/test         - approvals / flags
 - scan/package       - rollout / rollback
 - SBOM/provenance
      |                |
      v                v
 Artifact + evidence   Runtime environments
 registries            + OpenTelemetry signals
      \                /
       v              v
        Feedback, support, and improvement
        - delivery metrics
        - reliability/security findings
        - developer feedback
        - path revisions and follow-up work
```

### Component boundaries

1. **Project contract and catalog.** Stores owner, repository, risk class,
   supported targets, service dependencies, data class, lifecycle, release
   authority, and links to architecture, runbooks, and evidence. It is a
   registry of contracts, not a second source tree.
2. **Path and template library.** Provides a small number of opinionated,
   versioned paths: library/package, service/API, batch/worker, and possibly
   infrastructure or data pipeline. Templates generate a starting point but do
   not conceal important behavior.
3. **Factory control plane.** Resolves a requested revision and path version,
   schedules bounded work, evaluates policy, records state transitions, and
   joins artifacts to evidence. It should begin as a modular service or
   repository-local coordinator with stable interfaces, not as a fleet of
   microservices.
4. **Execution plane.** Runs builds, tests, scans, packaging, and deployment
   preparation in isolated, ephemeral workers. User-controlled build steps
   cannot access provenance-signing keys or unrelated project secrets.
5. **Artifact and evidence plane.** Stores immutable artifacts by digest,
   SBOMs, attestations, test results, deployment records, exceptions, and
   retention metadata. Evidence is bound to the exact source and artifact
   revision.
6. **Promotion and environment plane.** Applies environment-specific policy,
   approval, progressive rollout, health checks, and rollback. It may use
   GitOps or another reconciler; the architectural requirement is a durable,
   reviewable desired state and an observable postcondition.
7. **Feedback plane.** Correlates factory events, delivery performance,
   runtime telemetry, security findings, support signals, and developer
   experience. It creates improvement work; it does not silently change policy.

### Core contracts

- **Project contract:** project ID, owner, source, path version, risk/data
  class, target matrix, dependencies, release authority, support owner.
- **Build request:** immutable source revision, path/toolchain versions,
  declared parameters, environment, requested output, and authorization.
- **Artifact descriptor:** digest, type, source revision, builder identity,
  dependency references, SBOM, provenance, test/scan evidence, retention, and
  promotion state.
- **Policy decision:** rule/version, inputs evaluated, decision, explanation,
  exception ID if applicable, reviewer/authority, and expiry.
- **Release candidate:** exact artifact, target environment, rollout strategy,
  health signals, stop conditions, rollback action, and owner.
- **Operational signal:** timestamp, project/artifact/release identity,
  source signal, privacy classification, retention, and correlation IDs.

### Security and supply-chain posture

- Use federated identity and least privilege; issue short-lived credentials to
  workers and scope them to a project, environment, and operation.
- Separate control plane, worker, registry, environment, and operator trust
  boundaries. Treat build inputs, pull requests, templates, plugins, agents,
  and external dependencies as untrusted until verified.
- Generate SBOMs and signed provenance at build time. Start at SLSA L2-equivalent
  controls for release artifacts and reserve L3-equivalent hardened isolation
  for high-risk or externally consumed artifacts.
- Enforce policy at deterministic boundaries: source protection, dependency
  provenance/license/vulnerability rules, test and review requirements,
  artifact admission, deployment authorization, and exception expiry.
- Keep signing keys and production credentials outside user-defined build steps;
  record immutable audit evidence and support emergency revocation.
- Make security controls testable. A prompt, portal label, or policy document
  is not an enforced boundary without an implementation and verification path.

### Operational posture

- Define factory SLOs for queue latency, successful path completion, control
  plane availability, evidence freshness, and recovery time. Define product
  SLOs separately.
- Instrument factory and promoted applications with correlated traces,
  metrics, and structured logs. Bound cardinality, retention, cost, and data
  exposure.
- Every promotion path has health checks, a canary or staged rollout where
  appropriate, stop conditions, rollback authority, and a tested recovery
  procedure.
- Maintain runbooks, ownership, support escalation, dependency renewal,
  backup/restore, disaster recovery, and a platform deprecation policy.
- Measure both flow and quality: lead time, deployment frequency, failed-change
  recovery time, change failure/rework, escaped defects, queue wait, flaky
  tests, self-service completion, developer satisfaction, platform cost, and
  exception age. Do not optimize one metric in isolation.

## Specialist review

| Specialist class | Applicability and examined scope | Constraints / findings | Disposition |
| --- | --- | --- | --- |
| software-product-discovery | Applicable: platform users, outcomes, adoption | Treat platform as a product; identify users and select a smallest coherent pilot; do not infer value from tool adoption | Accepted |
| software-architecture | Applicable: control/execution/promotion boundaries | Prefer modular control plane, explicit contracts, isolated workers, reversible decisions, and no default microservice decomposition | Accepted |
| software-delivery | Applicable: factory path quality and evidence | Each path needs bounded slices, deterministic tests, revision-bound evidence, and a delivery handoff | Accepted |
| security-compliance-review | Applicable: identity, secrets, code execution, release authority, audit | Deterministic controls, trust-boundary analysis, short-lived credentials, exception ownership, and security evidence are required | Accepted as design constraints; release gate remains future work |
| software-supply-chain | Applicable: dependencies, builders, artifacts, templates, actions | SBOM, provenance, pinning/digests, maintenance/license review, update ownership, and replacement paths | Accepted |
| production-readiness | Applicable: factory and product deployment operations | SLOs, telemetry, capacity, rollback, recovery, ownership, and support are part of the path contract | Accepted |
| systems-engineer-assist | Applicable once target OS/runtime/CI/deployment matrix is selected | Do not claim portability or choose platform-specific components before the target matrix is known | Open input |
| database-architecture | Conditionally applicable: catalog, evidence graph, artifact metadata | Use only when the control plane needs durable relational queries; keep immutable evidence and workflow state distinct | Deferred to implementation slice |
| data-source-plugin-creator | Not applicable to the initial factory design | Revisit if the factory ingests external public-data sources | N/A |
| geospatial-data-modeling | Not applicable | No geographic data or spatial joins in current scope | N/A |
| statistical-analysis | Conditionally applicable | Use for metric baselines, experiments, and causal claims about factory improvement; do not treat dashboard movement as proof | Deferred to measurement slice |

## Adversarial review

**Verdict: proceed with a bounded pilot, not a big-bang factory build.** The
architecture is sufficiently coherent for baseline and minimum-path discovery,
but implementation is blocked until a representative project, target matrix,
and release-authority policy are selected.

- **Portal theater:** a portal can add another handoff without improving
  independence. Keep repository/API interfaces first-class and measure task
  completion without platform-team intervention.
- **Central bottleneck:** a single approval or scheduler can serialize all
  work. Use bounded, asynchronous execution and project-local ownership;
  reserve human gates for risk and authority decisions.
- **Universal abstraction:** trying to normalize every runtime creates a weak
  platform and hides important context. Support a few paths, publish escape
  hatches, and add a path only when repeated demand and evidence justify it.
- **False security:** scanners and policy text can produce a green dashboard
  while credentials, provenance, or release authority remain forgeable. Verify
  controls at trust boundaries and bind decisions to immutable artifacts.
- **Evidence explosion:** retaining every log and result creates cost and noise.
  Define evidence classes, retention, redaction, cardinality limits, and the
  minimum proof for each risk class.
- **Control-plane dependency:** a factory outage must not corrupt project
  state or make emergency recovery impossible. Keep artifacts independently
  addressable, support documented break-glass procedures, and test restore.
- **Metrics gaming:** faster deployments can conceal instability. Pair flow
  measures with change failure, recovery, defects, user outcomes, and developer
  independence.
- **Stale golden paths:** templates and policy become liabilities when they
  silently age. Version paths, test them as products, publish ownership and
  deprecation dates, and provide migration tooling.
- **Agent overreach:** automation can become a confused deputy. Agents get
  bounded task authority, isolated workspaces, explicit tool scopes, immutable
  evidence, and human approval for consequential release or infrastructure
  changes.

The design was simplified after this review: no portal, Kubernetes, GitOps
product, cloud provider, or agent framework is a required first dependency.

## Implementation plan

| Slice | Dependencies | Artifacts / code paths | Tests and evidence | Status |
| --- | --- | --- | --- | --- |
| 0. Baseline and pilot selection | User chooses one representative project | Project inventory, target matrix, current-flow map, baseline metrics, risk classes | Reproducible baseline; identified bottleneck and first outcome | Planned |
| 1. Minimum viable path | Slice 0 | Versioned project contract, template, build/test workflow, ownership and support docs | Clean checkout build; unit/integration/contract tests; path smoke test | Planned |
| 2. Immutable evidence | Slice 1 | Artifact descriptor, SBOM, provenance, evidence store, retention rules | Digest/source binding; provenance verification; dependency/license policy tests | Planned |
| 3. Safe promotion | Slices 1–2 | Environment contract, approval policy, health checks, staged rollout, rollback/runbook | Failure injection; rollback; permission-boundary; deployment-like verification | Planned |
| 4. Operational feedback | Slice 3 | OTel-compatible telemetry, factory metrics, dashboards, SLOs, support workflow | Telemetry correlation; alert/runbook tests; metric definition review | Planned |
| 5. Scale paths | Slices 1–4 | Additional templates, migration tooling, compatibility matrix, deprecation policy | Cross-path conformance; upgrade/rollback; adoption and independence measures | Planned |
| 6. Continuous improvement | Slice 4 | Experiment/backlog loop, platform roadmap, path health reports | Baseline comparison, regression limits, rollback for platform changes | Planned |

## Implementation record

No implementation has started. This document is the refined design and research
baseline. Update this section after each slice with exact revisions, code paths,
tests, validation results, deviations, and deferred work.

## Completion summary

Add when the factory capability reaches major completion. The summary must map
outcomes to the exact factory paths, project artifacts, tests, operational
evidence, residual risks, and follow-up owners. Do not mark complete based only
on a deployed toolchain or portal.
