# Core workflow

Read [the profile](profile.md) and applicable owner contracts. Work directly by default, retaining
[execution policy](execution.md) for delegation, external effects, retries and cancellation.

- Analysis ends with sourced findings or the requested artifact. It does not authorize implementation.
- For a clear local implementation, inspect owners/consumers, implement the coherent change and run
  the relevant checks. Existing routing or an internal extraction alone does not require Architect.
- When a change affects an existing generated architecture view, locate its generator and source
  inputs, then run the project's check for that view.
- For material changes to ownership, public semantics/compatibility, dependency direction,
  deployment/trust boundaries or framework choice, compare alternatives, name what would reverse
  the choice and check mixed versions and rollback limits for migrations. Resolve only
  decisions outside existing authority. Accepted decisions do not require repeated approval.
- Use Architect responsibility for those technical decisions, Developer for production changes and
  Tester for independent verification when required and authorized. Profiles define responsibilities,
  not a mandatory roster. Simple work can stay in one session with separate implementation/check passes.
- Prefer available project tools. For repetitive checks, use an existing runtime and
  [verify any temporary script](verification.md#temporary-checks). With no execution, inspect
  available inputs and distinguish manual findings from unrun checks.
- Verify from original criteria and real contracts, not only the author's report. Use
  [verification guidance](verification.md) when existing checks leave the affected behavior uncertain.
  Return defects to their owner. Withdraw affected conclusions if a check proves unreliable,
  even on unchanged code. Recheck before relying on them again.
- Report actual changes, checks and remaining uncertainty. A self-review is `SELF-CHECKED`, never
  independent `ACCEPTED`. If independent acceptance is required but unavailable, report that blocker.
- Delegate only when authorized and useful. Pass bounded scope, decisions, paths and evidence per
  execution policy. Preserve user changes, coordinate shared files and sequence dependent work.

Optional Architect/Developer/Tester adapters support projects that request them. Their availability
alone does not require additional processes. Use `diagnose-bug`, `review-change` and `task-handoff`
for matching tasks; do not load a larger profile merely to perform a clear local correction.
