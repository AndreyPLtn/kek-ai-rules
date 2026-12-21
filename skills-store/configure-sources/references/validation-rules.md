# Validate a source mapping

Use for the built-in TOML format. Apply the project's own schema to other registries.
Keep validation offline until a specific read is authorized.

1. Use the specified file or `.agents/sources.toml`. A missing default means no registry.
   Report a missing explicit file. Ignore examples. Check UTF-8 and TOML with an available
   parser that rejects duplicate keys. Text inspection alone cannot establish parse success.
2. Require only a nonempty `sources` table of named tables. Use the fields and operation
   matrix in `dev_doc/sources.md`. Reject unknown fields. Each alias, `kind`, `area`,
   `provider` and every entry of the optional, duplicate-free `authority` and `operations`
   lists must match `[a-z][a-z0-9_-]*`. Check the kind and its allowed operations.
3. Require `via`. For `local`, require a relative `path` and no `container`. Resolve links
   from the registry directory. Its parent is the project root for a registry in `.agents`,
   otherwise the registry directory is the root. Reject linked registry files, a linked
   `.agents` and targets outside the root. Before reading a sample, resolve its relative
   path inside the selected source. If containment is uncertain, skip the read.
4. For external sources require `via` matching `(mcp|plugin|cli|api):[A-Za-z0-9_][A-Za-z0-9_.-]*`
   and a logical `container` without `:`, `?`, `@`, `&` or `=`. Omit `path`. Paths and
   containers must be nonempty, printable and free of surrounding whitespace.
5. Each (area, authority) pair has at most one owner. Only a review can declare
   `related_source`, which must name an existing code source.
6. Match all specified identity fields (alias, kind, area, authority) before checking
   the operation. Zero matches means `unmapped`, multiple means `ambiguous`. Stop there.
   An operation outside the kind or excluded by a supplied list is `unsupported`.
   An omitted list means `unknown`. An explicit permitted read can establish actual access.
   Never switch targets on a failed check.

Report the alias, violated rule or missing evidence, selection and actual read outcome
separately. Do not copy secret values into diagnostics.
