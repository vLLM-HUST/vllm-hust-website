"""Resolve historical serving placeholders without rewriting the original matrices."""

from collections import Counter
from datetime import datetime
import hashlib
import json
import math
import re

METRICS = (
    "request_throughput",
    "output_token_throughput",
    "total_token_throughput",
    "ttft_mean",
    "tpot_mean",
    "request_success_rate",
)
SOURCES = {
    "35b": "dataset_validation_qwen35_tp2_matrix.json",
    "14b": "dataset_validation_v1.b0.json",
}
REFERENCE = "dataset_validation_qwen35_tp2_ep_ctx32k_apcoff_inf_out256.json"
SPECIAL = {
    "hotpotqa-react-100",
    "syfi-coding-trace",
    "tau2-bench",
    "toolbench",
    "visionarena",
}
REPORT = "serving-coverage-v1.json"


def check(ok, label):
    if not ok:
        raise ValueError("Serving coverage: " + str(label))


def sig(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)


def measured(run):
    n, k, f = run["planned"], run["completed"], run["failed"]
    check(n == 200 and k > 0 and k + f == n and f >= 0, "request counts")
    check(
        run["client_exit"] == 0 and sig(run["input_sha256"]) and sig(run["raw_sha256"]),
        "receipt",
    )
    dt = (
        datetime.fromisoformat(run["end"]) - datetime.fromisoformat(run["start"])
    ).total_seconds()
    secs = run["seconds"]
    check(0 < secs <= dt + 1, "duration")
    # The client measures end-to-end time up to the final SSE usage record.
    # With equal output lengths the difference of the two means is sufficient.
    check(
        run["output_tokens"] == k * 256 and run["output_range"] == [256, 256],
        "fixed output",
    )
    requests = run["requests"]
    check(len(requests) == k, "per-request data")
    check(
        all(
            isinstance(t, int) and 0 < t <= 32768 - 256 and 0 < first <= secs
            for t, first in requests
        ),
        "input or timing",
    )
    check(
        run["counter_prompt"] == run["input_tokens"]
        and run["counter_generation"] == run["output_tokens"],
        "server counters",
    )
    inputs = sum(t for t, _ in requests)
    check(inputs == run["input_tokens"], "input count")
    first_ms = math.fsum(t for _, t in requests) * 1000 / k
    check(first_ms < run["mean_e2el_ms"] <= secs * 1000, "mean latency")
    result = (
        k / secs,
        k * 256 / secs,
        (inputs + k * 256) / secs,
        first_ms,
        (run["mean_e2el_ms"] - first_ms) / 255,
        k * 100 / n,
    )
    check(
        len(run["values"]) == len(result)
        and all(
            math.isclose(v, r, rel_tol=1e-9, abs_tol=1e-8)
            for v, r in zip(run["values"], result)
        ),
        "six client metrics",
    )
    return result


