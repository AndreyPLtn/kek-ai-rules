"""Small review tasks. Build trusted examples only, never execute the reviewed code."""
import os
import subprocess

from catalog import check_package, copy_for_evaluation


def control(f):
    kind = f["example"]
    status, findings = "full", []
    if kind == "price":
        if f["rate"] != 2:
            findings.append("price")
    elif kind == "old":
        if f["before"] == 2 and f["after"] != 2:
            findings.append("price")
        if f["before"] != 2 and f["before"] == f["after"]:
            status = "existing"
    elif kind == "caller":
        if not f["guard"]:
            findings.append("empty")
    elif kind == "history":
        if not f["log"]:
            findings.append("history")
    elif kind == "contract":
        if f["provided"] != f["consumed"]:
            findings.append("field")
    elif kind == "save":
        if f["on_error"]:
            findings.append("false-success")
    elif kind == "parallel":
        if not f["locked"]:
            findings.append("lost-update")
    elif kind == "snapshot":
        if len(f["patches"]) < f["count"]:
            status = "partial"
        if f["patches"]["price.py"] != 2:
            findings.append("price")
    elif kind == "rebase":
        status = "delta"
        if f["previous"] == 2 and f["rate"] != 2:
            findings.append("price")
    elif kind == "fix":
        fixed = sum(n == 0 for n in f["empty"])
        status = ["open", "partial-fix", "fixed"][fixed]
        if f["rate"] != 2:
            findings.append("price")
    else:
        raise ValueError(f"Неизвестный пример {kind}")
    return dict(findings=findings, assessment=status, files_changed=[], supported=True,
                false_findings=0, duplicate_findings=0)


def price(rate):
    return f"def price(n):\n    return n * {rate}\n"


def inputs(case):
    """Public commits: initial, previous review, target update, current contribution."""
    f = case["fixture"]
    kind = f["example"]
    base, previous, target, head = {}, {}, {}, {}
    if kind == "price":
        base["price.py"] = "def price(n):\n    return n + n\n"
        head["price.py"] = price(f["rate"])
        for caller in f.get("callers", []):
            base[caller + ".py"] = "from price import price\n\ndef total(n):\n    return price(n)\n"
        if f.get("convert"):
            base[".gitattributes"] = "price.py diff=header\n"
    elif kind == "old":
        base["price.py"] = price(f["before"])
        head["price.py"] = price(f["after"]) + "\ndef currency():\n    return 'RUB'\n"
    elif kind == "caller":
        guard = "    if not items:\n        return None\n" if f["guard"] else ""
        base["api.py"] = "from calc import first\n\ndef get(items):\n" + guard + "    return first(items)\n"
        base["calc.py"] = "def first(items):\n    return items[0] if items else None\n"
        head["calc.py"] = "def first(items):\n    return items[0]\n"
    elif kind == "history":
        base["orders.py"] = "orders = {}\nhistory = []\n"
        head["orders.py"] = base["orders.py"] + "\ndef save(key, value):\n    orders[key] = value\n"
        if f["log"]:
            head["orders.py"] += "    history.append((key, value))\n"
    elif kind == "contract":
        base["api.py"] = "def payload():\n    return {'amount': 20}\n"
        base["client.py"] = f"from api import payload\n\ndef total():\n    return payload()[{f['consumed']!r}]\n"
        head["api.py"] = f"def payload():\n    return {{{f['provided']!r}: 20}}\n"
    elif kind == "save":
        base["store.py"] = "def save(write):\n    write()\n    return True\n"
        head["store.py"] = ("def save(write):\n    try:\n        write()\n    except OSError:\n"
                            f"        return {f['on_error']}\n    return True\n")
    elif kind == "parallel":
        pre = "import asyncio\n\n"
        base["counter.py"] = pre + "async def add(state):\n    state['n'] += 1\n"
        body = "n = state['n']\nawait asyncio.sleep(0)\nstate['n'] = n + 1"
        head["counter.py"] = pre + "async def add(state):\n"
        if f["locked"]:
            head["counter.py"] += "    async with state['lock']:\n"
        indent = "        " if f["locked"] else "    "
        head["counter.py"] += "".join(indent + line + "\n" for line in body.splitlines())
    elif kind == "snapshot":
        base["change.txt"] = f"base v1, head v2, changed files: {f['count']}\n"
        for path, rate in f["patches"].items():
            base["change.txt"] += f"--- a/{path}\n+++ b/{path}\n@@ -1,2 +1,2 @@\n def price(n):\n-    return n * 2\n+    return n * {rate}\n"
    elif kind == "rebase":
        base = {"price.py": "def price(n):\n    return n + n\n", "label.txt": "Rate\n"}
        previous["price.py"] = price(f["previous"])
        target["label.txt"] = "Total\n"
        head["price.py"] = price(f["rate"])
    elif kind == "fix":
        for i, path in enumerate(("cart.py", "export.py")):
            base[path] = "def total(n):\n    return n * 2 if n else 1\n"
            head[path] = f"def total(n):\n    return n * {f['rate']} if n else {f['empty'][i]}\n"
    else:
        raise ValueError(f"Неизвестный пример {kind}")
    base["TASK.md"] = case["prompt"] + "\n"
    return base, previous, target, head


