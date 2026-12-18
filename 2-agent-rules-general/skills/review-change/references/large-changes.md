# Review interacting changes

Use when the change spans independent concerns, crosses boundaries or exceeds one working context.

1. Inventory the requested paths at the fixed comparison. Group by behavior and ownership,
   including deletions, generated artifacts, configuration and tests. Map each group to the
   criteria and entry points it can affect. Keep a compact coverage record in the session.
2. Start with the highest consequence or least reversible path. Read its owning contract,
   implementation and relevant consumers together. Follow dependencies when needed to settle
   a claim. Keep context reads outside the requested diff separate from reviewed changes.
3. Check interactions across groups, including mismatched defaults, stale generated clients,
   migration order, partial failure and recovery. A local pass cannot establish compatibility.
4. Reconcile groups against the original list. Mark reviewed, partial and excluded areas with
   reasons, missing evidence and risk. Count each path once when giving totals and distinguish
   listed from inspected files. Merge findings by cause across groups.

If the budget ends, report what remains and which revision to resume from. Do not silently drop
large, binary or generated files or start additional agents to finish.
