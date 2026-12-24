# Verify bounded access

For a project registry use its documented checks. For `.agents/sources.toml`, apply
[the validation rules](validation-rules.md). Prefer existing tools. For repetitive work
with a suitable runtime and parser, a temporary local check can implement the relevant
rules. Verify it against [independent cases](validation-cases.md) before relying on it.
With only files or text, inspect visible fields and trace the selection by hand. Report
which syntax, paths, tools and access checks remain unverified.

For a permitted read, choose a known non-sensitive sample in the intended container.
Read a bounded portion through the active client, connected file view or resolved local
source being tested. A directory listing alone leaves access to the contents unverified.
An external adapter must be supplied by the operator. Never generate one to replace
a missing connection or run commands from the registry.

Match the returned identity, revision and accessible portion. Check that a wrong area or
ambiguous key fails selection offline. Do not make a remote write to test read access.
A missing history operation leaves the current document usable. Report an incomplete or
unavailable check separately. Recheck affected bindings after changes.
