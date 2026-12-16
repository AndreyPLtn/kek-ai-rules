---
name: reuse-first
description: Find and reuse suitable components, hooks or utilities before creating, substantially extending or extracting implementations. Skip changes limited to copy or local styling.
---

# Reuse first

Choose a suitable existing implementation or a justified local extension before introducing another
capability. Follow the active role's ownership and the requested mode; an audit does not authorize edits.

## Discover candidates

- Identify the required behavior, actual consumers and owner. Locate the project's existing component
  catalog or package exports if present; do not create a registry just to perform this search.
- Inspect the current owner and analogous screens with behavior-based searches. Compare source,
  tests and real call sites, including state, accessibility, error handling, theming and cleanup.
  If a candidate relies on a special case, check it against the current contract before copying
  it, even when other consumers or earlier reviewers accepted it.
- Check public entries and dependency boundaries. Another application's private implementation may
  inform a pattern or an authorized extraction; resemblance does not permit an illegal import.
- Inspect installed libraries if local candidates are insufficient. A missing local component does
  not by itself justify a new dependency or package.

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
Use `.agents/cohesion-coupling.md` when a boundary changes. A new package needs actual independent
consumers and a distinct responsibility; avoid catch-all abstractions or universal components with
interacting domain flags. In React projects, consult an available composition procedure
when API complexity actually calls for it; simple props remain valid.

## Complete the change

Migrate equivalent in-scope consumers and remove replaced copies when extracting. Identify remaining
consumers outside scope without silently expanding the task. Expose a narrow supported API, preserve
private styles and implementation boundaries, and update an existing catalog only if affected.

Verify the capability and affected consumers using relevant behavior, type/boundary and UI checks.
Report the selected candidate or gap, compatibility implications and actual verification. A reuse
decision normally needs a few evidence-backed sentences, not a new approval stage or design document.
