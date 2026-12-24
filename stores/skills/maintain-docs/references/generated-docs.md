# Maintain generated documentation

Identify the owner of the source and each derived output. Use the project's existing commands.
When designing generation, expose these separate operations where useful.

| Operation | Observable result |
| --- | --- |
| list | Enumerate the exact managed outputs by domain |
| check | Recompute and identify drift, missing inputs or unsupported claims without writing |
| diff | Show proposed changes without refreshing artifacts |
| generate | Write only changed, registered outputs in the selected scope |

Build and validate the selected outputs before publishing. Report unexpected files in managed
directories and preserve them. Reject unsafe paths and links. Keep private reports, checkpoints,
credentials and session data outside shared inputs. Use deterministic ordering and stable IDs.

A changed source anchor calls for checking the claim again, including new conditions, alternate
routes and both ends of the relationship. Replacing a literal URL with a variable can hide an
additional endpoint even when the previous route still works. Review the rendered result.

Exercise missing evidence, drift, wrong direction, first generation and a repeat on unchanged
inputs in a disposable copy. Check before generation in CI. Keep a check failure visible until
the source, mapping or output is reconciled. A skipped domain provides no verification there.
