# Frontend policy

Use for UI work beyond a local copy, color or spacing fix. Keep shared tokens and semantic colors in scope.
Keep the receiving project's architecture and working conventions unless the task changes them.
Palette values, fonts and accent choices belong to the receiving project or an explicitly requested
design. This template specifies hierarchy, semantics and verification without fixed visual values.

## Establish sources and scope

- Find the affected screen, source owner, actual consumers, manifests and documented commands.
  Locate existing design guidance, tokens, theme providers, public UI entries and representative
  screens. No specific `docs/`, `packages/`, CSS library or component catalog is assumed to exist.
- Follow the user's task and accepted decisions. Preserve established visual language for local work;
  an authorized new design may establish a direction. Treat a reference as evidence of intent and
  identify whether exact reproduction, adaptation or exploration was requested.
- Check design claims against implementation. Code shows current behavior; an approved design may
  describe a requested change. Surface material conflicts rather than silently discarding either.
  When sources are missing, inspect conventions, state assumptions and proceed with a coherent local
  solution. Ask only about a consequential unresolved choice outside delegated authority.
- Keep product/design decisions with their existing owner. Link them from task context instead of
  maintaining competing `DESIGN.md`, token tables, component registries or feature histories.

## Preserve meaning and visual hierarchy

- Shape the interface around the user's task and information priority. The focal point may be data,
  status, search or an action. Distinguish action emphasis, semantic intent and interaction state;
  selection or focus alone does not make a control the primary action.
- Use typography, spacing, grouping, surfaces and color together. Keep secondary content readable and
  discoverable. Density, cards, whitespace, gradients and a fixed number of accents are not universal
  acceptance criteria; explain choices through the task and product constraints.
- Reuse suitable components and semantic tokens. Check the actual foreground/background pair and
  theme/state, not only the token name. Do not recolor unrelated consumers to fix one local pairing.
- Preserve the meaning of statuses and data encodings. Chart/map palettes, category identities and
  legends are data contracts; decorative brand adjustments must not silently change those meanings.
- Build keyboard, focus, labels, responsive behavior and loading/empty/error/retry states into the
  affected flow. Use WCAG 2.2 AA as a baseline where applicable unless the project sets a stronger
  target; a scoped check does not establish whole-product conformance.

## Deliver and verify

- Follow the [router](README.md) for role assignments and architectural decisions. A visual
  change alone does not require software architecture approval. Mockups, Figma, external tools and extra agents are optional
  means, not prerequisites. Do not install integrations or generate paid assets just to follow a skill.
- Use `verify-ui` for affected rendering and interaction. A local fix needs targeted evidence;
  a new screen or shared theme needs broader states and consumers. Automated checks, visual
  inspection and user research establish different things; report which actually occurred.
- Fix the source of overflow, theme drift or inaccessible states. Avoid hiding content, suppressing
  focus or weakening tests/baselines to obtain a passing result. Report environmental limits precisely.
