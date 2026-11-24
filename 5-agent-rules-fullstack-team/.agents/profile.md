# Fullstack team profile

These extensions refine the shared workflow only for authorized work that benefits from splitting.

## Specializations


Use only the specializations needed by the task. These refine Developer or Tester responsibilities;
they do not prescribe a stack, repository layout, commands, transport or separate deployments.

- `developer-frontend`: implement assigned user-facing behavior and client integration against the
  agreed contract, including relevant UI states and accessibility requirements.
- `developer-backend`: implement assigned server behavior against the agreed contract, including
  relevant validation, authorization, data invariants and failure handling.
- `tester-frontend`: independently verify assigned user-facing behavior, relevant UI states,
  accessibility requirements and client contract handling.
- `tester-backend`: independently verify assigned server contracts, relevant validation,
  authorization, data invariants and failure behavior.

Each specialist reads the owning source and documentation, uses the project's actual tools, and
follows the base role's edit limits and return loop. Testing specialists may add coverage only in
assigned paths; they do not fix production. Frontend/backend names do not imply physical directories.
Keep `developer` and `tester` available for other domains, small tasks and integration work.

## Two-level implementation delegation

The Coordinator is level 0. For work that benefits from splitting, assign one level-1 `developer`
as implementation lead. Explicitly authorize that lead to delegate bounded implementation tasks to
level-2 helpers: `developer-frontend`, `developer-backend`, or another instance of `developer`.
The lead may implement a disjoint part itself, but remains accountable for integration and the
combined implementation report. A Developer without an explicit lead assignment is a leaf worker.

Level-2 helpers must not spawn further agents. Only a level-1 generic Developer may receive lead
mode; other delegates are leaves. This is a workflow restriction, not a runtime depth setting.
Pass the level, lead/leaf mode, reporting recipient and remaining concurrency
allowance in every handoff; a role name alone does not establish them.

The Coordinator assigns independent `tester-frontend` and `tester-backend` agents directly when
useful. They report findings to the Coordinator, which routes defects to the implementation lead
and responsible author. Developer review is implementation feedback, not independent acceptance.
Assign one Tester, specialized or general, to verify the combined integration scenario before final
acceptance. Scope-specific `ACCEPTED` results do not establish that the integrated result works.
If a required integration check is unavailable, report the blocker instead of full acceptance.

If the client cannot support nested delegation, the lead returns the proposed split and the
Coordinator launches the same workers directly. Preserve ownership, reporting and verification
responsibilities. If slots or tools are insufficient, use bounded sequential waves or the permitted
self-check mode. Do not start separate CLI sessions to bypass client limits or claim unused topology.

### Contract and ownership before parallel work

- Locate the existing contract or record the agreed one in its owning project source/documentation.
  Reference its version or comparison point in handoffs; do not create a second contract in agent
  instructions. Agree relevant operations, data shapes, errors, validation, authorization and examples;
  include compatibility, ordering or other semantics only when the task requires them.
- Resolve material open decisions through the architectural route. The implementation lead can
  settle routine details within existing authority. Do not request approval again for accepted work.
- Assign disjoint edit paths and name a single owner for shared schemas, generated artifacts,
  dependencies, lockfiles, configuration and fixtures. Coordinate dependent code generation with that
  owner. Use isolated worktrees only when useful and available; assign responsibility for merging.
- Give each worker observable criteria and the source of truth. Frontend may use contract-derived
  fixtures while backend is unfinished; fixtures and mocks are not evidence of live integration.
- A worker needing a shared-file or contract change reports it to the lead before making an
  unassigned edit. The lead assesses affected consumers, coordinates the change and notifies workers
  and Testers. Recheck results invalidated by the changed contract.

### Verification and concurrency

The lead inspects each worker's actual changes and checks the combined implementation, not only
worker summaries. The Coordinator can start each specialist Tester as soon as that portion has a
stable comparison point. Freeze that portion during verification or report intervening edits and
recheck affected results. Name an owner for cross-boundary checks and any remaining integration gap.
Concurrent checks that mutate data or use servers need separate resources or a coordinated schedule.

Budget open agent threads across the entire tree, including waiting leads and independent Testers.
Read the effective client settings; Codex configuration lives in `.codex/config.toml`, and client or
managed limits may further restrict it. For example, one lead, two implementation helpers and two
Testers occupy five spawned threads; Codex excludes the Coordinator. This is a capacity example,
not a required roster. Use waves when capacity is exhausted; release completed threads
where supported after retaining evidence needed for follow-up. Do not create more agents merely to
fill the configured capacity. Adapt the limit to the project's workload and cost constraints.


## Handoffs and verification

Include contract/version, comparison point, owned/shared paths, dependencies, lead/leaf mode,
reporting recipient and integration owner in every split handoff and durable checkpoint. Preserve
those fields through nested delegation and continuation. Helpers return `IMPLEMENTATION READY FOR
INTEGRATION` to the lead; the lead returns the combined result for verification. Tester derives
criteria from original contracts and reports the exact reviewed scope. Use
[verify-integration](../skills/verify-integration/SKILL.md) for the joined path. A mock-only pass or
separate frontend/backend acceptance leaves the integration obligation open.
