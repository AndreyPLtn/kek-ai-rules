---
name: frontend-performance
description: Diagnose web loading, rendering or interaction delays for a specific performance complaint, an observed performance regression or a requested performance audit.
---

# Improve frontend performance

Follow the project's UI policy, source ownership and requested mode. An audit returns evidence and
priorities; implementation changes only authorized scope. No framework or profiling tool is required.
Check installed versions and official docs for library-specific behavior.

Identify the affected route/action, dataset, browser/device/network conditions and expected target.
Use an existing target or label a proposed one; do not invent a performance budget. Reproduce the
slow path with available tools. Distinguish cold/warm load, server latency, transfer, parsing,
rendering and interaction delay rather than guessing from a file's size.

Record a baseline over several runs. Pair one user-visible time with a signal that could explain it,
such as input to current results and main-thread filtering time. Read the matching symptom in
[diagnostics](references/diagnostics.md) to choose a measurement that distinguishes plausible causes.

Compare a local fix with caching, memoization, virtualization or dependencies. Preserve freshness,
cancellation, accessibility, focus, layout and the task. A faster empty screen, hidden content or stale
data is not an optimization. An arbitrary item count does not force virtualization.

After a change, repeat the same action several times on comparable builds, data, device and network
conditions. Report both measures before and after, their spread and the outcome of the affected
user path. Use `verify-ui` and relevant behavior tests. Check representative consumers of shared
changes.
If the difference falls within run-to-run variation, report it as inconclusive. Distinguish local
measurements from field data. If measurement is unavailable, give the hypothesis and the observation
that would confirm or rule it out.
