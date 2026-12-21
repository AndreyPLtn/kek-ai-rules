---
name: analyze-requirements
description: Clarify ambiguous system behavior or draft and review acceptance criteria for material requirements. Use the task and accepted sources to define observable outcomes.
---

# Analyze requirements

For `issue.read` and `document.history`, identify who owns task scope and who approves
the rule in this area. Cite the applicable decision and revision. If history is unavailable,
keep the current text usable and name what cannot be established about past approval.

Read the task, existing requirements and relevant source before asking questions. Use the project's
workflow for ownership and handoffs. This procedure does not authorize implementation or require
a separate agent, a design approval ceremony or a new document for every task.

When an issue or its comments drive scope, use [issue history](references/issue-analysis.md).
For competing pages or revisions, use [specification history](references/specification-history.md).
Apply the same checks to supplied exports. Use only relevant fields from authorized sources.

Distinguish observed behavior, accepted requirements, assumptions and proposals. Code demonstrates
what happens today; it does not establish what the business intended. Link each material rule to its
source or mark it as proposed. Report conflicts rather than silently choosing an interpretation.

Produce the smallest useful analysis in the requested format:

- Goal, actors and included/excluded scope.
- Current and desired behavior, with concrete success and failure scenarios.
- Relevant business rules, state transitions, permissions, data and integration semantics.
- Observable acceptance criteria, including important exceptions and compatibility obligations.
- Sources, assumptions, unresolved decisions and verification limits.

For each material criterion, look for a plausible outcome that would pass it while violating the
requirement it checks. If you find one, revise the criterion so it rejects that outcome. When state
can change between an action and its result, specify which state the check should observe and when.

Include only fields that matter to the task. Separate functional behavior from technical design.
Describe required API/event semantics without creating a competing copy of the owning contract.
Do not invent performance, availability or retention targets; obtain them from an accepted source
or label them as proposals requiring a decision.

Resolve questions from available evidence first. Ask only for missing decisions that materially
affect scope, correctness or acceptance and are outside delegated authority. Preserve already
accepted decisions; continue independent analysis while a question remains open. Do not invent an
answer to a blocking business question or conduct a fixed interview when expectations are clear.

Use existing canonical requirements and glossary locations when authorized. Edit only requested
artifacts within allowed paths. Keep proposed changes visibly pending until accepted; do not replace
accepted rules with assumptions. A concise chat result is sufficient if no durable artifact is needed.

Return the analysis with its readiness limits. If implementation is requested, hand off criteria,
sources and open decisions; involve Architect only under the workflow's architectural trigger.
Otherwise finish with the analysis. Passing an implementation check cannot settle an unknown
business rule, and preparing a specification does not itself approve its proposals.
