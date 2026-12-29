# Orchestration lab profile

This export provides the general engineering workflow and a design study. There is no implemented
external scheduler, runtime state machine, model router or service integration in this bundle.
Do not claim that native subagent settings enforce the design study's proposed runtime guarantees.

Read [the study](../docs/orchestration/analysis.md) only for orchestration research or an
explicit experiment. Keep ordinary development on the general route. Define a bounded question,
comparison point and stopping condition before a pilot. Use existing client capabilities and record
actual recovery/cancellation behavior before building a custom runtime. The optional
[local pilot](../docs/orchestration/examples/local-pilot.md) uses synthetic inputs and a local test double.

## Transfer between tasks

For a requested retrospective on a completed change, use [capture-lessons](../skills/capture-lessons/SKILL.md).
In a transfer experiment, keep the next task and its contract fixed. Vary only the verified
recommendation. Check for both recurrence and overgeneralization. Track human effort across
attempts separately from elapsed time. Ordinary completion requires no retrospective.

## Verification in a local pilot

On a failed staging check, preserve the input, version, expected and actual behavior.
Follow [conflict handling](verification/conflicts.md). Return a reproduced product defect
to the Developer, a faulty check to its owner and a missing prerequisite to the environment
owner. Route unresolved or new requirements to the decision owner. A failure alone cannot
revise the contract. Recheck affected criteria after a correction. Stop at the pilot limit
or when no supported next step remains. A pilot grants no deployment permissions.

## Independent review pilot

Only for an authorized review experiment, compare Developer self-check, Developer with a
[Reviewer](roles/reviewer.md) and Developer with an independent Tester. Give the Reviewer
the original task, stable diff and relevant tests without the author's conclusions. Return findings
to the implementation owner. A Reviewer does not grant acceptance. Keep ordinary reviews on
`review-change` and route incoming comments to `address-review` without automatic delegation.

For an authorized comparison of review strategies, fix the task, revisions, model, tools and
total budget across variants. The Coordinator may assign the Reviewer role to independent areas
or to a separate countercheck of anonymized candidates. Pass only necessary evidence, reconcile
cross-area interactions and duplicate causes, and record unresolved disagreements and total cost.
Count all attempts. A missing reviewer leaves that variant incomplete. Keep acceptance separate.
