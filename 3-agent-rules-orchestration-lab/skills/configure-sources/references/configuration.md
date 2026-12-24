# Map the requested source

For an authorized connection change use the client's supported settings and existing
credential mechanism. Preserve unrelated connections. If a personal login is required,
leave that step to the operator. Finish independent mapping work when in scope.

If a registry is useful, edit `.agents/sources.toml` at its owner. Start with only needed
entries from `.agents/sources.example.toml`. See the project guide `dev_doc/sources.md` for
the schema. Each `[sources.<alias>]` has `kind`, `area`, `provider` and `via`. For `local` use
a relative `path` from the registry directory. Otherwise use a logical `container` and a
connection like `mcp:team`. Keep commands, tokens and personal settings out of this file.

For a file view backed by a service, keep that service's `provider` and `container`.
Use the actual connection in `via`. If it cannot be represented, report the gap.
Reserve `local` for project files and offline exports.

Use `authority` only for facts the project assigns to this source. Record verified read
operations in `operations` if useful. An omitted list leaves capabilities unknown. Link a
review to its code alias via `related_source` when established. Separate instances with
distinct aliases. Never replace an unrelated source to resolve an ownership conflict.
