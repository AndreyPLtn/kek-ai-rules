# Maintain the agent profile collection

Start with the user's task and the relevant section of the [profile catalog](README.md). Check the working tree and preserve
the user's changes. Each profile's `AGENTS.md` governs the project that receives it. Keep each profile
usable on its own.

## Choose the scope

- **Analysis or review.** Check claims against the repository and pending changes. Report findings
  with paths, assumptions and material disagreements. Edit only when asked.
- **One profile.** Read its `AGENTS_README.md`, `.agents/README.md` and the file that owns the rule.
  Respect a single-profile scope. Report relevant differences in other copies.
- **Shared rule.** Find role and skill sources in their catalogs below. Use General as the reference
  for other shared files. Compare applicable copies before editing. Preserve Core's shorter workflow
  and the conditions that trigger specialized procedures.
  [Example](0-agent-rules-reference/template-updates/2026-11-26-architecture-as-code.md)
- **New profile.** Follow the [creation procedure and directory layout](.agents/create-profile.md).
- **Role or its consumers.** Start with the [role catalog](roles-store/README.md) and follow the
  [role update procedure](.agents/update-roles.md) when changing a role, its adapters or its profile membership.
- **Skill or its consumers.** When adding or changing a skill or its profile membership, follow the
  [skill catalog](skills-store/README.md) and the [skill update procedure](.agents/update-skills.md).
  Check external candidates [before importing or activating them](.agents/update-skills.md#before-importing-or-updating-an-external-skill).
- **Project sources.** Use the [source guide](0-agent-rules-reference/sources/12-project-sources.md)
  and [integration catalog](integrations-store/README.md). Keep provider notes standalone.
  Keep the schema and tests in the configure-sources skill, shared selection rules in
  `.agents/sources.md` within each profile, and live bindings in receiving projects only.

## Place each rule with its owner

- **Collection root.** Keep obligations that apply across tasks and the conditions for reading other
  files in `AGENTS.md`. Put navigation and profile selection for people in `README.md`.
- **Root `.agents/`.** Move a collection procedure, tree or worked example here when it is needed
  only for a particular maintenance task. Leave the trigger and a relative link in this file.
  Extend the existing guide when it already covers the task.
- **Root `.codex/`.** Put a setting or role adapter here when Codex needs it to work on this
  collection. Keep instructions shared across clients in their owning document.
- **Root `.aws/`.** Use this path only for non-secret configuration that a repository tool explicitly
  reads there. Keep credentials and session data outside the repository.
- **Inside a portable profile.** Put project-wide obligations in its `AGENTS.md`, shared workflow
  in `.agents/workflow.md`, specialization in `.agents/profile.md` and triggers in `.agents/README.md`.
  Keep local role files in `.agents/roles/` and align client adapters using the
  [setup guide](2-agent-rules-general/dev_doc/setup.md).
  Put human-facing guides and evaluations in `dev_doc/` and keep `AGENTS_README.md` consistent.
- **Collection sources.** Maintain role instructions in `roles-store/<name>/ROLE.md` and distribute
  them to the profiles listed in the role catalog. Maintain reusable skills in `skills-store/<name>/SKILL.md`
  with `name` and `description`, reference material in `references/` and a short Russian overview in each skill's
  `README.md`. Carry only applicable research conclusions into portable profiles.
- **Reference history.** Preserve existing files in `0-agent-rules-reference/sources/` unless the
  user explicitly requests an edit. Add research, corrections and updates in a new numbered file.
  Link to the earlier files and relevant sections, explain what changed and why, and identify
  which conclusions still apply. List the new file in the [reference index](0-agent-rules-reference/README.md).

## Write for the intended reader

Write agent instructions in concise English and human-facing material in Russian. Use project terms,
define unfamiliar ones and preserve exact paths, commands, identifiers and quoted input. State the
trigger, action and observable result. For spec-driven development, include the conditions, expected
behavior and acceptance criteria, link the context and record unresolved decisions as open questions.

Check assumptions and explain material trade-offs. Add a role for a distinct responsibility or a skill
for a distinct procedure. Prefer the smallest change that serves the task. Leave stack, commands, tools
and conventions to the receiving project. Check current primary sources for client capability or version
claims. Check proposed changes against the implementation and the user's task.

## Verify the change

- Run `make ai-check` for collection consistency and standalone copies. Run `make ai-test`
  for changes to tools. Check the [command guide](0-agent-rules-reference/sources/11-collection-tools.md)
  when selecting scenarios or regenerating the inventory. Inspect `make ai-gen-diff` before
  refreshing a changed inventory with `make ai-gen`. Keep collection tooling outside profiles.
- Check meaning against the source. Use relative links to canonical documents and check incoming links
  and routes after a move. For shared changes, compare the affected copies and their intended differences.
- For a new profile or packaging change, copy the profile with hidden files and symlinks to a temporary
  directory. Verify that router links, roles, skills and adapters resolve within the copy.
- For behavior changes, run or extend a scenario in the profile's `dev_doc/evals.md`. For routing
  changes, also check a similar task that should skip the route. Report structural checks, portability,
  actual client discovery and observed behavior separately. [Evaluation method](0-agent-rules-reference/sources/07-evaluation-and-compatibility.md)
- For a portable template update, write a dated entry covering affected profiles, behavior changes
  and actual checks. Link it at the top of the [update log](0-agent-rules-reference/template-updates/README.md).
  If scope is restricted to a profile directory, report the skipped log entry.
