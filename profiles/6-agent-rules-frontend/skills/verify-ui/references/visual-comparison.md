# Compare a screen with a reviewed reference

Use for a port, a requested visual match or a suspected visual regression. Limit comparisons to
the requested scope. If there is no suitable baseline, report the inspection and its limits.
Saving a screenshot alone does not establish a regression test.

## Make the views comparable

1. Match the route, state, data, theme, fonts, browser and platform, viewport, pixel ratio,
   zoom, scroll position and time where they matter. Check loading and overlays. Record any
   differences in conditions that limit the comparison.
2. Compare settled views. Stabilize changing content consistently on both sides. Inspect motion
   separately. Exercise affected layout boundaries, including intermediate widths. Distinguish
   a resized viewport, emulation and a tested device.
3. Check the overall composition and page dimensions. For long screens, compare corresponding
   regions side by side or with the project's image comparison tool. Keep their positions relative
   to the page visible so cropping cannot hide displaced or missing content.

## Explain and recheck differences

- Find the earliest meaningful divergence in layout order. If several regions move by the same
  amount, inspect the preceding container's size, wrapping, font metrics and spacing first.
  Confirm the cause with layout or source evidence. Avoid compensating offsets downstream.
- Separate approved changes, rendering variability and defects. Pixel counts help locate changes.
  Check their effect on the task even when the changed area is small. Never mask a failing region
  or replace a baseline just to clear an unexplained difference.
- For an authorized fix, address the confirmed cause, repeat the same comparison and check affected
  neighbors. Continue while actionable differences remain. In review mode, report findings only.
- Replay the recorded [interactions](../../ui-design/references/motion-and-interactions.md) with
  motion enabled and the relevant user preferences. Verify focus, selection and recovery even
  when the settled images match.

Report the reference and build, checked conditions, comparison method, locations, expected and
actual outcomes, impact, recheck results and remaining gaps. Link approved evidence where available.
Distinguish manual inspection, automated comparison and interaction checks.