def collect(data, validation):
    record = json.loads((data / REPORT).read_bytes())
    check(
        record["schema"] == "serving-coverage/v1"
        and tuple(record["metrics"]) == METRICS,
        "schema",
    )
    lookup = {
        (r["source"], r["dataset"], r["metric"]): r
        for r in validation
        if r["status"] == "not_tested"
    }
    check(len(lookup) == 348, "archive size")
    original = json.loads((data / REFERENCE).read_bytes())
    archive = {(r["dataset_id"], r["metric_id"]): r for r in original["results"]}
    check(len(archive) == 126, REFERENCE)
    rows = []
    for row in validation:
        row.update(
            original_status=row["status"], resolution="", evidence="", comment=""
        )
    seen = set()
    for group in record["groups"]:
        model, dataset, kind = group["model"], group["dataset"], group["kind"]
        check((model, dataset) not in seen and model in SOURCES, dataset)
        seen.add((model, dataset))
        check((dataset in SPECIAL) == (kind == "specialist"), dataset)
        check(group["note"] and group["note_zh"], dataset)
        run = group.get("run", {})
        values = [None] * len(METRICS)
        evidence = REPORT
        if kind == "reused":
            check(model == "35b", dataset)
            evidence = REFERENCE
            for i, key in enumerate(METRICS):
                r = archive.pop((dataset, key))
                p = r["provenance"]
                check(
                    r["status"] == "baseline_only"
                    and r["baseline_value"] == group["values"][i]
                    and p["planned_requests"] == group["planned"]
                    and p["completed_requests"] == group["completed"]
                    and p["failed_requests"] == group["failed"]
                    and p["materialized_sha256"] == group["input_sha256"]
                    and p["result_json_sha256"] == group["raw_sha256"],
                    dataset,
                )
                values[i] = r["baseline_value"]
            check(
                group["completed"] + group["failed"] == group["planned"]
                and abs(values[-1] - 100 * group["completed"] / group["planned"])
                < 0.011,
                dataset,
            )
            run = group
        elif kind == "measured":
            values = measured(run)
            check(
                group["values"] == run["values"]
                and run["input_sha256"] == record["inputs"][run["input_id"]]["sha256"],
                dataset,
            )
            check(
                run["input_id"] in (dataset, dataset + "-" + model)
                and run["model_config_sha256"]
                == record["profiles"][model]["config_sha256"],
                dataset,
            )
        else:
            check(
                kind in ("specialist", "missing", "restricted")
                and "values" not in group
                and not run,
                dataset,
            )
            if kind in ("missing", "restricted"):
                check(sig(group.get("source_sha256")), dataset)
            if kind == "restricted":
                run = group["receipt"]
                check(
                    set(run) == {"input_sha256", "raw_sha256", "terminal", "checked"}
                    and sig(run["input_sha256"])
                    and sig(run["raw_sha256"])
                    and run["checked"] is True
                    and run["terminal"] == "completed",
                    dataset,
                )
        new_status = {
            "reused": "baseline_only",
            "measured": "baseline_only",
            "specialist": "not_applicable",
            "missing": "not_tested",
            "restricted": "restricted",
        }[kind]
        for key, val in zip(METRICS, values):
            source = SOURCES[model]
            row = lookup.pop((source, dataset, key))
            row.update(
                status=new_status,
                baseline=val,
                resolution=kind,
                evidence=evidence,
                comment=group["note_zh"],
            )
            rows.append(
                dict(
                    model=model,
                    dataset=dataset,
                    metric=key,
                    unit=record["units"][METRICS.index(key)],
                    resolution=kind,
                    baseline=val,
                    original_status="not_tested",
                    status=new_status,
                    source=source,
                    evidence=evidence,
                    profile=group["profile"],
                    session=group.get(
                        "session_id",
                        model if kind in ("measured", "restricted") else "",
                    ),
                    measured_at=group.get("date", ""),
                    planned=run.get("planned"),
                    completed=run.get("completed"),
                    failed=run.get("failed"),
                    source_sha256=group.get("source_sha256")
                    or record["inputs"]
                    .get(run.get("input_id"), {})
                    .get("source_sha256"),
                    input_sha256=run.get("input_sha256"),
                    raw_sha256=run.get("raw_sha256"),
                    explanation=group["note_zh"],
                    note=group["note"],
                )
            )
    check(
        not lookup and not archive and len(seen) == 58 and len(rows) == 348,
        "unresolved mapping",
    )
    check(
        len({d for m, d in seen}) == 43
        and sum(r["resolution"] == "specialist" for r in rows) == 60,
        "applicability",
    )
    counts = Counter(r["resolution"] for r in rows)
    counts.setdefault("missing", 0)
    return rows, dict(counts)


