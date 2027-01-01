"""Reconcile the supplemental 14B telecom runs without updating scored tables."""

from collections import Counter
import json
import re


def check(ok, label):
    if not ok:
        raise ValueError("14B τ² retest: " + label)


def counts(*values):
    return all(type(v) is int and v >= 0 for v in values)


def verify_runs(a, old, reference, protocol):
    cfg, h = a["config"], a["history"]
    check(
        a["schema"] == 1
        and a["model"] == "14b"
        and a["scores_changed"] is False
        and cfg["same_device"] is True
        and cfg["chip"] == "910B2"
        and cfg["dtype"] == "fp16"
        and cfg["tp"] == cfg["concurrency"] == cfg["trials"] == protocol["trials"] == 1
        and cfg["temperature"] == 0
        and cfg["tau_revision"] == protocol["revision"]
        and protocol["native"] == "ALL"
        and re.fullmatch("[a-f0-9]{64}", cfg["image30"])
        and cfg["original_context"] * cfg["yarn_factor"] == cfg["declared_context30"]
        and cfg["original_context"] < cfg["max_model_len"] <= cfg["declared_context30"],
        "protocol or scope",
    )
    check(
        h["requests"]
        == h["reconstructed"]
        == h["matched"]
        == h["normalized"]
        == old["responses"]
        == reference["calls"] + reference["simulator_calls"]
        and 0 <= h["exact"] <= h["requests"]
        and old["raw_frames_saved"] is False,
        "historical receipt coverage",
    )
    for name in ("run18", "run30", "fixed18", "fixed30"):
        run = a[name]
        args = [
            run[k] for k in ("zero_bytes", "empty_objects", "invalid", "with_fields")
        ]
        check(
            counts(
                *args,
                run["requests"],
                run["inputs"],
                run["outputs"],
                run["events"],
                run["ids_verified"],
                run["calls"],
            )
            and sum(args) == run["calls"]
            and run["adapter"] is (name == "run18")
            and run["version"] == "0." + name[-2:] + ".0"
            and run["ids_verified"] == run["requests"] > 0
            and min(run["inputs"], run["outputs"]) >= run["requests"]
            # One response can carry multiple IDs in a single SSE event.
            and run["events"] >= 2 * run["requests"],
            name + " capture or counters",
        )
    r, s, f, g = (a[k] for k in ("run18", "run30", "fixed18", "fixed30"))
    check(
        r["requests"] == h["requests"]
        and r["calls"] == old["calls"]
        and [r["inputs"], r["outputs"]] == reference["server_tokens"]
        and r["zero_bytes"] == f["zero_bytes"] == old["empty_calls"]
        and r["with_fields"] == old["nonempty"]
        and f["requests"] == g["requests"] == old["empty_responses"]
        and f["inputs"] == g["inputs"]
        and f["calls"] == g["calls"]
        and f["with_fields"] == g["with_fields"] == f["calls"] - old["empty_calls"]
        and s["zero_bytes"] == s["invalid"] == g["zero_bytes"] == 0,
        "scored versus fixed-request counts",
    )
    swap = a["swap"]
    check(
        swap["no_adapter18"] == "JSONDecodeError"
        and swap["score18"] is None
        and swap["requests30"] == s["requests"]
        and swap["same_rewards30"] is True
        and swap["changed30"] == s["zero_bytes"],
        "offline adapter controls",
    )


def verify_tasks(a, reference):
    """Recompute each reward using only its active ALL criteria."""
    rows = a["tasks"]
    check(len(rows) == len(reference["task_rows"]), "task coverage")
    changed = []
    for i, (row, task) in enumerate(zip(rows, reference["task_rows"], strict=True), 1):
        check(
            row["episode"] == i
            and row["original"] == row["reward18"] == task[2]
            and row["messages18"] == task[3]
            and counts(row["zero18"], row["zero30"], row["objects30"])
            and row["objects30"] <= row["messages30"]
            and row["same_prompt"] is True
            and row["no_tools"] is True
            and row["first_token"] > 0,
            "episode order, baseline or first divergence",
        )
        for v in ("18", "30"):
            env, action = row["env" + v], row["action" + v]
            check(
                env in (0, 1)
                and action in (None, 0, 1)
                and type(row["transfer" + v]) is bool
                and (action is None or int(row["transfer" + v]) == action)
                and row["reward" + v] == env * (1 if action is None else action)
                and 0 < row["first_turn"] <= row["requests" + v] <= row["messages" + v],
                "ALL reward or call order",
            )
        check((row["action18"] is None) == (row["action30"] is None), "reward criteria")
        if row["reward18"] != row["reward30"]:
            changed.append(i)
            check(
                row["env18"] == row["env30"] == 1
                and row["transfer18"]
                and not row["transfer30"]
                and row["action30"] == 0,
                "changed reward and required transfer",
            )
    check(len(changed) == 1, "score change attribution")
    for v in ("18", "30"):
        for stem, field in (
            ("requests", "requests"),
            ("zero", "zero_bytes"),
            ("objects", "empty_objects"),
        ):
            if stem == "objects" and v == "18":
                continue
            check(
                sum(r[stem + v] for r in rows) == a["run" + v][field], "scored " + field
            )
    return [dict(**r, reward_delta=r["reward30"] - r["original"]) for r in rows]


