---
name: cross-service-analysis
description: Trace one request, event or contract change across independently versioned repositories. Use for cross-repo impact and version mismatches. Skip a local code question or a request to run integration checks alone.
---

# Trace across repositories

For mapped systems, match `code` and `api` sources per service and revision.
Check `ci` or `observability` evidence only for claims about a build or running instance.
A matching version label alone cannot establish deployment.

Start with the observed operation or field. Use the workspace map, if present, to find the
first owner. Check each relevant repository's instructions, branch, revision and local changes.
Preserve the checkouts. A shared branch name does not establish a deployed combination.

Identify the implementation the caller actually resolves. Compare lockfiles, generated client
inputs or release metadata with any sibling SDK. Mark an unknown deployed version explicitly.
Follow the [boundary checks](../research-code/references/cross-service-analysis.md) only along
the relevant path. Compare independently deployed old/new pairs where compatibility matters.

Return the shortest evidenced chain, including repository, revision, path and symbol at each
material boundary. Name the first mismatch or remaining alternatives, affected callers, and a
focused test that could disprove the conclusion. For an impact assessment give the update order
and rollback constraint. For requested joined verification use [verify-integration](../verify-integration/SKILL.md).
