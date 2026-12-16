# Agent context router

Read root and applicable nested instructions, [workflow](workflow.md) and [profile routes](profile.md).
Use the project's actual manifests, owning docs, public entries and consumers; no framework, layout
or documentation directory is assumed. Read [cohesion/coupling](cohesion-coupling.md) for changed module
boundaries, [execution](execution.md) for delegation/external effects, and
[verification](verification.md) for nontrivial behavior or missing test evidence.

For external evidence, a choice of sources or conflicting claims, read [source selection](sources.md).
Skip registry discovery for a self-contained local task.

Use configured [Makefile](../Makefile) targets or the actual documented project command. An unset
target is not a passed check. Load only the relevant procedure and reference:

| Task | Skill |
| --- | --- |
| Set up, replace or troubleshoot project source access or mappings | [configure-sources](skills/configure-sources/SKILL.md) |
| Diagnose a concrete symptom, even without known reproduction steps | [diagnose-bug](skills/diagnose-bug/SKILL.md) |
| Fixed-diff read-only review | [review-change](skills/review-change/SKILL.md) |
| Security audit, assessment of a security claim or fix, or a trust boundary change under review | [security-review](skills/security-review/SKILL.md) |
| Assess or address existing review comments, including a request for draft replies | [address-review](skills/address-review/SKILL.md) |
| Continuation or handoff | [task-handoff](skills/task-handoff/SKILL.md) |
| Existing behavior, owners or impact | [research-code](skills/research-code/SKILL.md) |
| Create, extend or extract components, hooks or utilities, or select a library, SDK or custom adapter | [reuse-first](skills/reuse-first/SKILL.md) |
| Audit, shorten or reorganize docs, explain changed behavior or contracts, or generate architecture views on request | [maintain-docs](skills/maintain-docs/SKILL.md) |
| Usability, flow or density audit | [ux-review](skills/ux-review/SKILL.md) |
| New/redesigned interface or hierarchy | [ui-design](skills/ui-design/SKILL.md) |
| Shared tokens/themes/variants | [design-system](skills/design-system/SKILL.md) |
| Changed UI rendering/interaction, including local fixes | [verify-ui](skills/verify-ui/SKILL.md) |
| Complex reusable React API, only in React projects | [react-composition](skills/react-composition/SKILL.md) |
| Specific web performance complaint, observed performance regression or requested performance audit | [frontend-performance](skills/frontend-performance/SKILL.md) |

For UI tasks also read [frontend policy](frontend.md). Small fixes use the relevant portion of a skill.

For authorized delegation, read the matching `roles/` entry; shared ownership remains in workflow
and profile. Keep a bounded checkpoint only when useful, in the project's authorized task-state
location. Read [AGENTS_README](../AGENTS_README.md) and [setup](../dev_doc/setup.md) only while
installing/maintaining this bundle, not as application architecture. Do not read sibling profiles.
