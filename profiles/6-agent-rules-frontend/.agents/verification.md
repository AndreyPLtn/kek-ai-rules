# Choose meaningful verification

Derive expected behavior from the task, accepted contracts and independently worked examples.
Use the project's check for the affected path when available. Confirm what it exercises.
Check the narrowest boundary that exposes the regression, including consequential failure or
recovery cases. A passing job or a previous approval cannot change the requirement.

- For fixes, check the original failure, equivalent paths and legitimate behavior. Where practical,
  show the regression check catches the old defect without disturbing user work.
- Check real consumers after public changes. Separate mocks and unit passes cannot establish
  integration. Use browser evidence for layout and focus. Distinguish static from runtime results.
- With fast deterministic feedback, consider testing the failure before implementing a fix.
- Check filters and runner summaries. Empty or skipped selections give no behavioral evidence.
  Check the selection and never silently broaden it to the full suite. Review assertions,
  fixtures and snapshots against the contract. Reuse valid checks while inputs and supporting
  evidence remain current.
- For refactoring or unused code audits and removals, use [preservation checks](verification/cleanup.md).

When a check fails, distinguish a defect from a disputed expectation or missing prerequisite.
If authorized to fix the defect, correct its cause and rerun the failing and affected cases.
For read-only work or a defect outside your assignment, report the evidence and affected owner.
Follow the [retry limits](execution.md) and continue independent checks.

Report exact commands, results, skipped checks and material gaps against the original criteria.
Separate verified fixes from persisting defects and inconclusive results.

## Measure optimizations

Identify the workload, metric, agreed target if any and behavior to preserve. Never invent
a threshold. Measure a baseline before changing the implementation. Use evidence from the
affected path to identify the bottleneck and test a specific hypothesis.

Compare the same workload and measurement method under comparable conditions, including
cache state. Repeat variable measurements and report the spread. Recheck correctness and
material trade-offs such as memory use. Separate improvement from meeting the target.
If the difference is within normal variation, conditions differ materially or measurements
are unavailable, report the uncertainty and the missing check. A faster wrong result fails.

## Temporary checks

Use a documented project check when it covers the task. For a temporary script, state the
inputs and expected result from the contract first. Keep it local, within existing permissions,
inline or in authorized scratch space outside tracked files. Treat inputs as data. Use existing
parsers and readers. Do not recreate authentication, external writes or job dispatch.
Check a known good case and a counterexample independently, then confirm the intended inputs
were processed. Clean up your temporary files. Report the method, coverage and gaps. A manual
calculation or substitute script cannot establish that a required project command ran.

## When a check conflicts with the contract

Use the [conflict procedure](verification/conflicts.md) before changing an expectation or
relying on a disputed result. Withhold acceptance for unresolved conflicts.