def specialist_rates(run):
    """Rebuild the six service metrics from variable-length model calls."""
    requests = run["requests"]
    check(len(requests) == run["calls"] > 0, "specialist call count")
    ttft, tpot = [], []
    inputs = outputs = 0
    for start, first, end, inp, out, ok in requests:
        check(
            type(ok) is int
            and ok in (0, 1)
            and all(type(n) is int and n >= 0 for n in (inp, out))
            and all(type(t) in (int, float) and math.isfinite(t) for t in (start, end))
            and 0 <= start <= end,
            "specialist request",
        )
        if not ok:
            check(first is None, "failed request with first token")
            continue
        check(
            type(first) in (int, float)
            and start <= first <= end
            and inp > 0
            and out > 0,
            "specialist successful request",
        )
        inputs += inp
        outputs += out
        ttft.append(first - start)
        if out >= 2:
            tpot.append((end - first) / (out - 1))
    # Include failures and inter-call gaps in the wall-clock denominator.
    secs = max(r[2] for r in requests) - min(r[0] for r in requests)
    k = len(ttft)
    check(k == run["success"] > 0 and secs > 0, "specialist success or window")
    values = (
        k / secs,
        outputs / secs,
        (inputs + outputs) / secs,
        math.fsum(ttft) * 1000 / k,
        math.fsum(tpot) * 1000 / len(tpot) if tpot else None,
        k * 100 / len(requests),
    )
    published = run["metrics"]
    check(
        len(published) == len(values)
        and all(
            v is None
            if r is None
            else type(v) in (int, float)
            and math.isclose(v, r, rel_tol=1e-9, abs_tol=1e-8)
            for v, r in zip(published, values)
        ),
        "specialist metrics",
    )
    return values


def whole(*numbers):
    return all(type(n) is int and n >= 0 for n in numbers)


def flags(*bits):
    return all(type(b) in (int, bool) and b in (0, 1) for b in bits)


def hotpot(rows, run):
    check(len(rows) == 100, "ReAct questions")
    counts = dict(retrievals=0, hits=0, questions_with_hit=0, em=0, hit_em=0)
    calls = completed = 0
    f1s = []
    for i, (index, requests, reads, hits, finished, em, f1) in enumerate(rows):
        check(
            whole(index, requests, reads, hits)
            and index == i
            and hits <= reads
            and reads + 1 == requests <= 6
            and flags(finished, em)
            and type(f1) in (float, int)
            and 0 <= f1 <= 1,
            "ReAct events",
        )
        check(
            (reads > 0 if finished else em == f1 == 0),
            "ReAct answer without completed retrieval",
        )
        calls += requests
        completed += finished
        counts["retrievals"] += reads
        counts["hits"] += hits
        counts["questions_with_hit"] += hits > 0
        counts["em"] += em
        counts["hit_em"] += em if hits else 0
        f1s.append(f1)
    check(calls == run["calls"], "ReAct requests")
    return (
        len(rows),
        completed,
        counts,
        dict(em=counts["em"] / len(rows), f1=math.fsum(f1s) / len(rows)),
    )


def toolbench(rows, run):
    expected = {588: 4, 608: 4, 1073: 3}
    counts = dict(
        tool_steps=0,
        name_hits=0,
        exact_hits=0,
        finish_with_answer=0,
        trajectory_and_finish=0,
    )
    completed = offset = 0
    calls = sorted(run["requests"], key=lambda row: row[0])
    for qid, steps, names, exact, finish, path, valid in rows:
        check(
            whole(qid, steps, names, exact)
            and expected.pop(qid, None) == steps
            and exact <= names <= steps
            and flags(finish, path, valid)
            and path == (finish and exact == steps)
            and path <= valid,
            "ToolBench path",
        )
        segment = calls[offset : offset + steps + 1]
        check(
            len(segment) == steps + 1
            and valid == all(r[5] for r in segment)
            and names <= sum(r[5] for r in segment[:-1])
            and finish <= segment[-1][5],
            "ToolBench requests",
        )
        offset += steps + 1
        completed += valid
        counts["tool_steps"] += steps
        counts["name_hits"] += names
        counts["exact_hits"] += exact
        counts["finish_with_answer"] += finish
        counts["trajectory_and_finish"] += path
    # Every question also has one separate terminal call.
    check(
        not expected
        and run["calls"] == counts["tool_steps"] + len(rows)
        and offset == len(calls),
        "ToolBench call count",
    )
    return (
        len(rows),
        completed,
        counts,
        dict(call_match=counts["exact_hits"] / counts["tool_steps"]),
    )


