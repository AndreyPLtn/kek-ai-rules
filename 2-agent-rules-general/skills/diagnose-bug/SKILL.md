---
name: diagnose-bug
description: Diagnose a reported mismatch between expected and observed behavior, including when the steps to reproduce it are unknown.
---

# Diagnose a bug

When evidence spans systems, match the `issue`, `code`, `ci` or `observability` sample
by service, version, environment and time. Distinguish missing access or filtered logs
from an observed absence of events.

Establish the expected behavior, reported symptom and affected scope. Read relevant instructions,
contracts and source within the task's authorization.

1. Find the smallest input or command that reproduces the symptom. If it cannot be reproduced,
   work from available observations and identify what remains unverified. Remove secrets from evidence.
   For a distributed failure, trace the same input from producer to parser and visible state.
   Identify the first divergence and the versions on both sides. Use the project's cross-service
   procedure when available.
2. Form a concrete hypothesis tied to that evidence. Check one discriminating case at a time rather
   than applying several speculative fixes. Separate an environment failure from a code defect.
   If a test and the contract disagree, check the test itself. Derive the expected value for the
   disputed input independently and follow `.agents/verification.md` when available. Identify
   which expectation or implementation is wrong, or what remains unclear.
3. If a check rules out a hypothesis or leaves competing explanations, run the next available check
   within scope that distinguishes the remaining possibilities. If none is available, report what was
   ruled out and which observation is missing. Explain a confirmed cause with its evidence.
4. For diagnosis alone, return the findings. When a fix is authorized, apply the smallest sufficient
   change within the active role's edit ownership and add a regression check when useful. If implementation
   belongs to another role, hand off the evidence.
5. Run relevant checks and report reproduction before/after, changes, actual results, skipped checks
   and residual risk. Stop at an unplanned material architectural change and route the decision through the project
   workflow. Do not broaden scope to unrelated defects or add a test for every inspection action.
