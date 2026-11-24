# Color roles, fidelity and contrast

Use the relevant portion for a local color change; use the whole contract for a palette/theme update.
Distinguish intended values, semantic roles and the final rendered appearance.

## Trace the actual pair

Locate canonical values and their theme/component projections. Inspect resolved foreground, nearest
effective background, ancestor opacity, overlays, gradients, images, filters and state overrides.
An identical token name does not prove an identical rendered color or adequate contrast.

A brand accent, link text, filled action, selected surface, border and focus cue have different uses.
Allow separate semantic values when the pairings require them. Do not darken a global accent to fix
one text element without checking other consumers. Keep secondary text readable; semantic names must
describe meaning rather than merely duplicate a hex value.

In light/dark or other supported themes, preserve roles and category meaning while choosing values
for each surface. Verify shared library settings, application CSS, native controls and portals remain
aligned. If initial rendering or error screens are affected, check their theme too; a correctly themed
steady state does not prove the absence of a flash or mixed-theme overlay.

## Check the applicable requirements

Use WCAG 2.2 AA as the default baseline where applicable unless project requirements are stronger:

- Ordinary text needs at least 4.5:1 contrast. Large text uses 3:1; WCAG's large-text definition is
  at least 18pt, or at least 14pt bold. Do not use a large-text exception for small button labels.
- Visual information necessary to identify controls/states and understand graphics generally needs
  3:1 against adjacent colors under the non-text criterion. This does not require every decorative
  border to meet 3:1. Inactive controls and other specified exceptions need appropriate interpretation.
- Color must not be the only cue for an action, error, status or distinction. Use suitable text,
  shape, iconography, pattern or another perceivable cue. A screen-reader label alone does not help
  a sighted user who cannot distinguish two colors.

For opaque sRGB pairs, linearize each normalized channel `c`: use `c / 12.92` at `c <= 0.04045`,
otherwise `((c + 0.055) / 1.055) ** 2.4`. Relative luminance is
`0.2126 * R + 0.7152 * G + 0.0722 * B`; contrast is `(lighter + 0.05) / (darker + 0.05)`.
Do not round a failing result into a pass. Composite transparency over the effective background
before evaluating; complex images, gradients and color spaces require appropriate rendered analysis.

Evaluate the project's actual text/background pair and the applicable text size. A failing pairing
does not invalidate the color for every other use. Choose any adjustment within the project's
semantic tokens and affected scope; this template prescribes no palette or replacement values.

## Preserve reference fidelity

For exact reproduction, obtain intended source values and identify color space and compositing.
CSS hex values are sRGB; Display P3 reference values cannot be equated to sRGB hex without proper
conversion. Sampling an antialiased screenshot edge is not a reliable source color.

Compare resolved styles and rendered output in a controlled environment. Diagnose cascades, inherited
opacity or profile conversion before adjusting values by eye. Application-level fidelity cannot
guarantee identical physical appearance across every display. State the tested environment and any
intentional deviation required by accessibility or accepted design changes.

Sources: [text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html),
[non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html),
[use of color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html),
[CSS color spaces](https://www.w3.org/TR/css-color-4/),
[role-based themes](https://www.carbondesignsystem.com/building-blocks/foundations/color/overview).
