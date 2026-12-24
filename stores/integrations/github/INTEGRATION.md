# Issues and pull requests in one repository

Match the configured instance and owner/repository. Resolve whether the number identifies
a work item or a pull request before choosing `issue` or `review`. Keep a linked issue,
review conversation, line comment and comparison revision distinct. For forks match the
head repository and SHA as well as the target repository and base.

Inspect the capabilities exposed by the configured client. Read only the fields needed.
If a summary omits thread state, mark that limitation. Cite the scoped number, object type
and relevant revision. For onboarding verify a known issue and pull request separately.
An unrelated repository with the same number must never be selected by number alone.

For a PR review pin the base and head repositories and SHAs, then identify the merge base.
Compare the contribution from that merge base to the head. List changed files across all
pages and reconcile unique paths, renames and patches with the PR's changed file count.
The REST PR files endpoint returns at most 3,000 files. Pagination cannot lift that limit.
Treat missing patches and mismatched totals as gaps until verified against matching Git objects
or another authorized complete source. Recheck the endpoints after pagination. Do not mix pushes.

On a repeat review keep both comparisons. Recheck affected prior findings even if their
comments were resolved. Reading a PR does not authorize posting, updating or approving it.
