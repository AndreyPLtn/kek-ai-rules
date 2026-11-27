# Responsive behavior and interface states

Use for new or changed layouts and flows. Select relevant cases; this is not a mandatory matrix for
every local edit. Preserve the user's task when available space or input method changes.

## Adapt structure, not only size

Identify what stays visible, wraps, stacks, moves into a panel or scrolls. Keep access to essential
data/actions and preserve meaningful reading/focus order. CSS reordering must not create a confusing
keyboard sequence. Do not simply shrink text or hide required columns to fit a screenshot.

Check the content-driven transition as well as named device widths. Long labels, identifiers,
translated text and missing fields can break a layout between nominal breakpoints. Test zoom/reflow
where relevant. Tables and maps may need two-dimensional navigation; contain that intentionally
instead of allowing unrelated page-wide overflow.

Account for available height, virtual keyboards, fixed controls and safe areas when affected. Sticky
actions must not cover content or focused elements. Portals, menus, dialogs and tooltips need correct
positioning, layering and theme inheritance; fixing stacking with arbitrary global z-index values
can break other overlays.

## Model meaningful states

| State | Decision to make |
| --- | --- |
| Initial/loading | What can be used now, what is pending, and what feedback avoids a misleading empty screen? |
| Empty | Is this a new account, no matching result, missing permission or genuinely absent data? |
| Error/retry | What failed, what still works, and what can the user do next without losing input? |
| Partial/stale | Which data is available, incomplete or from a previous load, and how is this communicated? |
| Success | What changed and what is the next useful step? |
| Disabled | Is the reason discoverable and is an available recovery action clear? |
| Selected/expanded | Is context understandable without confusing it with action priority or keyboard focus? |
| Hover/focus/pressed | Is feedback visible and consistent for pointer and keyboard users? |

Avoid success/error feedback that exists only as a transient colored toast when the user must inspect
or recover from it later. Keep local persistent problems with their owner; use existing notification
conventions for transient feedback. Do not add duplicate notification containers or state owners.

## Inputs and interactions

Use native semantics and platform behavior where possible. Names and instructions must remain
available without hover. Keyboard support on native buttons/links normally comes from the platform;
do not add duplicate handlers mechanically. Composite widgets may need a deliberate keyboard model.

Preserve focus through steps, validation, dialogs, deletion and return navigation. Keep focus visible,
and return it to a meaningful surviving control. Provide alternatives to essential gesture/drag-only
actions where applicable. Target size and spacing should support the input methods; WCAG 2.2 AA's
24-by-24 CSS pixel criterion has exceptions and is not a universal 44-pixel minimum.

Motion should explain a transition or provide feedback without blocking input. Respect reduced motion;
do not add autoplay, layout shifts or repeated animation merely to make the interface feel polished.
Check relevant initial and reduced-motion states with the available browser tooling.

References: [reflow and two-dimensional exceptions](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html),
[target size and spacing](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html),
[focus not obscured](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html).
