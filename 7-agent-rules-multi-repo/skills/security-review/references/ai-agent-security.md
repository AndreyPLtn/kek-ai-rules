# Check agent and tool boundaries

Identify the trusted version of the review instructions and the candidate being inspected.
Account for settings, skill discovery and hooks that the host may load before the task.
If the candidate already controls the review, report the limitation and use a clean trusted
context before relying on its conclusions. Do not activate the candidate to inspect it.

For each relevant action compare the task, permitted recipient, resource and operation with
the tool request and its actual enforcement. Check whether a comment, document or tool reply
can change the authorized scope. Distinguish a quoted example from a live instruction.

Check the applicable client configuration, tool server and child process separately. Account
for supported alternate launchers and inherited permissions. If a rule does not match, establish
the applicable default or leave the outcome unknown. Describe credential scope without reading
values. State who can change each protection. A role description, a tool declaration or an
example configuration alone cannot establish effective permissions.
