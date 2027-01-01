"""Offline checks from reports/r11-comparison-coverage-20261230/historical_tails.py."""

import hashlib
import json
import math
from pathlib import Path
import re
import statistics

ORIGINAL = "original018-cann8.5.1"
CANDIDATE = "candidate-0.28.0rc1-source"
COVERAGE = "r11-comparison-coverage-v1.json"
OBSERVATIONS = "official-b0-original-sse-replay-20261125-v1/official-b0-028-source-observations.json"
C8 = "r10-35b-paired-full-20261125/continuous-c8.json"
TAILS = ("ttft_p95_ms", "ttft_p99_ms", "tpot_p95_ms", "tpot_p99_ms")
MODE = {"b0": ORIGINAL, "028": CANDIDATE, "r11": "r11"}
SCHEMA = "r11-historical-tails/v1"
CLOCKS_SHA256 = "64817ca2850e34a96ccddf49b734c3523e1f15dd3bc9cc9e7f8fd224df178c95"  # pragma: allowlist secret - public relative clocks digest


def check(ok, msg):
    if not ok:
        raise ValueError("Historical timing: " + msg)


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def same(actual, reference, msg):
    check(number(actual) and number(reference), msg)
    check(math.isclose(actual, reference, rel_tol=1e-10, abs_tol=1e-7), msg)


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def metrics(clocks, seconds, task):
    """Each clock is [start, first token, completion, generated token count]."""
    check(
        isinstance(clocks, list) and clocks and number(seconds) and seconds > 0,
        "clock rows",
    )
    check(clocks == sorted(clocks), "clock ordering")
    tokens = 0
    values = {"ttft": [], "tpot": []}
    for row in clocks:
        check(
            isinstance(row, list) and len(row) == 4 and all(map(number, row)),
            "clock fields",
        )
        start, first, end, length = row
        check(0 <= start < first < end <= seconds, "clock bounds")
        check(type(length) is int and length > 1, "generated token count")
        if task.endswith("-formal"):
            check(length == 256, "C8 length")
        values["ttft"].append((first - start) * 1000)
        values["tpot"].append((end - first) * 1000 / (length - 1))
        tokens += length
    count = len(clocks)
    if task in ("hle", "frontier"):
        check(
            clocks[0][0] == 0 and max(row[2] for row in clocks) == seconds,
            "solver window",
        )
    result = {"requests": count, "output_tokens": tokens, "duration_seconds": seconds}
    for key, series in values.items():
        result["mean_" + key + "_ms"] = statistics.mean(series)
        ordered = sorted(series)
        for percentile in (95, 99):
            rank = (count * percentile + 99) // 100
            result[f"{key}_p{percentile}_ms"] = ordered[rank - 1]
    return result


def references(data, coverage):
    def read(file):
        return json.loads((data / file).read_bytes())

    result = {}
    history = read("engine-release-history-v1.json")
    (latest,) = (entry for entry in history["entries"] if entry["id"] == "r11")
    check(
        coverage["release"] == latest["release"]
        and coverage["paired_baseline"] == ORIGINAL,
        "R11 identity",
    )
    other = read(OBSERVATIONS)
    check(other["baseline_id"] == CANDIDATE, "independent window")
    historical = read(C8)
    check(
        historical["baseline_id"] == ORIGINAL and historical["concurrency"] == 8,
        "C8 baseline",
    )
    for arm in MODE.values():
        tasks = ["mmlu", "hle", "frontier"]
        if arm != "r11":
            tasks.extend(["4096-formal", "16384-formal"])
        for task in tasks:
            point = coverage["observations"][arm][task]
            if arm == CANDIDATE:
                (row,) = (r["arm"] for r in other["profiles"] if r["id"] == task)
            elif task.endswith("-formal"):
                check(point["historical_only"] is True, "C8 window")
                branch = historical["arms"]["B0"]
                m = branch["formal"][task]
                row = dict(
                    m,
                    source_seal_sha256=branch["source_seal"],
                    requests=m["successful"],
                    output_tokens=m["successful_output_tokens"],
                    duration_seconds=m["cohort_wall_seconds"],
                )
            else:
                (match,) = (r for r in latest["measurements"] if r["id"] == task)
                row = match["arms"][int(arm == "r11")]
            check(row["failed"] == 0, "published failures")
            for key in (
                "source_seal_sha256",
                "requests",
                "output_tokens",
                "duration_seconds",
            ):
                check(point[key] == row[key], "public source mismatch " + key)
            result[arm, task] = row, point
    return result


def verify(doc, data, coverage=None):
    """Check the numeric evidence against the 13 specific origin windows."""
    check(set(doc) == {"schema", "observations"} and doc["schema"] == SCHEMA, "schema")
    data = Path(data)
    if coverage is None:
        coverage = json.loads((data / COVERAGE).read_bytes())
    public = references(data, coverage)
    raw = {}
    check(set(doc["observations"]) == set(MODE.values()), "versions")
    result = []
    for arm, obs in doc["observations"].items():
        check(arm in MODE.values() and obs, "arm")
        for task, item in obs.items():
            solver = task in ("hle", "frontier")
            check(
                solver
                or task == "mmlu"
                or (arm != "r11" and task in ("4096-formal", "16384-formal")),
                "task",
            )
            flags = {"source_seal_sha256", "stream_check", "clocks_sha256", "clocks"}
            if solver:
                flags.update(("length_stops", "index_sha256", "run_sha256"))
                check(
                    type(item["length_stops"]) is int
                    and 0 <= item["length_stops"] <= item["requests"],
                    "length stops",
                )
                check(
                    item["stream_check"] == "digest",
                    "solver verification",
                )
            else:
                check(
                    item["stream_check"] == "first_delta_usage_done", "SSE verification"
                )
            for key in flags:
                if key.endswith("_sha256"):
                    check(re.fullmatch("[0-9a-f]{64}", item[key]), key)
            check(digest(item["clocks"]) == item["clocks_sha256"], "clock digest")
            values = metrics(item["clocks"], item["duration_seconds"], task)
            check(set(item) == flags | set(values), "unexpected payload")
            check(
                type(item["requests"]) is int and type(item["output_tokens"]) is int,
                "counts",
            )
            for key, val in values.items():
                same(val, item[key], key)
            (source,) = (name for name, value in MODE.items() if value == arm)
            raw[source + "/" + task] = {k: item[k] for k in flags - {"clocks_sha256"}}
            raw[source + "/" + task]["duration_seconds"] = item["duration_seconds"]
            row, point = public[arm, task]
            check(
                item["source_seal_sha256"] == row["source_seal_sha256"],
                "wrong stage manifest",
            )
            check(all(k in point for k in TAILS), "missing published percentile")
            for key, val in values.items():
                if key in row:
                    same(val, row[key], "source " + key)
                if key in point:
                    same(val, point[key], "published " + key)
            same(
                values["output_tokens"] / values["duration_seconds"],
                row["output_tokens_per_second"],
                "published output rate",
            )
            result.append(dict(version=arm, task=task, **values))
    check(
        len(result) == len(public) == 13 and sum(r["requests"] for r in result) == 2391,
        "incomplete evidence",
    )
    check(digest(raw) == CLOCKS_SHA256, "sealed relative clocks")
    return result
