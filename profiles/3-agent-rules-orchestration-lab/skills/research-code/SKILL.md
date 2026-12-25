---
name: research-code
description: Trace a code path across callers, resolve unclear ownership or assess change impact. Skip a single local lookup, a fixed diff or a reported defect.
---

# Research code

Research authorizes only the requested analysis or artifact. Follow the local router.
Keep local lookups local. Distinguish implementation (`code` at a revision), intent
(`document`) and published contract (`api`). Use the appropriate evidence for each claim.

## Trace the relevant behavior

Define the question. Locate the owner via project docs, manifests or public entries without
assuming a layout. Search by behavior, related terms, symbols or paths. Preview results
and read relevant ranges.

For multi-file traces, use an available, authorized code index when it narrows the search.
Check its revision and coverage. Verify candidate callers and tests against the target source,
including relevant local changes and dynamic bindings. Use targeted reads if the index is
unavailable, stale or incomplete. An empty or truncated result cannot establish absence.

Preserve distinct paths to a shared symbol. A return to a symbol on the current path closes
a cycle. Record the edge and check the exit condition. Skip repeated expansion of the same
state and continue other relevant branches. Reuse sufficient evidence while inputs remain
current. If a search stalls, change the query, source or hypothesis, or report the gap.

For a request or event spanning services, use [boundary checks](references/cross-service-analysis.md).
For a version-sensitive assumption behind a durable choice, use the
[experiment format](references/experiment.md) when a small reproduction can settle it.

- Trace actual consumers, state ownership, async boundaries and cleanup as relevant.
  Check reachability under the applicable route, configuration, permissions and feature flags.
  Read related tests. Finding a test proves neither execution nor coverage.
- For proposed boundary changes, consult `.agents/cohesion-coupling.md`. Inspect affected edges and
  contracts rather than producing a repository-wide diagram for a local question.
- Check dependency claims against installed versions, source, types and official docs as needed.
  Confirm actual use. Prefer an available documentation integration. Never install tools or
  upload private code merely for research.
- For external evidence, read the relevant primary section directly when known. Otherwise
  search narrowly. Check the original for missing context, uncertain dates or versions,
  or disagreement. Limit follow-up to unresolved points.

## Resolve and report

State assumptions. Use a small authorized read-only check to distinguish explanations.
Ask only when a missing fact prevents a useful bounded conclusion. Reconcile conflicting
prose and code. Separate current behavior from intent and proposed changes.

Lead with the answer and its practical implication. Cite decisive files and call paths. Distinguish
confirmed facts, inferences, unknowns and proposed options. Include actual checks, important limits
and the smallest next investigation if a material uncertainty remains. Stop when the scoped question
is answered.
