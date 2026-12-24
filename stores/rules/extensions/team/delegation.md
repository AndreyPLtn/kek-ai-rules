# Two-level implementation delegation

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

## Handoffs and verification

Include contract/version, comparison point, owned/shared paths, dependencies, lead/leaf mode,
reporting recipient and integration owner in every split handoff and durable checkpoint. Preserve
those fields through nested delegation and continuation. Helpers return `IMPLEMENTATION READY FOR
INTEGRATION` to the lead; the lead returns the combined result for verification. Tester derives
criteria from original contracts and reports the exact reviewed scope. Use
[verify-integration](../../skills/verify-integration/SKILL.md) for the joined path. A mock-only pass or
separate frontend/backend acceptance leaves the integration obligation open.
