# GitLab review and code

Resolve the GitLab instance, full project path and merge request IID or full commit SHA.
For `review.threads` identify the discussion ID, compared revision, line or symbol and
outdated or resolved state. Match the checkout to the project and SHA before checking code.
A branch label, issue token or similarly named repository cannot confirm identity alone.

When using the optional review inbox, use `show` for a local snapshot. Check collection
time, inclusion rules and skipped projects. Search hits from `--issue` require confirmation.
Use an exact `--ref` or an operator-confirmed `--links` mapping for targeted actions.
A missing entry does not prove a merge request has no comments. An inbox cannot supply a
complete `code.diff`. Local receipts are separate from server state.

For a requested MR description, use the project's template and the actual MR diff at the
confirmed target and head. For a proposed MR, identify the intended branch comparison and
label the draft accordingly. Separate local changes outside that comparison. Group changes
by purpose, point reviewers to affected areas and distinguish completed checks from gaps.
Return the draft without publishing it unless publication is separately authorized.

For setup, verify a known discussion with the expected project and revision. Test another
project with the same IID offline. Never run a fixer, create worktrees, post, push or
resolve discussions to test a connection.

For MR review pin the diff version and source and target projects. In a version response
`base_commit_sha` is the merge base, `start_commit_sha` is the target tip at that version
and `head_commit_sha` is the source tip. Compare base to head. Reconcile all pages, old
and new paths and patch availability with that version. A capped count is only a lower bound.
Check version state and limits. When present, `collapsed` means the omitted diff may be
requested separately and `too_large` means this API cannot supply it. Missing flags alone
do not establish completeness. Use matching local objects when available or report the gaps.

For a repeat review keep both version IDs and revision triples. Confirm that paginated reads
still refer to the selected version. Separate the current MR from older snapshots. A read
never authorizes posting, closing discussions, approval or merge.
