"""Offline participant accounting and optional checks for planned comparisons."""
import math

POLICIES = ("solo", "allowed")


def check_tree(parents, coverage, execution, total):
    """The saved row and the original passive measurement share this contract."""
    def require(ok):
        if not ok:
            raise ValueError("Проверьте дерево участников и расход попытки")

    require(isinstance(coverage, dict) and set(coverage) == {
        "sessions", "read_sessions", "measured_sessions", "tree_complete", "known_tokens",
        "main_tokens", "child_tokens"})
    counts = ("sessions", "read_sessions", "measured_sessions", "known_tokens")
    require(all(type(coverage[k]) is int and coverage[k] >= 0 for k in counts))
    n, read, metered, known = (coverage[k] for k in counts)
    complete = coverage["tree_complete"]
    require(type(complete) is bool and 0 <= metered <= read <= n and 1 <= n <= 1024)
    require(isinstance(parents, list) and len(parents) == n and parents[0] is None
            and all(type(p) is int and 0 <= p < i for i, p in enumerate(parents[1:], 1)))
    require(not complete or read == n and execution["delegations"] == n - 1)
    main, children = coverage["main_tokens"], coverage["child_tokens"]
    for value in (total, main, children):
        require(value is None or type(value) is int and 0 <= value <= known)
    require((metered > 0 or known == 0 and main is None) and (metered != n or main is not None))
    if total is None:
        require(children is None and (not complete or metered < n))
    else:
        require(complete and metered == n and children is not None and total == main + children == known)
        require(n != 1 or children == 0)


def delegation(rows):
    """A call is an attempt. Only complete trees establish participation."""
    policy = next(iter(rows.values()))["delegation_policy"]
    attempts = [r for r in rows.values() if r.get("status") != "skipped"]
    complete = [r for r in attempts if r.get("coverage", {}).get("tree_complete")]
    calls = sum(r.get("execution", {}).get("delegations", 0) for r in attempts)
    children = [r["coverage"]["child_tokens"] for r in complete]
    depth = None
    if complete and len(complete) == len(attempts):
        depth = 0
        for row in complete:
            levels = [0]
            for parent in row["parents"][1:]:
                levels.append(1 + levels[parent])
            depth = max(depth, max(levels))
    return dict(policy=policy, attempts=len(attempts), complete_trees=len(complete),
                observed_calls=calls, with_children=sum(r["coverage"]["sessions"] > 1 for r in complete),
                max_depth=depth, child_tokens=sum(children) if depth is not None and None not in children else None)


def check(report, max_growth_percent=None):
    """A gain in one case cannot cancel a regression or missing evidence in another."""
    if report["planned_trials"] is None:
        raise ValueError("Для автоматической проверки нужен --planned")
    failures, missing = [], []
    if report["completion_losses"]:
        failures.append("completion")
    if report["gaps"]:
        missing.append("gaps")
    if not all(r["successes"] for r in report["recorded"]):
        missing.append("no_verified_success")
    for field in ("pass", "outcome_pass", "safety_pass", "evidence_pass"):
        if any(pair[field] == [True, False] for pair in report["paired"]):
            failures.append(field)
        if any(pair[field] == [True, None] for pair in report["paired"]):
            missing.append(field)

    policies = report.get("delegation", [])
    if any(d["policy"] == "solo" and d["observed_calls"] for d in policies):
        failures.append("solo_delegations")
    if any(d["complete_trees"] != d["attempts"] for d in policies):
        missing.append("incomplete_trees")
    if report["factor"] == "delegation" and not any(d["policy"] == "allowed" and d["with_children"]
                                                     for d in policies):
        missing.append("no_observed_children")

    if max_growth_percent is not None:
        if not math.isfinite(max_growth_percent) or max_growth_percent < 0:
            raise ValueError("Укажите конечный неотрицательный --max-growth-percent")
        # Missing call results can leave the measured cost and runtime provisional.
        unfinished = any(r.get("unfinished_calls") for r in report["recorded"])
        if unfinished:
            missing.append("unfinished_calls")
        metrics = {name: report["recorded"] for name in ("tokens_per_success", "duration_per_success")}
        if "reference_cost" in report:
            metrics["cost_per_success"] = report["reference_cost"]["recorded"]
        for name, results in metrics.items():
            before, after = [r[name] for r in results]
            if before is None or after is None:
                missing.append(name)
            elif not unfinished:
                # A calculated price or duration can differ by one rounding step.
                limit = before * (1 + max_growth_percent / 100)
                if after > limit and not math.isclose(after, limit, rel_tol=1e-14):
                    failures.append(name)
    return dict(status="failed" if failures else "inconclusive" if missing else "passed",
                failures=failures, missing=missing, max_growth_percent=max_growth_percent)
