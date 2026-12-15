---
name: research-code
description: Investigate existing code, ownership, dependencies or change impact before implementation. Route fixed-diff reviews and diagnosis of reported defects to their respective skills.
---

# Research code

If several project sources can answer the question, distinguish `code` at a revision
from a `document` describing intended behavior or `api` describing a published contract.
Use the applicable source for each claim and keep a local lookup local.

Answer the requested question with evidence from the receiving project. Follow its applicable
instructions and `.agents/workflow.md`. Research authorizes only the requested analysis or artifact.

## Trace the relevant behavior

Start with filenames, symbols or a small result preview. Read the relevant ranges and check
truncation before claiming absence. Reuse an accessible full result while its inputs are current.
After an uninformative search, change the query, source or hypothesis. Keep only decisive evidence.

For a request or event spanning services, use [boundary checks](references/cross-service-analysis.md).
For a version-sensitive assumption behind a durable choice, use the
[experiment format](references/experiment.md) when a small reproduction can settle it.

- Establish the question, affected behavior and relevant owner. State assumptions and investigate
  what is available; ask only when a missing fact prevents a useful bounded conclusion.
- Start with owning documentation, manifests and public entries. Trace real callers, data/state
  ownership, async boundaries and resource cleanup as relevant. Search by behavior and related terms,
  not only familiar filenames. Do not assume an application topology or directory convention.
- Read related tests and consumers. Distinguish a capability that exists from one reachable in the
  relevant route, configuration, permissions and feature state. Reading a test does not prove it passes.
- For proposed boundary changes, consult `.agents/cohesion-coupling.md`. Inspect affected edges and
  contracts rather than producing a repository-wide diagram for a local question.
- Verify dependency claims against installed versions, source/types and official documentation when
  necessary. External capabilities do not prove that this application uses them. Prefer an available
  documentation integration; do not install a tool or upload private code merely for research.
- When you need external evidence, read the relevant section directly if you know the primary-source
  URL. If you need to find the source, start with a focused search and short excerpts. Open the
  original source if an excerpt lacks context, its version or date is unclear, or sources disagree.
  Limit any follow-up search to the unresolved point.

## Resolve and report

Use a small authorized check when it discriminates between explanations. Avoid exploratory writes,
live mutations or implementation disguised as investigation. Reconcile conflicting prose and source:
describe current behavior separately from intended or proposed changes.

Lead with the answer and its practical implication. Cite decisive files and call paths; distinguish
confirmed facts, inferences, unknowns and proposed options. Include actual checks, important limits
and the smallest next investigation if a material uncertainty remains. Stop when the scoped question
is answered; do not turn findings into an unsolicited rewrite.
