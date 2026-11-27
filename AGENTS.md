# Maintain the agent profile collection

Start with the user's task and the [profile catalog](README.md). This file guides work on the collection.
Each profile's `AGENTS.md` guides work in the project that receives it. Check the working tree before
editing and preserve the user's changes. Compare profiles when you need to locate a rule or determine
which copies it affects. Each profile must work when copied on its own.

## Choose the scope

- **Analysis or review.** Check documentation claims against the repository and the user's pending
  changes. Report findings with paths, assumptions, and material disagreements. Edit only when asked.
- **One profile.** Read its overview (`AGENTS_README.md`), context router (`.agents/README.md`),
  and the source that owns the change. Respect a single-profile scope. If a difference in another
  copy affects the result, report it.
- **Shared rule.** Use the [skill catalog](skills-store/README.md) as the source for skills and
  General as the reference for other shared files. Identify applicable copies by path
  and purpose, compare them before editing, and update the relevant sections. Preserve Core's shorter
  workflow and the conditions that trigger specialized procedures.
  [Example of a shared change](0-agent-rules-reference/template-updates/2026-11-26-architecture-as-code.md)
- **New profile.** Define when to choose it and how it differs from the closest profile. Start from a
  suitable profile and use an available number in `N-agent-rules-<classification>`. Preserve hidden
  files and relative symlinks. Make the router, overview, and evaluation scenarios reflect the roles
  and skills provided. Add the profile to the table in the root README and record its skills in the catalog.

## Edit the source that owns the rule

| Change | Where to edit |
| --- | --- |
| Collection maintenance | Root `AGENTS.md`. Put navigation and profile selection for people in the root `README.md`. |
| Project-wide obligations | The profile's `AGENTS.md`. Put workflow and shared responsibilities in `.agents/workflow.md` and specialization in `.agents/profile.md`. |
| When to use a procedure | The profile's `.agents/README.md`. Name the request or condition that should trigger it. |
| Repeatable procedure | Edit `skills-store/<name>/SKILL.md` with its `name` and `description` fields. Put detailed examples and reference material in the skill's `references/`. Follow [Update skills and their consumers](#update-skills-and-their-consumers). |
| Skill catalog | Use `skills-store/README.md` for the skill list and profile membership. Keep a short Russian overview in each skill's `README.md` for catalog readers. |
| Role responsibilities | `.agents/roles/<name>.md`. Edit the canonical source for each role or skill. When adding, removing, or renaming one, update client links and adapters using the [setup guide](2-agent-rules-general/agents_docs/setup.md). |
| Setup, workflow explanations, evaluation scenarios | The profile's `agents_docs/`. Keep `AGENTS_README.md` consistent with the profile contents. See the [document map](2-agent-rules-general/agents_docs/README.md). |
| Research or rationale for maintainers | The [reference collection and index](0-agent-rules-reference/sources/README.md). Carry only the applicable conclusion into a portable profile. |

## Update skills and their consumers

When creating or changing a skill in `skills-store/`, update the profiles that use it in the same change.

- **Existing skill.** Cross-check the [catalog](skills-store/README.md) against the profiles' actual
  `skills/<name>/` directories. Compare pending edits before copying. Propagate the changed
  `SKILL.md` and supporting files to every consuming profile. Apply reference file additions,
  renames and removals there as well. If the trigger or expected result changes, update the router
  entries and other instructions that rely on the old behavior.
- **New skill or new consumer.** Choose the profiles whose tasks call for the procedure and record
  them in the catalog. In each selected profile, copy the instructions and resources into
  `skills/<name>/`. Add the trigger and skill link to `.agents/README.md`. Create the relative
  symlinks `.agents/skills/<name>` and `.claude/skills/<name>` pointing to `../../skills/<name>`.
  Update the affected role or profile instructions if they direct work to the skill. Adjust the
  overviews, skill lists and counts that describe the affected profiles.

Keep each profile copy self-contained. If the skill links to another skill or a project rule,
verify that the target exists inside every consuming profile. Keep the Russian skill overview
in the store and update it when the skill's purpose or usage changes.

## Write for the intended reader

Write agent-facing material in concise, direct English throughout the collection. This includes
`AGENTS.md`, context routers, role definitions, skills, and instructions embedded in client adapters.
Use the project's terminology consistently so the agent can match instructions to code and
documentation. Define unfamiliar terms on first use. State when a rule applies, what the agent
should do, and what result to check.
Preserve exact commands, paths, identifiers, and quoted input when their spelling matters.
Use Russian for human-facing material such as profile overviews, maintainer references, and the update log.

For spec-driven development (SDD), write each requirement so an agent can implement and verify it
from the specification and its linked context. State the conditions, expected behavior, and observable
acceptance criteria. Record unresolved decisions as open questions.

Check assumptions, propose the smallest solution that addresses the task, and explain material
trade-offs. If a procedure already covers the task, refine it at its source. Add a role for a distinct
responsibility or a skill for a distinct procedure.

Use relative links to canonical documents. After a move or rename, update incoming links and router
entries. Leave stack, command, tool, and convention choices to the receiving project. Check current
primary sources for claims about client versions or capabilities. Check ideas in `TODO.md` against
both the implementation and the user's task.

## Verify the change

- For text edits, check the meaning against the source and verify affected links. For shared changes,
  compare the resulting sections across applicable profiles and confirm their intended differences.
- For a skill change, verify that catalog membership matches the profiles that contain the skill.
  Compare each copy's file list and contents with the store's instructions and resources.
  Follow its router link and both client symlinks to the profile's own skill.
- For a new profile or packaging change, copy the profile to a temporary directory with hidden files
  and symlinks. Verify that router links, roles, skills, and adapters resolve within that copy.
- For behavior changes, run or extend a relevant scenario in `agents_docs/evals.md`. When changing
  a routing condition, also check a similar task that should skip the route. Distinguish structural
  checks, portability, discovery by an actual client, and observed task outcomes.
  [Evaluation method](0-agent-rules-reference/sources/07-evaluation-and-compatibility.md)
- For a portable template update, add a dated entry and link it at the top of the
  [update log](0-agent-rules-reference/template-updates/README.md). Record affected profiles, changes
  in agent behavior, and actual verification results. If edits are restricted to a profile directory,
  mention the skipped log entry in your report.
