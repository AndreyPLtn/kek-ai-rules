# Contract and ownership before parallel work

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
