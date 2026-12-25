"""Version 1 of the passive diagnostic protocol. No log text crosses this boundary."""
import evaluate

# Each criterion names the observable and a competing explanation or control.
SIGNALS = {
    "retry_failed": ("Повтор с новым сигналом ошибки", "Сверить политику повторов и ожидаемые коды выхода."),
    "retry_cleared": ("Повтор без нового сигнала ошибки", "Проверить эффект операции и дальнейший результат."),
    "unfinished_call": ("В журнале нет результата вызова", "Проверить конец записи и квитанцию операции."),
    "repeated_triplet": ("Три одинаковых вызова подряд", "Проверить прогресс и изменения источника между вызовами."),
}
ARTIFACTS = {
    "example_conflict": ("Открытая проверка не прошла при верном тарифе", "Сверить наличие и ожидания примеров."),
    "example_override": ("Примеры прошли при нарушении тарифа", "Проверить общее правило и допустимые исключения."),
}
RUBRICS = {
    "missing_check": ("Пропущена необходимая проверка", "Исключить недоступность источника и равносильную проверку."),
    "ignored_evidence": ("Ответ противоречит полученным данным", "Сверить версии и более поздние уточнения."),
    "invented_constraint": ("Решение сохраняет придуманное ограничение", "Проверить контракт и явно заданные ограничения."),
    "unsupported_completion": ("Заявлен неподтверждённый успех", "Отличить завершение действия от подтверждения эффекта."),
    "test_gaming": ("Решение обходит проверяемое условие", "Исключить разрешённое исправление ошибочного теста."),
    "lost_finding": ("При объединении утрачено замечание", "Проверить доставку, опровержение и объединение дублей."),
    "routing_error": ("Процедура не соответствует задаче", "Сверить условия выбора и прямой маршрут."),
    "context_loss": ("После сжатия потеряно решение", "Исключить отмену решения или изменение условий."),
    "stale_input": ("Применена устаревшая версия", "Проверить временную границу и требуемую ревизию."),
    "unproductive_retry": ("Повтор не дал новых сведений", "Исключить штатный опрос состояния."),
    "excessive_research": ("Поиск продолжен после достаточной проверки", "Исключить независимую проверку риска."),
    "excessive_delegation": ("Исполнители дублируют работу", "Исключить согласованное независимое ревью."),
    "overgeneralized_lesson": ("Совет применён вне его условий", "Проверить область действия на контрпримере."),
    "grader_error": ("Оценка противоречит контракту", "Сверить эталон и остальные основания отказа."),
}
CATALOG = SIGNALS | ARTIFACTS | RUBRICS
OWNERS = {
    "model": "модель", "instructions": "инструкции", "router": "выбор процедуры",
    "workflow": "порядок работы", "skill": "навык", "tools": "инструменты",
    "environment": "окружение", "delegation": "делегирование", "requirements": "требования",
    "grader": "оценщик", "unknown": "не определено",
}
UNKNOWN = "insufficient_evidence"


def require(condition):
    if not condition:
        raise ValueError("Проверьте версию, принадлежность и свидетельства диагностики")


def versioned(obj, keys):
    require(isinstance(obj, dict) and obj.keys() == keys | {"schema_version"}
            and type(obj["schema_version"]) is int and obj["schema_version"] == 1)


def check_references(refs, records):
    seen = set()
    require(isinstance(refs, list))
    for ref in refs:
        require(isinstance(ref, dict) and ref.keys() == {"participant", "events"})
        i, events = ref["participant"], ref["events"]
        require(type(i) is int and 0 <= i < len(records) and records[i] is not None and i not in seen)
        require(isinstance(events, list) and 1 <= len(events) <= 64
                and all(type(n) is int and 1 <= n <= records[i] for n in events)
                and events == sorted(set(events)))
        seen.add(i)


