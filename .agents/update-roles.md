# Update roles and their consumers

Use the [role catalog](../roles-store/README.md) to find the source and the profiles that ship it.
Each catalog row links to the role's Russian overview and lists its profile numbers, separated by
commas. The receiving project uses its own role files and client adapters.

## Update an existing role

1. Compare the source and installed copies before editing. Inspect the worktree and any pending
   changes to role files, Codex adapters and Claude aliases. When the source has already changed,
   compare each copy with the previous source revision to distinguish an intended update from a
   profile edit. Reconcile differences at their owner before copying. Keep a specialization's
   routing and responsibilities in that profile's workflow or extension.
2. Edit `roles-store/<name>/ROLE.md`. Keep the frontmatter name and description consistent with
   the role's purpose. Update the Russian overview and catalog entry if the purpose changes.
3. Copy that file to `.agents/roles/<name>.md` in each listed profile. For example, from the
   collection root, after reviewing the diff for General's Architect, run
   `cp roles-store/architect/ROLE.md 2-agent-rules-general/.agents/roles/architect.md`.
   Match the name and description in each affected `.codex/agents/<name>.toml`. Its instructions
   must match the loader template in [the catalog check](tools/collection/catalog.py).
   The collection ships only the name, description and loader. Keep project overrides in
   receiving projects and preserve them when merging a profile.
   The relative Claude alias is `.claude/agents/<name>.md -> ../../.agents/roles/<name>.md`.

## Add, remove or rename a role or consumer

Update the catalog membership, the role file, both client paths and any incoming references in
each affected profile. Check the router, profile extension and role counts in `AGENTS_README.md`.
Include the files and skills that the role reads. For a rename or removal, inspect pending edits
and consumers before retiring the old path. Limit changes to the profiles that ship the role.

Run `python3 roles-store/check.py` from the collection root. It checks catalog membership, role
copies and both adapters. For packaging changes, copy each affected profile including hidden files
and relative symlinks to an isolated directory and resolve its role instructions there. Follow the
[collection verification rules](../AGENTS.md#verify-the-change) for routing or behavior changes.
