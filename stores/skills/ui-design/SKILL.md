---
name: ui-design
description: Research and compare UI patterns across products, recommend an interaction, design or redesign web screens, or establish a reference before a port. Skip local corrections and verification-only requests.
---

# Research, design or reproduce a web interface

Use [comparative research](references/comparative-research.md) when asked how other products
solve a UI task, even without a design request. During design, use it only if outside evidence
could resolve a consequential open choice. For research alone, report the findings and stop.
Keep accepted choices during implementation and migration.

Before porting a screen or documenting what a working UI must preserve, use
[live reference](references/live-reference.md). For interaction or animation fidelity, use
[motion and interactions](references/motion-and-interactions.md). A reference-only request
ends with observations, acceptance criteria and gaps.

When an external `design` reference is relevant, match the file, frame or component,
state and revision. Use `document` or `issue` for accepted behavior. A static preview
does not establish keyboard, loading or failure behavior.

Follow `.agents/frontend.md`, the requested deliverable and the active role's edit ownership. Support
implementation requests through a concrete design and verification; an analysis or mockup request
does not authorize product edits. No external design tool or new dependency is required.

## Establish the design contract

Identify the user task, content, real data shape, existing visual system and source/reference fidelity.
Inspect the current screen where possible. Distinguish exact reproduction, adaptation and new design.
For existing-product work, start from its components and tokens. For a new direction, choose a coherent
approach from the product and audience evidence; label assumptions instead of inventing brand research.

Capture only consequential decisions: focal information/action, supporting hierarchy, layout, component
choices, token roles, responsive transformations, interaction/content states and verification criteria.
Use the existing task note or design owner; do not require a separate document for every screen.
Proceed under existing authorization. Compare alternatives on request or for a consequential
open choice. Ask for a decision only when such a choice exceeds delegated authority.

## Shape and implement the authorized solution

Read the relevant references, not every reference by default:

- For hierarchy, typography, grouping, surfaces and competing accents, use
  [visual hierarchy](references/visual-hierarchy.md).
- For responsive transformations, content extremes, feedback, focus and motion, use
  [responsive behavior and states](references/responsive-and-states.md).
- For any color decision, use the relevant guidance in
  [color and contrast](../design-system/references/color-and-contrast.md).
- For maps, charts, legends and status encodings, use
  [data visualization](../design-system/references/data-visualization.md).

Use `reuse-first` for shared component choices. Preserve semantic HTML and platform behavior.
Work from information grouping and reading order to typography, spacing, surfaces and color, then
refine details. This is a useful reasoning order, not a requirement to rewrite each layer separately.
Use approved assets and established icons. Decorative illustration, animation and visual novelty
must serve the requested product; do not replace useful information with ornamental content.

When existing tokens/variants cannot express a necessary state, assess the change with `design-system`
instead of accumulating local overrides. A local adjustment need not become a new shared abstraction.
Preserve consumer contracts and identify meaningful deviations from the reference or accepted direction.

## Verify the result

Use [verify-ui](../verify-ui/SKILL.md) for the affected scenario, layout, color pairs, states and
themes. Inspect the whole composition and important details: correct individual components can still
compete or produce an unreadable screen. Revise demonstrated issues without widening the assignment.

Report the implemented or proposed solution, why it supports the task, actual checks and remaining
uncertainty. Distinguish user-approved decisions, implementation evidence and design hypotheses.
Do not call a mockup a working screen or a rendered screen user-tested without that evidence.
