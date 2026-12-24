# Test a review claim

For a suspected defect, look for evidence that would make it false before reporting it.

- Start with one supported input, state, event order or configuration. Trace a real entry point
  through validation, guards and defaults to the observable effect. Check upstream normalization
  and downstream recovery. A local missing guard alone proves little.
- Compare the same case at the base and head against the owning contract. Check an intentional
  behavior change against the accepted decision. A latent bug newly exposed by a changed caller
  needs both locations. If attribution is unknown, name the missing comparison.
- For a missing requirement, check alternative implementations, delegation, flags, rollout scope
  and actual consumers. Cite the accepted criterion and where its effect should be visible.
  Mark a partial snapshot or unresolved product decision as a gap when it prevents a conclusion.
- For a material boundary, contrast the failure with a valid operation that must still work.
  Identify the narrowest check distinguishing them. Separate reasoning from executed results.
- Retain the finding only if a trigger, violated expectation and consequence survive the countercheck.
  Discard refuted claims. State what evidence would settle a material uncertainty. Repetition,
  confidence scores and agreement between reviewers cannot replace evidence.
