---
name: maintain-docs
description: Audit, change or reorganize documentation, reconcile guidance with a changed contract, generate architecture views or explain a system through a requested diagram, interactive walkthrough or video. Skip plain chat summaries and internal edits with no documentation impact.
---

# Maintain documentation

For a `document` or `api` source, identify the editable owner, publication target
and applicable revision. Keep a supplied export or mirror distinct from that owner.
Only publish to a remote destination when the task covers that action and audience.

Keep the affected explanation aligned with the final result. Follow project ownership and the active
role's allowed paths. An audit produces findings; edit only when the task authorizes changes.

## Find the owning explanation

Start from the affected behavior and the project's existing index, README, component documentation
or decision record. Read relevant source, parsers and tests. Establish which files are generated and
locate their producer; never fix only generated output. No particular docs framework is required.

For a request to shorten or reorganize a guide, follow [documentation cleanup](references/cleanup.md).

For generated material, use [generation checks](references/generated-docs.md) to scope the
audit or refresh. Check the project's change-to-document map when one exists. A config change
may affect defaults and example settings, an event may affect its consumers and catalog.
When the task calls for a new generator for an architecture view, follow
[Architecture as code](references/architecture-as-code.md) to implement and verify it.

Check both directions within scope: changed behavior may need explanation, and affected claims need
implementation evidence. A generated option table may be complete while a scenario guide is stale.
Distinguish the implemented state from an approved future design or a proposed alternative.

## Explain a system visually on request

Start with the audience's question. Use the requested format or choose a diagram for relationships,
an interactive walkthrough for choices or a video for a sequence over time. Trace a representative
case through the actual entry point, decisions and outcome. Check each depicted path against its
source. Label simulations and distinguish documented reasons from inferred trade-offs.

Check the delivered artifact where possible. Inspect the rendered diagram, exercise the controls
or play the video. Report untested parts. If the requested format is unavailable, explain the limit
and supply a clearly labeled alternative such as a storyboard. Keep project files unchanged for
requests confined to chat.

## Update once at its owner

- Explain the user-visible consequence, accepted inputs/defaults, responsibilities or component usage
  that changed. Verify failure paths, disabled features and relevant examples as well as success.
- Search old identifiers and affected claims for renames, removals or default changes. Constrain the
  search by topic; do not scan or rewrite all documentation for an unrelated local change.
- Update an existing explanation before creating another one. Link canonical token values, contracts,
  configuration references and design decisions instead of duplicating them in task history.
- When moving a document, inspect inbound links, navigation, skill references and generator/tool
  consumers. Preserve relevant rationale; remove obsolete instructions rather than appending caveats.
- An internal refactor or spacing fix with unchanged meaning need not create a documentation change.
  Do not invent a missing-document finding without explaining who needs the absent information.

## Verify and report

Use documented formatting, link, generation or documentation-build checks appropriate to the change.
Avoid regeneration of unchanged models and repository-wide write commands. Compare the final prose
to final implementation and accepted intent; valid links alone do not establish semantic accuracy.

Report changed explanations or concrete audit mismatches with source locations, actual checks and
remaining uncertainty. Never claim a deployed state from a local configuration or a proposal.
