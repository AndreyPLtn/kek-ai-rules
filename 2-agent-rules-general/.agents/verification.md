# Choose meaningful verification

Use when deciding checks for a nontrivial change or when existing tests do not establish the requested
result. A project may have stronger requirements. Discover commands and fixtures rather than guessing.

- Derive expected behavior from the task, accepted contracts and independently worked examples.
  Test public behavior at a useful boundary, including consequential failure/recovery cases.
  A passing job, previous approval or peer example cannot change the requirement.
- Choose the narrowest check that can actually detect the regression. Unit tests suit isolated logic;
  integration checks suit interacting owners; browser checks establish rendering/focus behavior that
  a DOM emulator cannot. Type/lint/build checks answer different questions from behavior tests.
- Confirm the intended cases actually ran. A successful exit with no selected tests or all cases
  skipped gives no behavioral evidence. Check the filter and runner summary. Do not silently
  broaden an empty selection to the entire suite. Revisit passing assertions and fixtures when
  behavior changes.
- TDD is useful for logic with fast deterministic feedback: observe a relevant failure, make the
  smallest correct change, then refactor while preserving behavior. It is not a required interview
  or a mandate to write tests for every text/style edit. Reuse already accepted testing boundaries.
- Avoid tautological expectations, snapshots refreshed without review and mocks that hide the very
  interaction under test. Confirm a new regression check can distinguish the original bad behavior
  when practical; do not damage user work to recreate an old defect.
- Check real affected consumers after public/shared changes. Mocks and separate unit passes do not
  establish integration; record what a fixture covers and what remains untested.
- For a claimed fix, identify the original case, relevant equivalent paths and legitimate behavior
  that must remain intact. Distinguish a verified correction, a persisting defect and insufficient
  evidence. Report the scope of static conclusions separately from observed runtime results.
- When refactoring, identify the behavior to preserve before simplifying the code. If a feature
  or fix came first, compare against the state immediately before the refactor and the accepted
  contract. Check relevant outputs, errors, validation, authorization, transaction boundaries
  and the order of external effects. Keep intentional behavior changes distinguishable.
- When removing apparently unused code, files or dependencies, treat search and analyzer results as
  candidates. Check public entry points and indirect uses through configuration, framework conventions,
  scripts or dynamic loading. Keep uncertain candidates and explain what evidence is missing.
- Run a check that exercises the affected entry point before removing confirmed candidates. Repeat
  the same check after each small group of removals. If a group introduces a regression, isolate and
  revert your failing edit while preserving unrelated work. When installed packages could mask a
  missing dependency, verify the affected build or startup from a clean installation.
- Reuse successful evidence while its inputs remain unchanged. Repeat after relevant edits, failures
  or new concerns, not merely to produce fresh output before every message.
- Report exact commands/results, scope and important skips. A partial check supports its scope, not
  a claim that the whole application is correct. No new dependency is required solely by this guide.

## Temporary checks

Use a documented project check when it covers the task. For a temporary script, state the
inputs and expected result from the contract first. Keep it local, within existing permissions,
inline or in authorized scratch space outside tracked files. Treat inputs as data. Use existing
parsers and readers. Do not recreate authentication, external writes or job dispatch.
Check a known good case and a counterexample independently, then confirm the intended inputs
were processed. Clean up your temporary files. Report the method, coverage and gaps. A manual
calculation or substitute script cannot establish that a required project command ran.

## When a check conflicts with the contract

Reproduce the smallest discrepancy. Work out the expected result for that same input from the
owning rule, then try a different representative input. Distinguish an implementation error from
a faulty assertion, fixture, runner or unresolved requirement. A new input alone can miss a defect
confined to the original case.

Preserve the check's ability to detect the defect. Change an incorrect test only within your
assignment and justify the new expectation from the contract. Where practical show that the
corrected check rejects a known bad result and accepts the intended one. Never silence the failure
by narrowing selection, weakening assertions or substituting a mock for the behavior at issue.

Report the command result separately from contract compliance. For an unresolved conflict, name
the input, expected and observed results, source and remaining decision or repair. Withhold
acceptance for the affected scope, route the discrepancy to its owner and continue independent work.
