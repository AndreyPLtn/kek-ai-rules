---
name: ux-review
description: Audit an existing interface or proposed flow for task completion, information structure, navigation and data density. Use for usability complaints and substantial flow changes, not an isolated cosmetic correction.
---

# Review the user experience

Follow `.agents/frontend.md` and the requested mode. An audit returns findings; an authorized redesign
can continue into `ui-design` and implementation. Do not invent personas, user research or permission.

## Establish the task and evidence

Inspect the affected route, owning components, relevant data contracts and analogous product patterns.
Use the running interface when available: screenshots and source cannot establish interaction quality.
Identify the user goal, likely data volume and information needed for a decision. Infer reasonable
context from available evidence and label assumptions; ask only about consequential unresolved choices.

Describe friction as a concrete attempted task, obstruction and consequence. Separate observed defects,
design hypotheses and aesthetic preferences. Prioritize blocked actions, hidden results, misleading
states and lost context. A dense professional interface can work well; whitespace is not a goal itself.

## Assess the relevant flow

- Identify the focal information or action. Search/results, a critical status or a comparison may
  matter more than a prominent creation button. Keep secondary information readable and reachable.
- Choose tables, lists, cards, panels or pages by comparison needs, content variation, scale and
  existing navigation. No layout is mandatory. Avoid repeated labels or oversized cards that hinder
  scanning just as carefully as excessively wide rows.
- Trace entry, selection, detail, back navigation and recovery. Preserve relevant search, filters,
  sorting, pagination, unsaved input and focus. Put shareable navigation state in the project's
  established owner; transient UI state does not all belong in the URL.
- Check collection contracts: no silent first-page truncation, misleading counts or loading a whole
  dataset merely to claim completeness. With a page limit, verify access beyond that limit.
- Check ordinary content and relevant extremes: long names, identifiers, empty or missing values,
  partial results and realistic collection size. Important values must remain accessible beyond a
  hover-only tooltip. A failed section should not invalidate successful content unnecessarily.
- Inspect feedback, error/retry, labels, keyboard/focus and narrow-screen behavior along the journey.
  Refer visual solution decisions to [ui-design](../ui-design/SKILL.md), not arbitrary styling rules.

## Conclude or continue within scope

Report prioritized findings with the attempted task, observed evidence, impact, location and a suitable
improvement. Treat untested layout alternatives as hypotheses. Compare a small number of alternatives
only when the choice materially changes usability; a textual sketch may be enough. Preserve accepted
direction without another approval stage.

For an implementation task, turn findings into observable criteria, then continue through design,
implementation and [verify-ui](../verify-ui/SKILL.md). Recheck the task path with realistic data.
State actual verification and uncertainty. A self-review is not user research, and unavailable browser
verification must not be presented as a validated experience.
