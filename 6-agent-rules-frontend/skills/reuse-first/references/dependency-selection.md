# Choose a dependency or implement locally

Start with the operation and constraints that could rule out a candidate. For example, a client
that buffers the whole response cannot satisfy a streaming requirement. Use the project's runtime,
deployment, compatibility and testing requirements.

1. Check the existing project interface, callers and adapters. Look for an equivalent operation
   under other names. Then check the standard library, framework and platform already in use.
2. Read the affected package's manifest, resolved versions and actual imports. Distinguish a
   supported direct dependency from a transitive package that happens to be installed. Verify
   that the chosen API is available in the target environment.
3. If a gap remains, compare maintained options using authorized primary sources for the relevant
   version. Check only material trade-offs such as support, licensing, dependency footprint,
   failure handling and compatibility. Account for protocol behavior a short custom implementation
   would have to maintain. Avoid installing candidates just to compare them.
4. Recommend a fit and explain the decisive constraint or cost. A small local implementation
   can be appropriate when available packages leave a gap or impose disproportionate costs.
   Name unavailable evidence that could change the choice.

When implementation is requested, follow the project's dependency and lockfile conventions.
Keep changes with the consuming package. Exercise the affected caller, including a relevant
failure case. Report the versions checked and any unresolved compatibility assumptions.
