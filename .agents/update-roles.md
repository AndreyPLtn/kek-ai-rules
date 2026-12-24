# Update roles and their consumers

Use the [role catalog](../stores/roles/README.md) to find the source and the profiles that ship it.
The profile numbers are generated from [profile recipes](../stores/recipes/README.md). The receiving project uses its own role files and client adapters.

## Update an existing role

1. Compare the source and installed copies before editing. Inspect the worktree and any pending
   changes to role files, Codex adapters and Claude aliases. When the source has already changed,
   compare each copy with the previous source revision to distinguish an intended update from a
   profile edit. Reconcile differences at their owner before copying. Keep a specialization's
   routing and responsibilities in that profile's workflow or extension.
2. Edit `stores/roles/<name>/ROLE.md`. Keep the frontmatter name and description consistent with
   the role's purpose. Update the Russian overview and catalog entry if the purpose changes.
3. Inspect `make ai-diff` and reconcile any local changes before running `make ai-sync`.
   Confirm the generated `.agents/roles/<name>.md`, the Codex name, description and
   [loader](../tools/collection/catalog.py), and the relative Claude alias
   `.claude/agents/<name>.md -> ../../.agents/roles/<name>.md` in each consumer.
   Keep project overrides in receiving projects.

## Add, remove or rename a role or consumer

Edit `roles` in the relevant `stores/recipes/<slug>/profile.toml` files. For a new role,
add its catalog row with `—` in the generated column. Check incoming references, routing,
profile extensions and role dependencies. For a rename or removal, review the old files
and pending edits individually. Sync never removes obsolete paths. Reconcile those paths
explicitly, then sync and inspect generated role counts.

Run `python3 stores/roles/check.py` from the collection root. It checks catalog membership, role
copies and both adapters. For packaging changes, copy each affected profile including hidden files
and relative symlinks to an isolated directory and resolve its role instructions there. Follow the
[collection verification rules](../AGENTS.md#verify-the-change) for routing or behavior changes.