def verify_calls(a, old):
    """Count a multi-tool response once for request-level statistics."""
    rows = a["calls"]
    tasks = a["tasks"]
    totals = Counter()
    requests = {}
    malformed = set()
    indices = {}
    last = (0, -1)
    for i, row in enumerate(rows, 1):
        ep, req, idx = row["episode"], row["request"], row["index"]
        check(
            row["id"] == i
            and counts(ep, req, idx, row["message"])
            and 1 <= ep <= len(tasks)
            and (req, idx) > last
            and 1 <= row["message"] <= tasks[ep - 1]["messages18"],
            "unique call order and episode",
        )
        last = (req, idx)
        start = sum(t["requests18"] for t in tasks[: ep - 1])
        check(
            start < req <= start + tasks[ep - 1]["requests18"]
            and row["role"] in ("assistant", "user")
            and row["error"] is (row["role"] == "assistant")
            and re.fullmatch("[a-z][a-z_]*", row["tool"])
            and (
                not row["error"]
                or (row["tool"] == old["tool"] and ep == old["episode"])
            ),
            "tool role or request range",
        )
        totals[ep] += 1
        shared = dict(
            (k, row[k])
            for k in (
                "episode",
                "message",
                "role",
                "same_output",
                "tokens18",
                "tokens30",
            )
        )
        check(
            requests.setdefault(req, shared) == shared
            and row["same_prompt"] is True
            and type(row["same_output"]) is bool
            and counts(row["tokens18"], row["tokens30"])
            and min(row["tokens18"], row["tokens30"]) > 0
            and (not row["same_output"] or row["tokens18"] == row["tokens30"]),
            "paired token evidence",
        )
        indices[req] = idx
        check(
            row["raw18"] == row["raw30"] == "empty_object"
            and row["missing18"] == 1
            and row["bytes18"] == 0
            and row["cpu18"] == "zero_bytes"
            and row["cpu30"] == row["stream30"]
            and counts(row["trailing"], row["bytes30"], row["fragments30"])
            and row["closed"] is (row["trailing"] == 0),
            "empty object and streamed arguments",
        )
        if row["closed"]:
            check(
                row["stream30"] == "empty_object"
                and row["bytes30"] == 2
                and 0 < row["fragments30"] <= row["bytes30"],
                "complete tag",
            )
        else:
            malformed.add(req)
            check(
                row["stream30"] == "invalid_json"
                and row["same_output"]
                and row["bytes30"] > row["trailing"]
                and 0 < row["fragments30"] <= row["bytes30"],
                "unclosed tag",
            )
    check(
        len(rows) == old["empty_calls"]
        and len(requests) == old["empty_responses"]
        and sum(i + 1 for i in indices.values()) == a["fixed18"]["calls"]
        and sum(r["error"] for r in rows) == old["agent_errors"]
        and len({r["tool"] for r in rows if not r["error"]})
        == old["parameterless_tools"]
        and all(totals[t["episode"]] == t["zero18"] for t in tasks),
        "historical call coverage",
    )
    for v in ("18", "30"):
        check(
            sum(r["tokens" + v] for r in requests.values())
            == a["fixed" + v]["outputs"],
            "fixed output tokens",
        )
    for row in rows:
        check(
            row["nonstream18"]
            == row["nonstream30"]
            == ("no_call" if row["request"] in malformed else "empty_object"),
            "full-response parser control",
        )
    fixed = a["fixed30"]
    check(
        sum(r["stream30"] == "empty_object" for r in rows) == fixed["empty_objects"]
        and sum(not r["closed"] for r in rows)
        == fixed["invalid"]
        == len(malformed)
        == 1,
        "fixed replay and parser exception",
    )
    n = indices[next(iter(malformed))] + 1
    check(
        a["control"]["insert_close_stream18"] == ["zero_bytes"] * n
        and a["control"]["insert_close_stream30"] == ["empty_object"] * n,
        "closing-tag control",
    )
    return rows


