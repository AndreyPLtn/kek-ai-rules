# Verify bounded access

Use the project's documented checks or [the standalone utility](../scripts/sources.py)
with Python 3.11+ from the receiving project root. Supply `--config` for a non-default file.
Run `check` for structure, `select --kind issue --area payments --operation read` with
the actual selectors for routing, and `doctor --source tasks` for local prerequisites.

For a permitted read, choose a known non-sensitive sample in the intended container.
Use the active client directly for a connector or `probe --source docs --resource sample.md`
for a local directory. A trusted external reader must be supplied by the operator.
Match the returned identity, revision and accessible portion. Check that a wrong area or
ambiguous key fails selection offline. Do not make a remote write to test read access.
A missing history operation leaves the current document usable. Report an incomplete or
unavailable check separately. Recheck affected bindings after changes.