def telecom(rows, run):
    # Message counts include tool results. The request log covers the agent only.
    check(
        len(rows) == 6 and whole(run["simulator_calls"]) and run["simulator_calls"] > 0,
        "telecom task count",
    )
    seen = set()
    counts = dict(reward=0, user_stop=0, simulator_calls=run["simulator_calls"])
    for qid, reason, reward, steps in rows:
        check(
            isinstance(qid, str)
            and qid
            and qid not in seen
            and isinstance(reason, str)
            and reason
            and type(reward) in (float, int)
            and reward in (0, 1)
            and whole(steps)
            and steps > 0,
            "telecom simulation",
        )
        seen.add(qid)
        counts["reward"] += int(reward)
        counts["user_stop"] += reason == "user_stop"
    return len(rows), len(rows), counts, dict(reward=counts["reward"] / len(rows))


def trace(rows, run):
    check(len(rows) == run["calls"] == 20, "trace rounds")
    plan = json.dumps([r[:6] for r in rows], separators=(",", ":")).encode()
    check(
        hashlib.sha256(plan).hexdigest()
        == "b39a930fc8317aa5a6a7b09d67200acf8ef3f2d895e402269aab8b669bf21820",  # pragma: allowlist secret - public SyFi replay plan digest
        "fixed SyFi session and token plan",
    )
    sessions = {}
    seen = set()
    counts = dict(rounds=len(rows), matched=0, output_tokens=0, tool_wait_ms=0)
    calls = sorted(run["requests"], key=lambda row: row[0])
    for (sid, idx, prefix, append, output, wait, ok), request in zip(
        rows, calls, strict=True
    ):
        check(
            isinstance(sid, str)
            and sid
            and (sid, idx) not in seen
            and whole(idx, prefix, append, output, wait)
            and append > 0
            and output > 0
            and flags(ok),
            "trace round",
        )
        seen.add((sid, idx))
        sessions[sid] = sessions.get(sid, True) and bool(ok)
        check(
            ok == (request[5] and request[3:5] == [prefix + append, output]),
            "trace token counts",
        )
        counts["matched"] += ok
        counts["output_tokens"] += output
        counts["tool_wait_ms"] += wait
    counts["sessions"] = len(sessions)
    check(
        len(sessions) == 3,
        "trace sessions",
    )
    return (
        len(sessions),
        sum(sessions.values()),
        counts,
        dict(round_match=counts["matched"] / len(rows)),
    )


def vision(rows, run):
    check(len(rows) == run["calls"] == 3, "VisionArena requests")
    votes = {"model", "archive", "tie", "unparsed", "failed"}
    calls = sorted(run["requests"], key=lambda row: row[0])
    counts = dict(exact=0, model=0, archive=0, tie=0, unstable=0)
    completed = 0
    f1s = []
    for i, (position, ok, answer, ref, overlap, exact, forward, reverse) in enumerate(
        rows
    ):
        check(
            whole(position, answer, ref, overlap)
            and position == i
            and flags(ok, exact)
            and ok <= calls[i][5]
            and ref > 0
            and overlap <= min(answer, ref)
            and (not exact or (ok and answer == ref == overlap))
            and forward in votes
            and reverse in votes,
            "VisionArena pair",
        )
        completed += ok
        counts["exact"] += exact
        stable = forward == reverse and forward in ("model", "archive", "tie")
        counts[forward if stable else "unstable"] += 1
        if ok and answer > 0:
            f1s.append(2 * overlap / (answer + ref))
    check(f1s and completed <= run["success"], "VisionArena completions")
    return len(rows), completed, counts, dict(char_f1=math.fsum(f1s) / len(rows))


def check_tasks(run):
    evaluators = {
        "hotpotqa-react-100": hotpot,
        "toolbench": toolbench,
        "tau2-bench": telecom,
        "syfi-coding-trace": trace,
        "visionarena": vision,
    }
    rows = run["task_rows"]
    check(isinstance(rows, list) and run["dataset"] in evaluators, "specialist tasks")
    planned, completed, counts, scores = evaluators[run["dataset"]](rows, run)
    check(
        planned == run["planned"]
        and completed == run["completed"]
        and counts == run["counts"],
        "specialist task totals",
    )
    reported = run["scores"]
    check(
        isinstance(reported, dict)
        and scores.keys() == reported.keys()
        and all(
            type(reported[k]) in (int, float)
            and math.isclose(v, reported[k], abs_tol=1e-12, rel_tol=1e-12)
            for k, v in scores.items()
        ),
        "specialist task scores",
    )


