---
name: reuse-first
description: Check for reuse before creating, extending or extracting a component, hook or utility, or when choosing a library, SDK or custom implementation for a technical capability. Skip copy, local styling and routine domain changes.
---

# Reuse first

Identify the required behavior, constraints, owner and actual consumers. For a recommendation
alone, explain the choice and leave the project unchanged.

For a dependency decision or a new client, protocol adapter or parser, use
[dependency selection](references/dependency-selection.md). End the search when a local
option meets the requirements unless the task calls for comparing alternatives.

## Discover candidates

- Locate existing public entries, catalogs or exports. Search by behavior in the owning module
  and similar implementations. Compare source, tests and real call sites, including error
  handling, state and cleanup. For UI, also check accessibility and theming.
  If a candidate relies on a special case, check it against the current contract before copying
  it, even when other consumers or earlier reviewers accepted it.
- Check public entries and dependency boundaries. Another application's private implementation may
  inform a pattern or an authorized extraction; resemblance does not permit an illegal import.
- Check platform features and available libraries when project code is insufficient.

## Choose the owner

| Evidence | Decision |
| --- | --- |
| Existing public capability meets the contract | Reuse it |
| Real consumers need a small compatible extension | Extend it and check existing consumers |
| Multiple owners share semantics and lifecycle | Extract the cohesive part into an appropriate owner |
| Similar markup represents different rules or lifecycles | Keep domain behavior local; share only proven common behavior |
| No suitable implementation exists | Implement at the narrowest appropriate scope and explain the gap |

Keep domain state, API/cache ownership and routing with their owners; reusable UI normally receives
data and callbacks. Follow existing placement conventions rather than mandating a monorepo or FSD.
Use `.agents/cohesion-coupling.md` when a boundary changes. Creating a shared project package
requires independent consumers and a distinct responsibility. Avoid universal components with
interacting domain flags. In React projects, consult an available composition procedure
when API complexity actually calls for it; simple props remain valid.

## Complete the change

Migrate equivalent in-scope consumers and remove replaced copies when extracting. Identify remaining
consumers outside scope without silently expanding the task. Expose a narrow supported API, preserve
private styles and implementation boundaries, and update an existing catalog only if affected.

Verify the capability and affected consumers using relevant behavior, type/boundary and UI checks.
Report the selected candidate or gap, compatibility implications and actual verification. A reuse
decision normally needs a few evidence-backed sentences, not a new approval stage or design document.
