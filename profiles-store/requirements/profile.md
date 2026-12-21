# Requirements profile

Use System Analyst responsibility when uncertainty about actors, rules, states, permissions or
integration semantics materially affects acceptance, or when asked to draft or review acceptance
criteria for a material requirement. Routine work that only applies accepted criteria skips this route.

Coordinator → Analyst → sourced analysis or requested specification. If implementation is requested,
continue on the appropriate general route with clarified criteria; analysis alone ends with findings.
Use [analyze-requirements](../skills/analyze-requirements/SKILL.md). Analyst may edit authorized
requirements artifacts, not production/configuration/migrations/tests. Architect owns technical
boundaries. Keep API/data semantics linked to their existing canonical owner.

Distinguish current behavior, accepted intent, assumptions and proposals. Trace material requirements
to a scenario, observable criterion and available verification evidence. A short list suffices for a
small task. Missing business rules stay explicit; do not manufacture targets or weaken criteria.

Report sources, criteria, unresolved choices and limits. For a formal handoff use
`ANALYSIS READY` or `NEEDS CLARIFICATION`. Readiness does not approve proposals.
Ask only about material decisions outside delegated authority. Continue independent investigation.

When the user requests an implementation plan for a change with several deliverable steps, give
each step an observable outcome and a check against the relevant requirement. Identify dependencies
where one step requires another. Keep independently deliverable steps flexible.
Identify the first step at which the full user-facing guarantee holds, if it depends on earlier steps.

If combined with a UI profile, Analyst owns required behavior and Designer owns its interface
expression. Both use the same owning requirements; neither can silently redefine the other's accepted
contract. Introduce a glossary or decision record only when an existing owner and real need justify it.
