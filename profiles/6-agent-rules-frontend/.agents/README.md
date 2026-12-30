# Agent context router

Use documented commands. An unset [Makefile](../Makefile) target proves nothing.
Read only applicable rules and skills. Reassess when scope or evidence changes.

- For decisions about product behavior, UI, architecture or trust boundaries, consult the
  relevant accepted requirements, design guidance, architecture decisions or threat model
  where available. Follow project links. Skip this lookup for routine internal edits.
- Read [workflow](workflow.md) for material changes to ownership, public contracts, dependency
  direction, deployment/trust boundaries or framework choice, architecture documentation,
  explicit role assignments, delegation or independent acceptance. For authorized delegation read
  the matching `roles/` entry and [execution](execution.md).
- Read [verification](verification.md) for nontrivial behavior, optimizations, performance
  comparisons, inadequate evidence, temporary checks, refactoring, unused code audits or removal.
- Read [source selection](sources.md) for external evidence, source choices or conflicting claims.
  Skip registry discovery for self-contained local work.
- For local copy, color or spacing fixes preserve the design and use targeted `verify-ui`
  checks. For other UI work, including shared tokens and semantic colors, read the
  [Frontend profile](profile.md) and [frontend policy](frontend.md). Skip UI rules for backend work.

| Task | Skill |
| --- | --- |
| Set up, replace or troubleshoot project source access or mappings | [configure-sources](skills/configure-sources/SKILL.md) |
| Diagnose a concrete symptom, even without known reproduction steps | [diagnose-bug](skills/diagnose-bug/SKILL.md) |
| Fixed-diff read-only review, changes since a previous review or verification of a standalone finding unless a specialized route applies | [review-change](skills/review-change/SKILL.md) |
| Security audit, assessment of a security claim or fix, or a trust boundary change under review | [security-review](skills/security-review/SKILL.md) |
| Assess or address existing review comments, including a request for draft replies | [address-review](skills/address-review/SKILL.md) |
| Continuation or handoff | [task-handoff](skills/task-handoff/SKILL.md) |
| Trace calls, resolve unclear ownership or assess change impact | [research-code](skills/research-code/SKILL.md) |
| Choose reuse, extension or extraction for shared behavior, or select a dependency or adapter | [reuse-first](skills/reuse-first/SKILL.md) |
| Audit or change documentation, reconcile guidance, generate architecture views or explain a system with a requested diagram, interactive walkthrough or video | [maintain-docs](skills/maintain-docs/SKILL.md) |
| Usability, flow or density audit | [ux-review](skills/ux-review/SKILL.md) |
| Compare how other products solve a UI task, design or redesign a screen, or record what a port must preserve | [ui-design](skills/ui-design/SKILL.md) |
| Identify shared patterns across the project's screens or change tokens, themes or variants | [design-system](skills/design-system/SKILL.md) |
| Check UI rendering and interaction after changes, including ports and local fixes | [verify-ui](skills/verify-ui/SKILL.md) |
| Complex reusable React API, only in React projects | [react-composition](skills/react-composition/SKILL.md) |
| Specific web performance complaint, observed performance regression or requested performance audit | [frontend-performance](skills/frontend-performance/SKILL.md) |

Keep checkpoints only when useful and authorized. Consult the [README](../README.md)
as needed. Read [profile setup](../docs/setup.md) when installing or maintaining the profile.
Do not read sibling profiles.
