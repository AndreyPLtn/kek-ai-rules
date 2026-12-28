---
name: design-system
description: Identify shared design patterns across the project's screens or evolve tokens, themes and component variants across consumers. Skip local styling that does not change the system.
---

# Evolve a design system

Follow `.agents/frontend.md` and the active role's edit ownership. Begin with existing sources and
actual needs. This skill does not mandate a new component library, token generator or documentation app.

## Find the canonical owners

When asked to infer shared rules from existing screens or map inconsistent implementations before
migration, use [existing UI analysis](references/existing-ui-analysis.md). For analysis only,
report the evidence, exceptions and candidates without changing components or tokens.

Inspect design guidance, token definitions, theme providers, resets/global styles, component APIs,
assets and public consumers as relevant. Discover the project's ownership and generation conventions;
no specific directory layout, styling library or theme count is assumed. Values belong in their
canonical source; usage and rationale belong in the owning explanation.

Map existing layers rather than flattening them: primitive values may feed semantic roles and component
tokens. CSS, a component library and design files may expose different projections; identify which
source owns each decision and how projections stay aligned. Do not add a build pipeline without need.

## Define the smallest coherent contract

- Name each changed role, its legitimate contexts and consumers. Preserve meaning across supported
  themes, not necessarily identical values. Distinguish action emphasis, semantic intent and state.
  A brand accent, action text, filled control and focus indicator may need different color pairings.
- Use [color and contrast](references/color-and-contrast.md) for color changes and
  [data visualization](references/data-visualization.md) for data encodings. Do not recolor a chart or
  map legend as a side effect of a decorative theme update.
- For variants, define relevant size/density, interaction states, content limits, accessibility and
  composition behavior from real consumers. Simple props are valid; avoid speculative variant matrices.
- Check typography, spacing, elevation and layering contracts when affected. Keep documentation and
  generated outputs linked to their producer. A token catalog is not a substitute for usable components.
- Compare extending an existing role/variant, a local fix and a shared addition. Avoid duplicate
  semantic tokens for the same meaning and avoid one generic token forced into incompatible contexts.
  A new token alone does not require an Architect; use the workflow for actual boundary changes.

## Migrate and verify

Identify affected public consumers, projections and overrides. Update authorized consumers together;
remove replaced values/overrides where in scope. Name remaining consumers outside scope rather than
silently changing every screen. Do not conceal system drift with increasingly specific CSS or global
`!important` overrides. Document a necessary scoped vendor override at its owner.

For a new shared component, verify that a consumer can find and import it from its public entry.
Update the existing catalog and runnable examples where the project uses them. Exercise a
representative example with supported themes and keyboard interaction where relevant.

Use [verify-ui](../verify-ui/SKILL.md) on representative affected components, themes, states, portals
and compositions. Add focused regression checks for durable shared contracts using existing tooling.
Check type/API compatibility where relevant; a token-name assertion alone cannot establish readability.

Report roles and variants changed, compatibility/migration effects, consumer coverage, actual checks
and unresolved risk. Update the existing design-system usage explanation with `maintain-docs` when
semantics change; do not create a competing registry.
