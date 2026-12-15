# Choose meaningful verification

Use when deciding checks for a nontrivial change or when existing tests do not establish the requested
result. A project may have stronger requirements. Discover commands and fixtures rather than guessing.

- Derive expected behavior from the task, accepted contracts and independently worked examples.
  Test public behavior at a useful boundary, including consequential failure/recovery cases.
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
