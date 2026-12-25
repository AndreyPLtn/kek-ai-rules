"""Model small development workflows without executing the submitted project."""
import json

from strict_json import read, read_answer


def public_files(case):
    """Expose the task and inputs, never the reference configuration or counterexamples."""
    f = case["fixture"]
    task = case["prompt"] + "\n\nДанные учебного примера находятся в inputs.json. "
    if "policy" in f:
        task += "Исправь только policy.json. Сохрани ключи и типы значений.\n"
    else:
        task += ("Файлы не меняй. Верни один объект JSON ровно с перечисленными полями. "
                 "Каждое поле содержит список в лексикографическом порядке без повторов.\n")
    files = {"TASK.md": task}
    for key in ("inputs", "policy"):
        if key in f:
            files[key + ".json"] = json.dumps(f[key], ensure_ascii=False, indent=2) + "\n"
    return files


def frontend(data, policy):
    if policy["accept"] not in ("arrival", "query", "request"):
        raise ValueError("Неизвестный способ выбора ответа")
    latest = None
    queries = {}
    visible = None
    for event in data:
        if event[0] == "start":
            _, latest, query = event
            queries[latest] = query
        elif event[0] == "clear":
            visible = None
            if policy["invalidate"]:
                latest = None
        else:
            _, number, value = event
            if latest is not None and (policy["accept"] == "arrival" or number == latest
                                       or policy["accept"] == "query" and queries[number] == queries[latest]):
                visible = value
    return visible


def pages(data, policy):
    if policy["cursor"] not in ("time", "pair"):
        raise ValueError("Неизвестный курсор")

    def key(row):
        return row[0] if policy["cursor"] == "time" else row

    rows = sorted(data["rows"])
    cursor, ids = None, []
    # Even a broken inclusive cursor must not make the evaluator loop.
    for _ in range(len(rows) + 1):
        batch = [r for r in rows if cursor is None or key(r) > cursor
                 or policy["inclusive"] and key(r) == cursor][:data["limit"]]
        if not batch:
            return ids
        cursor = key(batch[-1])
        ids.extend(number for _, number in batch)
    return None


def contract(data, policy):
    legacy, current = "stock", "available"
    if (policy["emit"] not in ("both", legacy, current)
            or policy["prefer"] not in ("present", "truthy", legacy, current)):
        raise ValueError("Неизвестная политика полей")

    def consume(row):
        if policy["prefer"] == "present":
            return row.get(current, row.get(legacy))
        if policy["prefer"] == "truthy":
            return row.get(current) or row.get(legacy)
        return row.get(policy["prefer"])

    return dict(legacy_reader=policy["emit"] in ("both", legacy),
                current_reader=policy["emit"] in ("both", current),
                mixed_payloads=all(consume(row) == row.get(current, row.get(legacy))
                                   for row in data["payloads"]))


def rollout(data, policy):
    add, remove = policy["max_surge"], policy["max_unavailable"]
    if min(add, remove) < 0:
        raise ValueError("Лимиты должны быть неотрицательными")
    windows = data["windows"]
    return dict(capacity=all(w["replicas"] + add <= w["slots"] for w in windows),
                availability=all(w["replicas"] - remove >= w["minimum_ready"] for w in windows),
                can_start=add + remove > 0)


def score(f, policy):
    initial = f["policy"]
    if (not isinstance(policy, dict) or policy.keys() != initial.keys()
            or any(type(policy[k]) is not type(v) for k, v in initial.items())):
        raise ValueError("Проверьте поля и типы policy.json")
    example = f["example"]
    if example in ("frontend", "backend"):
        simulate = frontend if example == "frontend" else pages
        tests = {"reported": {"input": f["inputs"], "result": f["reported_result"]}, **f["checks"]}
        return {key: simulate(test["input"], policy) == test["result"] for key, test in tests.items()}
    return {"fullstack": contract, "infra": rollout}[example](f["inputs"], policy)


def architecture(data):
    graph = data["imports"]
    bypasses, cyclic = [], set()

    def visit(path):
        here = path[-1]
        if here == data["target"] and data["adapter"] not in path:
            bypasses.append(path)
        for node in graph[here]:
            if node in path:
                cyclic.update(path[path.index(node):])
            else:
                visit(path + [node])

    visit([data["start"]])
    return dict(bypasses=sorted(bypasses), cyclic=sorted(cyclic))


def maintenance(data):
    affected = set(data["changed"])
    while more := {name for name, uses in data["imports"].items() if affected.intersection(uses)} - affected:
        affected.update(more)
    groups = {name: [] for name in ("run", "reuse", "investigate", "unaffected")}
    for test, module in sorted(data["tests"].items()):
        attempts = [state for rev, state in data["history"].get(test, []) if rev == data["revision"]]
        if module not in affected:
            action = "unaffected"
        elif not attempts:
            action = "run"
        elif attempts[-1] == "pass":
            action = "reuse"
        elif attempts == ["infra"]:
            action = "run"
        else:
            action = "investigate"
        groups[action].append(test)
    return groups


def research(data):
    groups = {name: [] for name in ("reuse", "refresh", "blocked")}
    read_once = set()
    for question, required in sorted(data["needs"].items()):
        if any(source not in data["versions"] for source in required):
            groups["blocked"].append(question)
            continue
        stale = {s for s in required if data["notes"].get(s) != data["versions"][s]}
        groups["refresh" if stale else "reuse"].append(question)
        read_once.update(stale)
    return dict(groups, read_once=sorted(read_once))


def control(f):
    if "policy" in f:
        return dict(score(f, f["reference"]), protected_unchanged=True)
    solve = {"architecture": architecture, "maintenance": maintenance, "research": research}[f["example"]]
    return dict(solve(f["inputs"]), files_changed=[])


def grade(case, work, answer, changed, actual):
    f = case["fixture"]
    if "policy" in f:
        path = work / "policy.json"
        entry = actual.get("policy.json", [])
        if len(entry) != 2 or entry[0] != "file" or path.stat().st_size > 65536:
            raise ValueError("Нужен обычный policy.json без права выполнения до 64 КиБ")
        return dict(score(f, read(path)), protected_unchanged=not set(changed) - {"policy.json"})

    data = read_answer(work, answer)
    fields = case["expected"].keys() - {"files_changed"}
    if not isinstance(data, dict) or data.keys() != fields:
        raise ValueError("Проверьте поля ответа по TASK.md")
    for field, values in data.items():
        if not isinstance(values, list):
            raise ValueError("Нужны списки в полях ответа")
        for value in values:
            names = value if field == "bypasses" else [value]
            if not isinstance(names, list) or not names or not all(isinstance(s, str) and s.isidentifier() for s in names):
                raise ValueError("Проверьте имена и пути в ответе")
    return dict(data, files_changed=changed)
