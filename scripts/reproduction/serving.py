"""Resolve historical serving placeholders without rewriting the original matrices."""

from collections import Counter
from datetime import datetime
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
