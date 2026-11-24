---
name: diagnose-bug
description: Investigate a reproducible defect through evidence and small hypothesis checks before making a scoped fix.
---

# Diagnose a bug

Start from expected behavior, actual behavior, affected scope and a reproduction. Read relevant
instructions, contracts and source without asking for permission for routine authorized inspection.
If reproduction is missing, seek the smallest observable example and mark unverified assumptions.

1. Reproduce with the smallest relevant command or input. Preserve exact evidence; remove secrets.
2. Form a concrete hypothesis tied to that evidence. Check one discriminating case at a time rather
   than applying several speculative fixes. Separate an environment failure from a code defect.
3. Explain the cause and why the evidence supports it. If it remains uncertain, report what was ruled
   out and the next useful check; do not present a guess as a confirmed cause.
4. Within the active role's edit ownership, apply the smallest sufficient fix and a regression check
   when useful. If implementation belongs to another role, hand off evidence instead of editing.
5. Run relevant checks and report reproduction before/after, changes, actual results, skipped checks
   and residual risk. Stop at an unplanned material architectural change and route the decision through the project
   workflow. Do not broaden scope to unrelated defects or add a test for every inspection action.