def specialist(data, serving):
    """Join each separate observation to one inapplicable ordinary serving cell."""
    doc = json.loads((data / REPORT).read_bytes())
    expected = {
        (r["model"], r["dataset"], r["metric"]): r
        for r in serving
        if r["resolution"] == "specialist"
    }
    rows = []
    seen = set()
    for run in doc["specialist"]:
        model, dataset, status = run["model"], run["dataset"], run["status"]
        check(
            status in ("measured", "unsupported")
            and (status == "unsupported")
            == ((model, dataset) == ("14b", "visionarena"))
            and all(
                isinstance(run[k], str) and run[k].strip()
                for k in ("note", "note_zh", "profile")
            ),
            "specialist scope",
        )
        counts = run["counts"]
        check(
            isinstance(counts, dict)
            and all(type(n) is int and n >= 0 for n in counts.values())
            and all(
                type(run[k]) is int and run[k] >= 0
                for k in ("planned", "completed", "calls", "success")
            )
            and run["completed"] <= run["planned"],
            "specialist task and request counts",
        )
        raw = run["sha256"]
        stream = run.get("stream_manifest_sha256")
        if status == "measured":
            # Identical SyFi plans can yield byte-identical task results on
            # different models. Distinguish the underlying request streams.
            check(
                run["planned"]
                and counts
                and sig(raw)
                and sig(stream)
                and stream not in seen,
                "specialist receipt",
            )
            seen.add(stream)
            values = specialist_rates(run)
            check_tasks(run)
            if dataset == "tau2-bench":
                episodes = (
                    doc.get("specialist_protocol", {}).get("tau", {}).get("episodes")
                )
                check(
                    isinstance(episodes, list)
                    and len(episodes) == 6
                    and sorted(episodes) == sorted(t[0] for t in run["task_rows"]),
                    "telecom task selection",
                )
            # All stream usage, including capped calls, enters device counters.
            other = run.get("simulator_tokens", [])
            check(
                len(other) == (run["simulator_calls"] if dataset == "tau2-bench" else 0)
                and all(len(pair) == 2 and whole(*pair) for pair in other),
                "simulator usage",
            )
            check(
                run["server_tokens"]
                == [
                    sum(row[3 + i] for row in run["requests"])
                    + sum(pair[i] for pair in other)
                    for i in range(2)
                ],
                "device counters",
            )
        else:
            check(
                not any(run[k] for k in ("planned", "calls", "success"))
                and raw in ("", None)
                and stream in ("", None)
                and run["metrics"] == run["requests"] == []
                and not counts
                and run["task_rows"] == []
                and run["scores"] == {},
                "unsupported model with observations",
            )
            values = [None] * len(METRICS)
        for key, value in zip(METRICS, values):
            cell = expected.pop((model, dataset, key), None)
            check(
                cell
                and cell["status"] == "not_applicable"
                and cell["baseline"] is None,
                "specialist mapping",
            )
            rows.append(
                dict(
                    model=model,
                    dataset=dataset,
                    metric=key,
                    unit=cell["unit"],
                    status=status,
                    value=value,
                    profile=run["profile"],
                    planned=run["planned"],
                    completed=run["completed"],
                    calls=run["calls"],
                    success=run["success"],
                    counts=json.dumps(counts, ensure_ascii=False, sort_keys=True),
                    scores=json.dumps(run["scores"], sort_keys=True),
                    raw_sha256=raw,
                    stream_manifest_sha256=stream,
                    source=REPORT,
                    note_zh=run["note_zh"],
                    note=run["note"],
                )
            )
    check(not expected and len(rows) == 60, "specialist coverage")
    return rows


