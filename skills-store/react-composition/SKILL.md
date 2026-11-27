---
name: react-composition
description: Design or refactor reusable React component APIs when interacting modes, compound behavior or shared state make composition consequential. Skip simple prop-based components and non-React projects.
---

# Compose React components

Use after discovering existing owners and candidates with `reuse-first`. Preserve the project's React
version, public contracts, state ownership and server/client boundaries. This is authored guidance,
not a vendored rule set or a mandate to migrate working code to newer APIs.

## Identify the actual complexity

- Inspect real call sites and supported combinations. Ordinary boolean values such as `disabled`
  are valid; interacting flags that represent mutually exclusive modes may need an explicit variant
  or separate compositions. Derive the API from actual uses, not every imaginable future mode.
- Keep simple props and callbacks where sufficient. Use children or named slots for genuine structural
  variation. Compound components/context help coordinated parts, but add indirection and may make
  standalone reuse harder. Compare a simpler local component before adopting them.
- Keep one owner for each state. Distinguish a controlled value from its default; do not mirror a prop
  into mutable state without a synchronization contract. Lift shared state only as far as necessary.
- Separate domain orchestration from reusable presentation. Context is not a reason to move API,
  cache, permissions or navigation into a generic UI primitive. Define narrow shared interfaces only
  when consumers need that seam.

## Preserve behavior and compatibility

Keep semantic elements, native props, refs, event ordering, focus, accessible names and theme behavior
when restructuring. Composition must not break form submission, portal behavior or keyboard support.
Check consumers, exported types and resource lifetimes; type success alone cannot prove interaction.

Check installed React and library types before using version-specific APIs. React 19 supports `ref`
as a prop for function components; existing `forwardRef` use is not automatically a defect.
`useContext` remains supported; `use(context)` is an available alternative with different call rules,
not a mandatory replacement. Do not add a version migration to an unrelated component task.

Verify representative existing and new compositions and affected interaction states. Report the
reason for the API choice, migrated consumers and compatibility limits. Consult current official
documentation when version-specific behavior matters:

- [React useContext](https://react.dev/reference/react/useContext).
- [React use](https://react.dev/reference/react/use).
- [React forwardRef and ref as a prop](https://react.dev/reference/react/forwardRef).
