# Frontend profile

Read [frontend policy](frontend.md) beyond local copy, color or spacing fixes. Skip UI procedures
for backend-only and instruction-maintenance tasks.

UI/UX Designer owns task flow, information hierarchy and visual decisions for new/substantial UI.
May edit authorized design artifacts/prototypes; Developer owns production implementation. Use
`ux-review` for observed friction, `ui-design` for cross-product UI research and design, and
`design-system` for patterns within the project and shared roles or variants.
Capture task, reference fidelity, priorities, components/tokens, relevant
states/responsive behavior and observable criteria in the existing task/design owner.

New/substantially redesigned interface → Designer → Developer → verification with `verify-ui`.
Continue through authorized implementation without an extra approval gate; do not reopen accepted
choices. A local copy/color/spacing correction → Developer → targeted verification. It does not need
an Architect, a complete UX audit, an external mockup or a Designer handoff.

For a port that preserves an accepted interface, use `ui-design` to establish the reference
before changing the screen. Developer retains the accepted choices. Use `verify-ui` to compare
the result. Start there directly when asked only to check a completed port.

For shared themes/components, identify changed roles, states and actual consumers with `design-system`.
Architect participates only when software obligations materially change.

A specific web performance complaint, observed performance regression or requested performance audit
routes to `frontend-performance`. Developer investigates and implements an authorized fix. Use
`verify-ui` for the affected path and `react-composition` when the fix changes a complex reusable
React API or its composition. Involve Designer for changes to the user flow and Architect for
material changes to contracts, data ownership or deployment boundaries.

Designer reports sources, priorities, state/theme/layout choices, criteria and uncertainty.
Use `UI DESIGN READY` or `NEEDS CLARIFICATION` for formal handoffs. Separate observations,
hypotheses and taste. Return UI decisions to Designer and production defects to Developer.
Tester checks the original task and accepted design against actual rendering, interactions
and representative consumers. The author's screenshots alone are insufficient.

When combined with Requirements or Fullstack Team, preserve their ownership and integration checks.
UI verification adds rendering evidence; mocks or separate UI/API passes do not prove integration.
