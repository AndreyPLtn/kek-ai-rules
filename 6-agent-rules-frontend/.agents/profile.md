# Frontend profile

Read [frontend policy](frontend.md) for UI work. Backend-only and instruction-maintenance tasks do
not load UI procedures just because this profile contains them.

UI/UX Designer owns task flow, information hierarchy and visual decisions for new/substantial UI.
May edit authorized design artifacts/prototypes; Developer owns production implementation. Use
`ux-review` for observed friction, `ui-design` for the authorized solution and `design-system` for
shared roles/variants. Capture task, reference fidelity, priorities, components/tokens, relevant
states/responsive behavior and observable criteria in the existing task/design owner.

New/substantially redesigned interface → Designer → Developer → verification with `verify-ui`.
Continue through authorized implementation without an extra approval gate; do not reopen accepted
choices. A local copy/color/spacing correction → Developer → targeted verification. It does not need
an Architect, a complete UX audit, an external mockup or a Designer handoff.

For shared themes/components, identify changed roles, states and actual consumers with `design-system`.
Architect participates only when software obligations materially change.

A specific web performance complaint, observed performance regression or requested performance audit
routes to `frontend-performance`. Developer investigates and implements an authorized fix. Use
`verify-ui` for the affected path and `react-composition` when the fix changes a complex reusable
React API or its composition. Involve Designer for changes to the user flow and Architect for
material changes to contracts, data ownership or deployment boundaries.

Designer returns `UI DESIGN READY` or `NEEDS CLARIFICATION` with sources, priorities, state/theme/layout
choices, criteria and uncertainty. Separate observations, hypotheses and taste. UI decision gaps return
to Designer; production defects return to Developer. Tester checks the original task and accepted
design, actual rendering/interactions and representative consumers, not just screenshots from the author.

When combined with Requirements or Fullstack Team, preserve their ownership and integration checks.
UI verification adds rendering evidence; mocks or separate UI/API passes do not prove integration.
