# Find shared rules in an existing interface

Use for an inventory of existing design patterns or a migration that needs a map of current
implementations. Scope the sample to the requested component families, screens and consumers.
Skip this survey for a local styling fix.

1. Pick representative consumers and a contrasting case. Include relevant themes, interaction
   states and layout widths. Identify their tasks, components and sources of styles.
2. Group recurring typography, spacing, colors, feedback and responsive behavior by purpose.
   Trace each candidate from its rendered values through overrides and variants to a shared
   definition when available. Check which values are inherited, computed or generated.
3. Test the proposed grouping against the contrasting case. Two identical values can serve
   independent roles. A role can also resolve differently across themes. Separate intentional
   variants, local exceptions, confirmed drift and patterns with insufficient evidence.
4. Report each consequential pattern with its consumers, owner or unknown source, examples,
   exceptions and proposed mapping. Prefer an existing token or variant where its meaning fits.
   Mark screenshot-only groupings as hypotheses until the implementation can be checked.

In a synthetic example, the gap between cards matches a table cell's padding on wide screens.
In compact mode only the padding changes. Check the density setting and both consumers before
proposing a common spacing rule. Preserve the two roles when they must vary independently.

For an inventory, stop at the findings. For an authorized migration, identify affected consumers,
keep unrelated exceptions intact and [verify](../../verify-ui/SKILL.md) representative uses
including the contrasting case. Keep decisions with the project's existing design owner.
