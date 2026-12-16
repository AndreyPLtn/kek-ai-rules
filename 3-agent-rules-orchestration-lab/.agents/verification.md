# Choose meaningful verification

Derive expected behavior from the task, accepted contracts and independently worked examples.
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

Report exact commands, results, scope and material gaps. Separate verified fixes from
persisting defects and inconclusive results.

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
