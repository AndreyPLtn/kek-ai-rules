---
name: verify-ui
description: Verify rendered web UI and interactions after appearance or behavior changes, including local visual fixes. Scope checks to affected scenarios, states, themes and consumers; do not initiate a redesign.
---

# Verify a web interface

Derive expectations from the task, contracts and accepted design. For local copy, color or
spacing corrections, check only the affected element, state, theme and nearby composition in
a browser. Preserve data semantics. Check applicable WCAG 2.2 AA criteria or stronger project
requirements, including actual contrast for color changes. Report the scenario, evidence and gaps.
If a browser is unavailable, state what remains unverified.

For wider UI changes follow `.agents/frontend.md`. Check behavior independently of the author's
report. Return production defects to the implementation owner.

## Establish scope and environment

Identify the changed behavior and relevant consumers. Locate documented run/test commands, existing
fixtures and available browser tooling. Prefer an isolated local/test environment with deterministic
data; do not mutate live records or use paid/external services merely for UI checks. Inspection and
ephemeral interaction in an authorized test environment are distinct from production mutations.

For a new flow or shared component/theme, include representative consumers and meaningful states.
Select supported browsers and layout widths from project requirements and affected boundaries;
do not require a full Cartesian product for every edit.

## Check relevant evidence

- **Task path:** exercise the affected goal, next action, recovery and return path. Confirm no lost
  filters/input/context, silently hidden pages or misleading counts. Use realistic content volume.
- **Composition:** inspect hierarchy, density, grouping, reading order, labels, truncation and overflow
  with ordinary and relevant extreme content. Check rendered pages and overlays/portals; DOM tests
  alone cannot establish geometry or visual emphasis. Hidden overflow is not proof that content fits.
- **States:** check relevant loading, empty, partial, error/retry, success, selected, disabled,
  hover, focus and pressed states. Verify focus transitions and keyboard operation, names/semantics
  and pointer targets. Status changes need understandable feedback beyond color alone.
- **Color/theme:** inspect resolved foreground/background pairs, transparency and theme boundaries,
  including initial loading and portals when affected. Use
  [color and contrast](../design-system/references/color-and-contrast.md). Computed colors show CSS
  resolution; compositing and dynamic backgrounds may require additional inspection.
- **Adaptation:** inspect affected narrow, intermediate and wide layouts, breakpoint transitions,
  zoom/reflow, long localized values and reduced motion as relevant. Check focus is not obscured by
  sticky controls. Intentional scrolling inside a table/map differs from accidental page overflow.
- **Regression:** combine focused behavior checks and available accessibility tooling with visual
  inspection. Reuse passing checks while inputs remain unchanged. Source scanners and accessibility
  automation cover subsets of quality; do not interpret a clean report as complete usability evidence.

## Compare and report

For reference fidelity or visual regressions, compare against an appropriate reviewed baseline or
accepted design. Control viewport, browser/platform, fonts, data, time and animations as relevant.
Saving a screenshot is not an automated comparison. Do not refresh a baseline solely to hide an
unexplained difference; review intended changes and keep expectations tied to the task.

Report the checked route/scenario, relevant state, theme, width/browser, actual commands and artifacts,
findings, skipped checks and remaining risk. An issue needs a concrete expected/actual difference and
impact. Label aesthetic suggestions and untested hypotheses separately from defects.

If a browser or fixture is unavailable, perform useful source/behavior checks and state precisely
which rendering or interaction remains unverified. Follow the project's acceptance requirement;
do not claim visual validation or independent acceptance from a self-review.

Practice sources: [visual comparisons](https://playwright.dev/docs/test-snapshots) and
[accessibility testing limits](https://playwright.dev/docs/accessibility-testing). Use the project's
available equivalent tools; these links do not require a Playwright installation.
