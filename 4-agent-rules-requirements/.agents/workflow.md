# Agent workflow

Work directly unless the task needs a specific responsibility. Roles confer no extra permissions.
Use the [router](README.md) for specialization. Follow [execution](execution.md) for delegation,
external effects, retries and cancellation.

## Choose how to perform a step

Use project commands when they establish the required behavior. Batch independent checks when
useful. For repetitive or error-prone work, use a [temporary check](verification.md#temporary-checks)
in an available runtime. Avoid installing tools just to follow an example. With only files or
text available, separate inspection findings from unrun checks.

## Routes and decisions

- Research ends with sourced findings or the requested artifact. Local implementation includes
  verification. Internal signatures, local extraction and existing routing alone need no Architect.
- For material architectural decisions, the Architect compares alternatives, names owners,
  consumers, changed dependencies, failure risks, criteria and what would reverse the choice.
  For migrations check deployment order, supported mixed versions both ways and rollback limits.
  Record accepted contracts at their owner. Resolve only decisions outside existing authority.
- The Architect may edit authorized, accepted architecture documentation. The Developer owns
  production, configuration, implementation tests and fixtures. Other documentation stays with
  the task owner. Revise dependent steps when evidence changes.
- Choose verification by risk and project requirements. One session may implement and check
  separately. Identify self-checks as such. Use `SELF-CHECKED` for a formal status.

## Delegation and independent acceptance

The Coordinator retains scope, user communication and assignment changes. Establish prerequisites
and verification points for dependent work. Use these statuses for actual handoffs or when required.

- Architect — `DESIGN READY` or `NEEDS CLARIFICATION`, with the decision and supporting evidence.
- Developer — `IMPLEMENTATION READY FOR TESTER` or `DESIGN BLOCKER`, with task, changes, checks,
  gaps and the smallest missing decision.
- Independent Tester — `ACCEPTED`, `REJECTED` or `BLOCKED BY ENVIRONMENT` for a fixed comparison
  point. Derive criteria from the original task and contract before seeing prior conclusions
  where feasible. Inspect the diff, tests and consumers. Independently confirm required checks.
  Map criteria to evidence and distinguish defects from environment gaps. Recheck changed inputs
  or withdrawn evidence before restoring acceptance.

Testers may add scoped coverage but never fix production or weaken expectations. Return defects
to the responsible author and recheck fixes, preferably with the same Tester. Return unresolved
design or domain decisions to their owner.
