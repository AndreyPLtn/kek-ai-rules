---
name: task-handoff
description: Prepare a compact checkpoint for resuming a long task or handing its current state to another session or role.
---

# Prepare a task handoff

For claims based on external sources include the source alias or origin, resource,
revision or observation time, live versus exported access and any material gaps.
Recheck changed evidence before acting. Omit credentials and raw payloads.

For a short handoff give the goal, scope, accepted decisions, current state, checks or gaps
and next step. Preserve user changes and outstanding effects. A message usually suffices.

For complex recovery include the baseline, relevant diff and untracked files, criteria,
contract references, exact checks and blockers. Use the [checkpoint form](references/checkpoint.md)
when a durable record helps, only in an authorized location within the role's edit scope.

If evidence proved unreliable, identify the disputed case, owning rule, withdrawn conclusions,
affected work and next independent check. Keep a reference for investigation. Omit instructions
for reproducing a workaround from routine handoffs. On resumption verify affected claims before
reuse even if the files and prior approval are unchanged.

When results depend on one another, link each affected claim to its required inputs and
any independently sufficient evidence for the same scope and revision. Follow lost support
through downstream claims. Retain conclusions with sufficient current support and explain
why. Two reports derived from the same disputed input share its limitation.

When execution state matters, include external changes with receipt or artifact references, attempts
with unknown outcomes, and child tasks or processes still running. Note the status checks needed
before resuming or retrying. Use the project's workflow for action authorization, retries and stopping;
omit execution fields when the task has no relevant operations.

Distinguish verified facts, assumptions and pending decisions. Keep secrets, raw logs and irrelevant
conversation out of the checkpoint. Preserve existing authorization; do not turn an accepted decision
back into a pending approval. A resumed session must inspect the current worktree and applicable
instructions, reconcile changes since the checkpoint, and continue from the next step.

For UI work, reference the agreed task/hierarchy, design source or reference fidelity, shared token
decisions and representative states/themes/layouts. Record actual browser evidence and unchecked
states; a screenshot path without its scenario is insufficient. Keep these in the existing checkpoint
or owning design note rather than starting another design-history system.
