# Preserve behavior during cleanup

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
