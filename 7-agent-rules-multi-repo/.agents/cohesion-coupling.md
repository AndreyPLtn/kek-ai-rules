# Cohesion and coupling checklist

Use before creating, extracting, splitting or changing a module boundary, and when reviewing such a
change. Scale the analysis to the affected unit. Use [workflow.md](./workflow.md) for role routing,
permissions and acceptance; a local function or component change alone does not require an Architect.

## Identify the unit and dependencies

- Cohesion means a semantically complete unit. Name its responsibility, owner and real reasons to
  change. Keep the data and behavior enforcing one invariant, transaction or use case together.
- Coupling includes data, contract, runtime, build and failure dependencies. Inspect the number,
  direction and stability of relevant connections, including implicit shared mutable state.
- When a changed dependency closes a cycle, trace one complete path through the symbols used at
  each step. Distinguish type references from runtime uses and explain the effect of the cycle
  before recommending a change.
- When callers update another module's internal state or must call its operations in a fixed order,
  identify the invariant those callers maintain. Consider whether a single operation on the owning
  module could enforce it. Reading a documented public field is ordinary use of the contract.
- Prefer high cohesion and necessary, explicit coupling. Do not maximize cohesion mechanically or
  claim zero coupling. File size, import counts, directory layout and change frequency are signals,
  not verdicts or mandatory thresholds.

## Compare keeping and splitting

- Compare keeping the existing module, a simpler local change and the proposed split. Split for real
  differences in meaning, ownership, lifecycle or isolation needs, not merely to shorten files.
- For relevant boundary changes, identify added, removed or changed dependencies and the affected
  public contract's owner, consumers and compatibility obligations. Preserve the intended invariant
  and transaction; do not fragment them to satisfy a structural metric.
- Introduce an abstraction only for a stable seam with a real consumer. Shared code also needs shared
  semantics and a compatible lifecycle. Avoid artificial wrappers, pass-through factories,
  interface-per-class, shared dumping grounds and chatty APIs that only move complexity elsewhere.
- For an important, precise boundary, consider an automated check with existing tooling.
  Verify transitive paths if prohibited, distinguish production and test edges, and show the
  violating chain, its impact and a corrective action. Exercise one allowed and one forbidden case.
- Account for new contract, migration, operational and failure costs where they arise. Check
  independent build, deployment, scaling or failure isolation only where that independence is
  actually promised. Validate scaling claims against measured workloads; modularity alone does not
  establish load scalability.

Record the decision, relevant evidence and tradeoffs briefly. A small helper or component does not
need a system-wide dependency graph or a full scaling and migration report. Inspect only affected
edges; expand when the change or evidence shows a wider impact.