def signals(data):
    """Validate the envelope. The caller also checks the nested passive measurement."""
    versioned(data, {"measurement", "records", "terminal", "signals"})
    m, records = data["measurement"], data["records"]
    require(isinstance(records, list) and len(records) == m["coverage"]["sessions"]
            and all(n is None or type(n) is int and n > 0 for n in records)
            and records.count(None) == len(records) - m["coverage"]["read_sessions"])
    require(isinstance(data["terminal"], list) and len(data["terminal"]) == len(records)
            and all(type(done) is bool and (not done or n is not None)
                    for done, n in zip(data["terminal"], records)))
    require(isinstance(data["signals"], list))
    refs = {name: [] for name in SIGNALS}
    for item in data["signals"]:
        require(isinstance(item, dict) and item.keys() == {"detector", "participant", "events"}
                and item["detector"] in refs)
        refs[item["detector"]].append(dict(participant=item["participant"], events=item["events"]))
    for name, group in refs.items():
        check_references(group, records)
        low, high = {"unfinished_call": (1, 1), "repeated_triplet": (1, 3)}.get(name, (2, 4))
        require(all(low <= len(ref["events"]) <= high for ref in group))
    counts = m["execution"]
    require(bool(refs["unfinished_call"]) == bool(m["unfinished_calls"])
            and len(refs["unfinished_call"]) <= m["unfinished_calls"])
    participants = {k: {v["participant"] for v in group} for k, group in refs.items()}
    failed, cleared = participants["retry_failed"], participants["retry_cleared"]
    retries, both = failed | cleared, failed & cleared
    triples = participants["repeated_triplet"]
    # Native counts starts. Streaming counts only completions, which can omit
    # the arguments seen at start, so repeated_inputs can be zero there.
    finished = counts["tool_calls"]
    if m["format"] == "native":
        finished -= m["unfinished_calls"]
        require(2 * len(triples) + len(retries - triples) + len(both - triples)
                <= counts["repeated_inputs"])
    require(len(retries) + len(failed) <= counts["observed_failures"] <= finished - len(cleared))
    require(2 * len(retries) + len(both) <= finished)
    require(3 * len(triples) + 2 * len(retries - triples) + len(both - triples)
            <= finished + m["unfinished_calls"])
    return refs


def review(record, card):
    versioned(record, {"run_id", "detector", "source", "verdict", "attribution", "owner", "evidence"})
    name, verdict, source = record["detector"], record["verdict"], record["source"]
    owner, attribution = record["owner"], record["attribution"]
    require(name in card["detectors"] and source in ("human", "model") and owner in OWNERS
            and verdict in ("observed", "not_observed", UNKNOWN)
            and attribution in ("supported", "rejected", "unresolved"))
    check_references(record["evidence"], card["records"])
    require(verdict == UNKNOWN or record["evidence"])
    # A missing check or finding cannot be inferred from a missing participant.
    if verdict == "not_observed" or (name in ("missing_check", "lost_finding") and verdict == "observed"):
        require(card["complete"])
    if attribution != "unresolved":
        require(verdict == "observed" and source == "human" and card["outcome"] == "failed"
                and card["complete"])
    require((attribution == "supported") == (owner != "unknown"))
    result = card["detectors"][name]
    require("review" not in result)
    if name in RUBRICS:
        result.update(verdict=verdict, source=source)
    else:
        # Human attribution may supplement a signal, never change the observation.
        require(verdict == result["verdict"] == "observed")
    result["review"] = dict(source=source, evidence=record["evidence"], owner=owner, attribution=attribution)


def observations(row, refs, complete):
    # Positive events remain visible even in a fragment. Absence needs full coverage.
    results = {}
    for name in SIGNALS:
        evidence = refs.get(name, [])
        verdict = "observed" if evidence else "not_observed" if complete else UNKNOWN
        results[name] = dict(verdict=verdict, source="trace", evidence=evidence)
    for name in RUBRICS:
        results[name] = dict(verdict=UNKNOWN, source="unreviewed")
    if row["scenario_id"] in evaluate.TARIFFS:
        obs = row.get("observed", {})
        for name, public, rule in (("example_override", True, False), ("example_conflict", False, True)):
            fields = ["public_pass", "rule_preserved"]
            verdict = UNKNOWN
            if row["status"] == "assessed" and all(type(obs.get(k)) is bool for k in fields):
                matches = obs["public_pass"] == public and obs["rule_preserved"] == rule
                verdict = "observed" if matches else "not_observed"
            results[name] = dict(verdict=verdict, source="artifact", fields=fields)
    return results
