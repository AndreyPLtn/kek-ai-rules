# Generate an architecture view from project sources

Choose one question for the first view. For example, “Which internal packages declare a
dependency on another internal package?” Define the direction and meaning of the arrow.
For this question, `A → B` means A lists B in the manifest's dependency field for the
chosen scope. A view of modules selected by a profile would use the project's registry
and configuration parser. A claim about a service call needs evidence from the client
implementation. Keep ownership and decision rationale in the owner's document.

## Build one view

Read each fact from the source the project already maintains. Reuse its discovery code
or parser where available. Derive stable component IDs from project identifiers so
display names and input order can change without breaking links. Collect the components
and typed, directed relationships for one context. Use the project's own rule for which
references are internal. Report a missing internal target before filtering external
dependencies. Validate both ends of each relationship and the component IDs in the context.

Render the requested format from that model in a deterministic order. A Mermaid diagram in
Markdown can serve readers browsing the repository. If the project needs DocHub, generate a
root manifest whose imports resolve to the components and context, then open that context
in the chosen portal version. If both views are requested, render both from the same facts.

## Expose generation and verification

- Wire a generate operation to the project's usual command entry point. Limit its writes
  to the derived artifacts it owns.
- Give check a separate entry point. Recompute the expected artifacts in memory or a
  temporary directory, validate references and compare with the committed outputs on disk.
  A stale or missing output or an unresolved reference must produce a nonzero exit and
  identify the affected file or ID. Preserve the working tree on both success and failure.
- In CI, run check on the checkout before any generation or build step that could refresh
  those files. Add a snapshot build if a portal is required. A local Git hook is optional.

## Verify through the project's commands

Start from a passing check. In a fixture or disposable copy, change a real input using the
project's normal format. For the package view, add a dependency between two known packages.
Run check first and confirm it fails while preserving the stale output and the input edit.
Run generate, inspect the diff for the expected edge and its direction, then run check again.
A second generate on identical inputs must leave the output byte-for-byte unchanged.

Separately, exercise a reference to a missing component through an input understood by the
model. Verify that check fails and identifies the missing ID. Report the source edit, the
observed change in the view and the command that detected drift. For a portal, report the
build result and whether the context rendered in the browser.
