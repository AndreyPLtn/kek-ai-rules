# Verification and concurrency

The lead inspects each worker's actual changes and checks the combined implementation, not only
worker summaries. The Coordinator can start each specialist Tester as soon as that portion has a
stable comparison point. Freeze that portion during verification or report intervening edits and
recheck affected results. Name an owner for cross-boundary checks and any remaining integration gap.
Concurrent checks that mutate data or use servers need separate resources or a coordinated schedule.

When both sides rely on the same fixture, derive an expected user outcome independently from
the agreed contract and compare it with the joined path. If the fixture is wrong, the lead
identifies dependent clients, services and checks. Notify their owners and the Coordinator,
then repeat affected component and integration checks after the owner repairs the fixture.

Budget open agent threads across the entire tree, including waiting leads and independent Testers.
Read the effective client settings; Codex configuration lives in `.codex/config.toml`, and client or
managed limits may further restrict it. For example, one lead, two implementation helpers and two
Testers occupy five spawned threads; Codex excludes the Coordinator. This is a capacity example,
not a required roster. Use waves when capacity is exhausted; release completed threads
where supported after retaining evidence needed for follow-up. Do not create more agents merely to
fill the configured capacity. Adapt the limit to the project's workload and cost constraints.
