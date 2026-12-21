# Report a review

Use the project's priority scheme when specified. Otherwise use this order for confirmed problems.

| Priority | Apply when |
| --- | --- |
| P0 | A demonstrated failure blocks normal operation or release, or causes catastrophic harm such as widespread irreversible loss. Immediate action is needed. |
| P1 | A supported scenario has serious impact, such as a duplicate charge or a broken primary flow. Urgent correction is warranted. |
| P2 | A reproducible failure has bounded impact, such as stale results for one request order. |
| P3 | A small but concrete contract or behavior defect has limited consequences. |

Give each distinct fix a short title and the smallest useful changed location (path and line,
symbol or deletion at the base). Cite the failing consumer separately when necessary. Include
the trigger, expected and actual outcomes, evidence, impact and a focused remedy or regression
check. Link to the owning rule for a policy violation. Group symptoms with one cause and remedy.
Separate independent fixes even on the same line.

Explain material differences in impact, likelihood, test protection, recovery and confidence.
Keep optional suggestions and unresolved questions separate from priorities. Omit cosmetic
preferences unless requested. Avoid numerical confidence without calibration.

For a small change a few lines suffice. For substantial reviews add comparison points, areas
checked or excluded, material criteria and their evidence, and previous finding IDs when relevant.
Distinguish source inspection from executed checks, skips and remaining risk. State the bounds
of a clean result. A merge recommendation, if requested, is advisory.
