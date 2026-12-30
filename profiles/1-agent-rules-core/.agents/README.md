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
- Consult the [Core profile](profile.md) at setup. For changes affecting a generated architecture
  view, find its generator and inputs, then run the project check for that view.

| Task | Skill |
| --- | --- |
| Diagnose a concrete symptom, even without known reproduction steps | [diagnose-bug](skills/diagnose-bug/SKILL.md) |
| Fixed-diff read-only review, changes since a previous review or verification of a standalone finding unless a specialized route applies | [review-change](skills/review-change/SKILL.md) |
| Continuation or handoff | [task-handoff](skills/task-handoff/SKILL.md) |

Keep checkpoints only when useful and authorized. Consult the [README](../README.md)
as needed. Read [profile setup](../docs/setup.md) when installing or maintaining the profile.
Do not read sibling profiles.