def followup(evidence, calls, upstream):
    """Join parser-only observations to the original response by call ID."""
    target = next(c for c in calls if not c["closed"])
    usable = target["tokens18"] - 1  # Remove EOS before varying chunk boundaries.
    steps = evidence["intervals"]
    check(
        evidence["schema"] == 1
        and evidence["model"] == "14b"
        and evidence["frontend"] == "python"
        and evidence["cpu_only"] is True
        and evidence["scores_changed"] is False
        and evidence["requests"] == len({c["request"] for c in calls})
        and evidence["targets"] == len(calls)
        and evidence["call"] == target["id"] == 53
        and evidence["response_tokens"] == target["tokens18"]
        and evidence["token_splits"] == usable - 1
        and steps == [1, 2, 3, 5, 8, 16, usable],
        "upstream replay scope and partition plan",
    )
    partitions = usable - 1 + len(steps)
    missed = sum(c["nonstream18"] == "no_call" for c in calls)
    rows = []
    for run in evidence["runs"]:
        kind = run["kind"]
        candidate = kind == "candidate"
        pr, ref = run["pr"], run["ref"]
        check(
            re.fullmatch("[0-9a-f]{40}", run["revision"])
            and re.fullmatch("[0-9a-f]{40}", run["parser_blob"])
            and (
                (candidate and type(pr) is int and pr > 0 and ref == f"#{pr}")
                or (
                    pr is None
                    and run["parser_blob"] == upstream["hermes_blob"]
                    and (
                        (kind == "main" and ref == "main")
                        or (
                            kind == "stable"
                            and ref == "v" + upstream["stable"]
                            and run["revision"] == upstream["stable_commit"]
                        )
                    )
                )
            ),
            "Hermes parser provenance",
        )
        check(
            counts(
                *(
                    run[k]
                    for k in (
                        "stream_empty",
                        "stream_invalid",
                        "nonstream_empty",
                        "nonstream_missing",
                        "chunks_ok",
                        "chunks_invalid",
                        "bytes53",
                    )
                )
            )
            and run["stream_empty"] + run["stream_invalid"] == len(calls)
            and run["nonstream_empty"] + run["nonstream_missing"] == len(calls)
            and run["nonstream_missing"] == missed
            and run["chunks_ok"] + run["chunks_invalid"] == partitions,
            "Hermes replay denominators",
        )
        # In this snapshot the candidates stop at the end of the arguments
        # even for the malformed outer object. That is not validation of the call.
        check(
            run["bytes53"] == (len(b"{}") if candidate else target["bytes30"])
            and run["stream_invalid"] == (0 if candidate else 1)
            and run["chunks_ok"] == (partitions if candidate else 0)
            and run["synthetic"]
            == run["malformed_outer"]
            == ("empty" if candidate else "invalid"),
            "Hermes boundary and malformed-outer controls",
        )
        rows.append(
            dict(
                date=evidence["date"],
                model=evidence["model"],
                frontend=evidence["frontend"],
                cpu_only=evidence["cpu_only"],
                call=evidence["call"],
                request=target["request"],
                tool=target["tool"],
                requests=evidence["requests"],
                targets=len(calls),
                response_tokens=evidence["response_tokens"],
                non_eos_tokens=usable,
                token_splits=usable - 1,
                intervals=json.dumps(steps, separators=(",", ":")),
                partitions=partitions,
                **run,
            )
        )
    check(
        Counter(r["kind"] for r in rows) == {"main": 1, "stable": 1, "candidate": 2}
        and len({r["revision"] for r in rows})
        == len({r["ref"] for r in rows})
        == len(rows)
        and len({r["parser_blob"] for r in rows}) == len(rows) - 1,
        "distinct upstream runs",
    )
    return rows


def collect(data):
    doc = json.loads((data / "serving-coverage-v1.json").read_bytes())
    a = doc["tau14_retest"]
    old = doc["hermes_audit"]["tau"]
    reference = next(
        r
        for r in doc["specialist"]
        if (r["model"], r["dataset"]) == ("14b", "tau2-bench")
    )
    verify_runs(a, old, reference, doc["specialist_protocol"]["tau"])
    tasks = verify_tasks(a, reference)
    calls = verify_calls(a, old)
    result = {"tau14_tasks": tasks, "tau14_calls": calls}
    if "hermes_followup" in doc:
        result["hermes_followup"] = followup(
            doc["hermes_followup"], calls, doc["hermes_audit"]["upstream"]
        )
    return result
