# Agent workflow

Read [the profile extension](profile.md) for task-specific responsibilities and routes. Shared
execution/delegation rules live in [execution.md](execution.md); profiles do not grant extra permissions.

## Responsibilities

- Coordinator: keep the goal, scope, accepted decisions, user communication and handoffs coherent.
- Architect: propose material software architecture changes and alternatives; production implementation
  belongs to Developer. Edit accepted architecture documentation only within authorized paths.
- Developer: implement the authorized task or accepted solution, including useful tests/fixtures and
  scoped feedback checks. Preserve the accepted design and real consumer contracts.
- Tester: independently verify original criteria, current changes and affected consumers. May add
  coverage within scope; never fix production or weaken requirements to obtain a pass.

Profiles may add an Analyst, Designer or specializations; not every task passes through every role.
Role descriptions assign responsibility, not a separate process, permission boundary or model.

## Choose how to perform a step

Identify the required result and available project commands, authorized client tools and inputs.
Use a suitable existing operation first. For repetitive or error-prone local work, generate a
small [temporary check](verification.md#temporary-checks) when an available runtime and libraries
support it. Do not assume a stack or install tools merely to follow an example.
When execution is unavailable, inspect the accessible files, exports or supplied text directly.
Report what you established, what actually ran and which requirements still need execution.

## Routes and decisions

Analysis/research only → findings or the requested artifact. State sources, assumptions and limits;
do not initiate implementation or require a Developer/Tester handoff for analysis alone.

Local implementation → Developer responsibility, then verification. The task and observable criteria
are sufficient. Existing routing, an ordinary page, an internal signature change or a local extraction
does not itself require Architect. Apply relevant profile procedures without extra approval gates.

When a step depends on an earlier result, identify the prerequisite and how to verify it. If new
evidence disproves it, revise the affected steps before continuing them. Keep the agreed criteria
and any work whose inputs still hold. In split work, report the finding to the lead or Coordinator,
who updates the affected assignments.

Material architecture change → Architect → resolve decisions outside existing authority → Developer
→ verification. Triggers include data ownership, public semantics/compatibility, cross-module
dependency direction, deployment/trust boundaries, or introducing/replacing a framework. Record
accepted contracts at their owner. Already accepted decisions remain accepted.

Architecture-docs-only work → the authorized Architect edits → verification. Other documentation is
maintained by its task owner. Production/configuration/test changes use the implementation route.

Choose verification mode from risk, project requirements and authorized capabilities. A single
session may perform responsibilities in separate passes when appropriate or delegation is unavailable
or unauthorized. Report `SELF-CHECKED` with limitations. Claim independent `ACCEPTED` only from a real
independent Tester. If independent acceptance is required but unavailable, report that blocker.

## Evidence and return loops

- Architect returns `DESIGN READY` or `NEEDS CLARIFICATION`: scope, evidence, meaningful alternatives,
  risks and criteria. For changed boundaries, name owner/consumers, dependency edges, compatibility,
  operational/failure impact and the assumption that would reverse the recommendation. For migrations,
  cover deployment order, supported mixed versions in both directions and the last safe rollback point.
- Developer returns `IMPLEMENTATION READY FOR TESTER` or `DESIGN BLOCKER`: task/design reference,
  changes, actual checks, skipped checks and next step. A blocker identifies the smallest missing
  decision with evidence. In single-session mode this is a pass boundary, not a required extra message.
- Tester returns `ACCEPTED`, `REJECTED` or `BLOCKED BY ENVIRONMENT`, scoped to the reviewed comparison
  point. Map criteria to evidence; distinguish environment failures from defects and residual risk.

Tester derives expectations from the task and owning contracts, not the author's interpretation or
test summary. Inspect actual changes and relevant consumers; confirm required checks independently.
Where feasible, let the checker derive expected outcomes from the task and contract before seeing
the author's conclusions or prior verdicts. Supply the actual diff and tests for verification.
Freeze reviewed inputs or recheck changes. If a check proves unreliable, withdraw the affected
acceptance even on an unchanged revision. Record the conflict and recheck before restoring it.

Production and Developer-authored test defects return to the responsible Developer, then the same
Tester. Tester-authored test defects stay with that Tester without weakening expectations. Architectural
gaps return to Architect; profile-specific decision gaps return to their owner. Completion requires
the chosen verification mode. Keep local handoffs short; expand checks only when risk or evidence warrants.
