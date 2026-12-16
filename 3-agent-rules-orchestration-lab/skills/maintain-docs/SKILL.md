---
name: maintain-docs
description: Audit, shorten or reorganize documentation, explain changed behavior, configuration, public contracts, design-system usage or responsibilities, or implement requested architecture view generation. Skip routine internal refactors and styling.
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
