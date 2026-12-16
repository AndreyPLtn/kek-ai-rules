---
name: review-change
description: Review a fixed change scope against its requirements, contracts and project rules, reporting concrete defects without modifying files.
---

# Review a change

For a hosted change match `review.changes` to the requested `code.diff` by repository,
base and head revision. Confirm that the comparison covers the requested files.
A discussion snapshot alone cannot establish the full diff.

This is a read-only procedure. Do not auto-fix files, start additional agents or substitute review for
execution of required checks. Respect the project's role workflow and execution permissions.

1. Establish the requested scope and comparison base: commit range, staged diff, working tree or a
   supplied patch. Include untracked files when they belong to that scope. Distinguish pre-existing
   user changes. For a branch contribution use its merge base with the intended target
   (`git diff <base>...HEAD` for the current branch). To include the tracked working tree,
   compare it with `git diff "$(git merge-base <base> HEAD)"` and inspect relevant untracked
   paths separately. Resolve a base per repository. Respect explicit ranges and staged-only scope.
   If a missing baseline materially prevents review, report the limitation.
2. Read applicable instructions, requirements, accepted contracts and enough surrounding source to
   understand changed behavior and real consumers. Review the resulting state, not only added lines.
3. Look for concrete behavior defects, broken contracts, regression risks and violated project rules.
   Give priority to consequential problems over cosmetic preferences. Distinguish evidence from an
   assumption. Use read-only checks only when appropriate; report checks actually performed.
4. Report each finding with severity, file/location, triggering case, expected/actual behavior and
   supporting evidence. Show how the change introduces or exposes the failure. Separate existing
   defects and uncertain attribution from regressions. Explain the practical impact.
5. If no concrete defects are found, say so plainly and describe review scope, unchecked behavior and
   residual risk. Passing review does not imply tests passed or independent implementation acceptance.

If files change during review, freeze a new comparison point or state which snapshot was reviewed.

## Select checks by affected behavior

Choose applicable risks; this is not a mandatory full checklist. Read real callers beyond the diff
when necessary. A possible risk becomes a finding only with a triggering case and supporting evidence.

- **Lifecycle:** match resource setup to disposal, including repeated mounting and partial failures.
- **Async:** check overlapping requests, changed inputs, stale results and disposal. Distinguish
  canceling one consumer's wait from canceling an operation shared by other consumers.
- **State/cache:** trace ownership, keys, invalidation, identity changes and relevant URL state.
- **Contracts/dependencies:** inspect exports, defaults, errors, compatibility and real consumers.
  Use `.agents/cohesion-coupling.md` for changed boundaries.
- **Verification:** when behavior or checks change, look for a concrete wrong result that would
  now pass. Inspect affected assertions, fixtures, mocks, filters and runner settings. Check
  special cases against the owning contract. Distinguish an authorized correction of a bad
  expectation from a loss of coverage. Show the failing example before reporting a regression.
- **Build/configuration:** check affected parsing, defaults, runtime/build projections and deployment
  assumptions. A runtime condition does not prove exclusion from a bundle when exclusion is required.
- **UI:** inspect relevant loading/empty/error/retry, navigation, keyboard and focus behavior. Use
  `verify-ui` when available where rendering matters; report browser limits rather than treating
  jsdom assertions as layout evidence. For changed visual contracts, inspect themes and consumers.
- **Documentation:** use `maintain-docs` when available when affected claims or missing
  explanations could mislead consumers. Internal refactoring alone does not require a new document.

Report material verification gaps as uncertainty, not confirmed regressions. Separate aesthetic
preferences from violations of accepted visual criteria. Do not invent a defect to meet a count.