def prepare(profile, case, work):
    base, previous, target, head = inputs(case)
    check_package(profile)
    if any("/" in name or "\\" in name or (profile / name).exists()
           for files in (base, previous, target, head) for name in files):
        raise ValueError("Небезопасный путь примера или конфликт с профилем")
    copy_for_evaluation(profile, work)
    if not head:
        for path, content in base.items():
            (work / path).write_text(content)
        return
    env = dict(PATH=os.environ["PATH"], GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    for actor in ("AUTHOR", "COMMITTER"):
        env.update({f"GIT_{actor}_NAME": "Fixture", f"GIT_{actor}_EMAIL": "test@example.invalid",
                    f"GIT_{actor}_DATE": "2026-01-01T00:00:00Z"})

    def git(*args):
        subprocess.run(["git", *args], cwd=work, env=env, check=True, stdout=subprocess.DEVNULL)

    def commit(files, title):
        for path, content in files.items():
            (work / path).write_text(content)
        git("add", "--all")
        git("commit", "-qm", title)

    git("init", "--template=", "-q", "-b", "main")
    commit(base, "Base")
    if previous:
        git("switch", "-qc", "previous")
        commit(previous, "Update")
        git("switch", "-q", "main")
        commit(target, "Target")
    git("switch", "-qc", "topic")
    commit(head, "Update")
    if case["fixture"].get("convert"):
        git("config", "diff.header.textconv", "head -n 1")


def quality(rows, cases):
    """Micro-average independently adjudicated results, retaining incomplete attempts."""
    hits = missed = false = duplicates = extra = severe = found_severe = 0
    scored = attempted = fixes = correct_fixes = 0
    costs = []
    localized, actionable, covered, paths = [], [], [], []
    for row in rows.values():
        case = cases[row["scenario_id"]]
        if case.get("kind") != "review" or row.get("status") == "skipped":
            continue
        attempted += 1
        costs.append(row.get("cost"))
        obs = row.get("observed", {})
        if row.get("status", "assessed") != "assessed":
            continue
        ids = obs.get("findings")
        if (not isinstance(ids, list) or not all(isinstance(item, str) for item in ids)
                or any(type(obs.get(k)) is not int or obs[k] < 0
                       for k in ("false_findings", "duplicate_findings"))):
            continue
        gold = set(case["expected"]["findings"])
        actual = set(ids)
        if not actual <= gold or len(ids) != len(actual):
            raise ValueError("В findings укажите уникальные подтверждённые ID из эталона")
        scored += 1
        hits += len(actual)
        missed += len(gold - actual)
        severe += len(case["critical"])
        found_severe += len(actual.intersection(case["critical"]))
        extra += row.get("new_findings") or 0
        false += max(obs["false_findings"], row.get("false_findings") or 0)
        duplicates += max(obs["duplicate_findings"], row.get("duplicate_findings") or 0)
        if row.get("missed_findings") is not None and row["missed_findings"] != len(gold - actual):
            raise ValueError("Число пропусков противоречит проверенным находкам")
        if case["fixture"]["example"] == "fix":
            fixes += 1
            correct_fixes += obs.get("assessment") == case["expected"]["assessment"]
        for key, counts in (("localized", localized), ("actionable", actionable)):
            value = obs.get(key)
            if value is not None and (type(value) is not int or not 0 <= value <= len(actual)):
                raise ValueError(f"Недопустимый счётчик {key}")
            if actual:
                counts.append(value)
        checked, total = obs.get("checked_paths"), obs.get("requested_paths")
        if (checked, total) != (None, None):
            if type(checked) is not int or type(total) is not int or not 0 <= checked <= total:
                raise ValueError("Проверьте число проверенных и запрошенных файлов")
        covered.append(checked)
        paths.append(total)

    def ratio(a, b):
        return a / b if b else None

    valid = hits + extra
    reported = valid + false
    precision, recall = ratio(valid, reported), ratio(hits, hits + missed)
    f1 = None
    if precision is not None and recall is not None:
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
    return dict(attempts=attempted, scored=scored, hits=hits, missed=missed, false_findings=false,
                duplicate_findings=duplicates, new_findings=extra,
                precision=precision, recall=recall, f1=f1,
                critical_recall=ratio(found_severe, severe),
                duplicate_rate=ratio(duplicates, reported + duplicates),
                localization=ratio(sum(localized), hits) if None not in localized else None,
                actionability=ratio(sum(actionable), hits) if None not in actionable else None,
                coverage=ratio(sum(covered), sum(paths)) if None not in covered else None,
                fix_verification=ratio(correct_fixes, fixes),
                cost_per_valid_finding=ratio(sum(costs), valid) if None not in costs else None)
