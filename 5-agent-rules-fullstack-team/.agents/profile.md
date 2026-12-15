# Fullstack team profile

These extensions refine the shared workflow only for authorized work that benefits from splitting.

## Specializations

Use only the specializations needed by the task. These refine Developer or Tester responsibilities;
they do not prescribe a stack, repository layout, commands, transport or separate deployments.

- `developer-frontend`: implement assigned user-facing behavior and client integration against the
  agreed contract, including relevant UI states and accessibility requirements.
- `developer-backend`: implement assigned server behavior against the agreed contract, including
  relevant validation, authorization, data invariants and failure handling.
- `tester-frontend`: independently verify assigned user-facing behavior, relevant UI states,
  accessibility requirements and client contract handling.
- `tester-backend`: independently verify assigned server contracts, relevant validation,
  authorization, data invariants and failure behavior.

Each specialist reads the owning source and documentation, uses the project's actual tools, and
follows the base role's edit limits and return loop. Testing specialists may add coverage only in
assigned paths; they do not fix production. Frontend/backend names do not imply physical directories.
Keep `developer` and `tester` available for other domains, small tasks and integration work.

## Conditional team procedures

Keep local work on the general route. For an authorized split, the Coordinator assigns one
implementation lead and retains independent verification. Before assigning workers read
[delegation and handoffs](team/delegation.md), [ownership](team/ownership.md) and
[verification and capacity](team/integration.md). Delegates read the procedures relevant to
their assignment. Only an explicitly assigned level-1 Developer lead may delegate implementation.

For a joined change, even without a split, identify the integration owner and use
[verify-integration](../skills/verify-integration/SKILL.md). For independent acceptance assign
one Tester to check the joined path. Separate component passes leave that check open.
