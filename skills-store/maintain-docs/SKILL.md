---
name: maintain-docs
description: Maintain or audit documentation when behavior, configuration, public contracts, design-system usage or responsibilities need explanation. Implement generation of architecture views from project sources when requested. Skip unchanged semantics and routine local styling.
---

# Maintain documentation

Keep the affected explanation aligned with the final result. Follow project ownership and the active
role's allowed paths. An audit produces findings; edit only when the task authorizes changes.

## Find the owning explanation

Start from the affected behavior and the project's existing index, README, component documentation
or decision record. Read relevant source, parsers and tests. Establish which files are generated and
locate their producer; never fix only generated output. No particular docs framework is required.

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
