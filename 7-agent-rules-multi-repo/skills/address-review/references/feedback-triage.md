# Reconcile review threads

Group duplicates by behavior and root cause. Keep each thread ID mapped to its decision.
Check the original trigger on both revisions when available.
Confirm or refute the claim using affirmative evidence. If a necessary fact is missing,
leave it unresolved. Assess a fix separately against the original failure, equivalent affected
paths and a legitimate case. Distinguish verified, still present and inconclusive results.

| Evidence | Decision |
| --- | --- |
| The current code violates the contract | Confirm the defect and identify a check that detects it |
| A later change addresses it | Cite the revision or diff and verify the original case |
| The proposal contradicts accepted behavior | Explain the counterexample and propose a compatible alternative |
| A proposed change makes the check pass | Verify the original failure against the contract and check that a wrong result would still be caught |
| Two proposals conflict | State the incompatible outcomes, check the owning decision, isolate any open choice |
| The input or baseline is unavailable | Mark the specific uncertainty and the observation that would resolve it |

Separate a diagnosis, an applied edit, a verified result and a published reply. If only a subset
was fixed, list the rest. Reopen local assessment when its evidence changes, even when a previous
run handled the same text. Never infer the remote thread status from a local receipt.
