# Review another revision

- **Full review** checks the entire requested comparison independently. Prior findings must
  not narrow a fresh review. Reconcile prior IDs afterwards if requested.
- **Incremental review** checks the new contribution since the last reviewed snapshot, its
  interactions with existing paths and any affected prior findings.
- **Fix verification** checks only specified findings, equivalent paths, legitimate behavior and
  regressions caused by the fix. For incoming thread decisions use the project's thread procedure.

Match repository and change identity, then pin the old and new target, merge base and head,
or equivalent versioned snapshots. Keep prior review coverage and any exclusions explicit.
For an unchanged base and linear history, inspect the old-to-new head delta within the current
contribution. Include removed behavior and context that can change earlier conclusions.

For a changed base, rebase or rewritten history compare each contribution against its own base.
Use `git range-diff <old-base>..<old-head> <new-base>..<new-head>` only as an aid when
appropriate. Pairing is heuristic and merges are normally omitted. Check actual trees, merge
resolutions and interactions with the new target. Do not attribute target-only changes to the author.
If the old snapshot is missing, state which delta cannot be verified. Continue within the authorized
scope using the current comparison or known trigger. Never silently broaden a delta-only request.

Recheck the original trigger and a valid control. Map each requested ID to fixed, partially fixed,
still present, no longer applicable or unverified, with revision and evidence. Preserve aliases
when several IDs share a cause. Report new regressions separately. A moved line, resolved thread
or different SHA alone cannot establish a fix. Keep unrelated prior findings outside a partial verdict.