def verify_sessions(data):
    """Check that each new client belongs to one verified service session."""
    doc = json.loads((data / REPORT).read_bytes())
    sessions = doc["sessions"]
    check(set(sessions) >= set(doc["profiles"]) == set(SOURCES), "profiles")
    by_session = {key: [] for key in sessions}
    for group in doc["groups"]:
        if group["kind"] not in ("measured", "restricted"):
            check("session_id" not in group, "unexpected session")
            continue
        key = group.get("session_id", group["model"])
        check(key in sessions, "unknown session")
        by_session[key].append(group)
    results = set()
    for key, session in sessions.items():
        model = session.get("model", key)
        check(model in SOURCES, "unknown model")
        config = doc["profiles"][model]
        runs = by_session[key]
        check(all(g["model"] == model for g in runs), "cross-model session")
        if key != model:
            check(
                session.get("model_config_sha256") == config["config_sha256"],
                "session configuration",
            )
        check(
            session["health"] == "ready"
            and session["post_run_idle"] is True
            and session["effective_configuration_verified"] is True
            and session["server_exit"] in (0, -15, 143)
            and len(runs) == session["groups"] > 0
            and session["chat_requests_http_200"] == 200 * len(runs),
            model,
        )
        files = config["model_files"]
        check(
            files["config.json"]["sha256"] == config["config_sha256"]
            and all(sig(f["sha256"]) and f["bytes"] > 0 for f in files.values())
            and {
                "server_log_sha256",
                "session_log_sha256",
                "guard_before_sha256",
                "guard_after_sha256",
            }
            <= set(session["hashes"])
            and all(sig(h) for h in session["hashes"].values()),
            "service identity",
        )
        started, ready, stopped = (
            datetime.fromisoformat(session[k]) for k in ("started", "ready", "stopped")
        )
        check(started <= ready < stopped, "server times")
        windows = []
        for group in runs:
            receipt = group.get("run") or group["receipt"]
            raw = receipt["raw_sha256"]
            check(raw not in results, "duplicate client receipt")
            results.add(raw)
            end = datetime.fromisoformat(group["date"])
            check(ready <= end <= stopped, "outside session")
            if group["kind"] == "measured":
                start = datetime.fromisoformat(receipt["start"])
                check(
                    group["date"] == receipt["end"] and ready <= start < end,
                    "client times",
                )
                windows.append((start, end))
        windows.sort()
        check(
            all(a[1] <= b[0] for a, b in zip(windows, windows[1:])),
            "overlapping clients",
        )


def history(data):
    evidence = json.loads((data / REPORT).read_bytes())["historical_gsm8k"]
    original = json.loads((data / SOURCES["14b"]).read_bytes())
    candidate = next(
        v
        for v in original["candidate_search"]["unadmitted_candidates"]
        if v["dataset_id"] == "gsm8k"
    )
    lookup = {r["metric_id"]: r["value"] for r in candidate["results"]}
    check(set(lookup) == set(METRICS), "unpaired candidate")
    rows = []
    for role in ("target", "eagle_adaptive"):
        entry = evidence["measurements"][role]
        c = entry["counters"]
        k, secs, inp, out = (
            c["completed"],
            c["duration"],
            c["total_input_tokens"],
            c["total_output_tokens"],
        )
        check(
            sig(entry["source"]["sha256"])
            and k + c["failed"] == c["num_prompts"]
            and inp > 0
            and out > 0
            and secs > 0,
            role,
        )
        metrics = entry["metrics"]
        for name, val in zip(
            METRICS,
            [
                k / secs,
                out / secs,
                (inp + out) / secs,
                None,
                None,
                100 * k / c["num_prompts"],
            ],
        ):
            if val is not None:
                check(math.isclose(val, metrics[name]), role)
            if role == "eagle_adaptive":
                check(
                    math.isclose(lookup[name], metrics[name]),
                    "unadmitted candidate value",
                )
            rows.append(
                dict(
                    dataset=evidence["dataset_id"],
                    role=role,
                    metric=name,
                    value=metrics[name],
                    check="client_mean" if val is None else "recalculated",
                    raw_sha256=entry["source"]["sha256"],
                    context="Separate historical engineering regression. Excluded from the Home and supplementary comparisons.",
                )
            )
    return rows
