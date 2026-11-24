---
name: frontend-performance
description: Investigate and improve measured web loading, rendering or interaction performance. Use for slow screens, large bundles or regressions; skip speculative memoization and ordinary UI work without a performance concern.
---

# Improve frontend performance

Follow the project's UI policy, source ownership and requested mode. An audit returns evidence and
priorities; implementation changes only authorized scope. No framework or profiling tool is required.
Check installed versions and official docs for library-specific behavior.

Identify the affected route/action, dataset, browser/device/network conditions and expected target.
Use an existing target or label a proposed one; do not invent a performance budget. Reproduce the
slow path with available tools. Distinguish cold/warm load, server latency, transfer, parsing,
rendering and interaction delay rather than guessing from a file's size.

Record a representative baseline and natural variation. Inspect waterfalls, expensive work, request
duplication, images/fonts, layout shifts, large collections or excessive updates where evidence points.
A profiler screenshot or one synthetic score alone does not establish user-visible benefit.

Compare a local fix with caching, memoization, virtualization or dependencies. Preserve freshness,
cancellation, accessibility, focus, layout and the task. A faster empty screen, hidden content or stale
data is not an optimization. An arbitrary item count does not force virtualization.

For React, inspect real render/update ownership and library/compiler behavior before adding memoization
or Context layers. Other stacks use their actual lifecycle and tools. Avoid incidental API migrations
or architecture rewrites. Shared changes need representative consumer verification.

Repeat the affected measurement under comparable conditions and report variation and limits. Check
the feature still works through `verify-ui` and relevant behavior tests. Separate lab evidence from
field data and predicted improvement when measurement is unavailable. Report the baseline, cause,
changes, comparison and correctness checks. External rule catalogs are investigation leads, not
proof that a bottleneck is present.
