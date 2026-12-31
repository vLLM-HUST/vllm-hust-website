"""Recover missing SR1 rate inputs and cross-check reused r8 controls.

Additional checks only. The primary release table and SR status stay unchanged.
A matching control is not an independent measurement or a verified shared seal.
"""

import csv
import hashlib
import json
import math
from collections import Counter

SR1 = "b1-sr1-20261118"
SR4 = "b1-sr4-20261120"
EVIDENCE = "data/extra/sr/evidence.json"
WEB = "data/sr-development-results-v1.json"
R8 = "data/r8-continuous-20261117/summary-v1.json"
TASKS = ("mmlu", "4096-formal", "16384-formal")
RATE = "output_tokens_per_second"


def require(test, message):
    if not test:
        raise ValueError("SR evidence mismatch at " + message)


def prepare(reports):
    """Build an anonymous supplement from the two public reports and SR1 CSV."""
    a, b, c = (
        reports / SR1 / "summary.json",
        reports / SR1 / "request-metrics.csv",
        reports / SR4 / "summary.json",
    )
    sr1 = json.loads(a.read_bytes())
    sr4 = json.loads(c.read_bytes())
    require(sr1["control"] == "frozen B1-r8" and sr4["base"] == "B1-r8", SR1)
    with b.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == 1251, SR1)
    groups = {}
    for role in ("r8", "sr1"):
        groups[role] = {}
        for task in TASKS:
            is_mmlu = task == "mmlu"
            phase = "mmlu200" if is_mmlu else task
            arm = role + ("-mmlu200" if is_mmlu else "-continuous")
            items = [r for r in rows if r["arm"] == arm and r["phase"] == phase]
            require(items and all(r["success"] == "1" for r in items), arm)
            require(len(set(r["request_number"] for r in items)) == len(items), arm)
            if is_mmlu:
                source = sr1["mmlu_pro_pair"][role]
                n, tokens, sec, rate = (
                    source[k]
                    for k in ("requests", "output_tokens", "wall_s", "throughput_tok_s")
                )
                require(
                    sum(r["correct"] == "1" for r in items) == source["correct"], arm
                )
                require(
                    sum(r["finish_reason"] == "length" for r in items)
                    == source["truncated"],
                    arm,
                )
            else:
                source = sr1["continuous_pair"][role]["formal_c8"][task]
                n, tokens, sec, rate = (
                    source[k]
                    for k in (
                        "successful",
                        "successful_output_tokens",
                        "cohort_wall_seconds",
                        RATE,
                    )
                )
                require(source["failed"] == 0 and source["recorded"] == n, arm)
            require(len(items) == n, arm)
            histogram = Counter(int(r["output_tokens"]) for r in items)
            groups[role][task] = dict(
                requests=n,
                output_tokens=tokens,
                duration_seconds=sec,
                reported_rate=rate,
                output_length_histogram=sorted(histogram.items()),
                summed_ttft_ms=math.fsum(float(r["ttft_ms"]) for r in items),
                summed_tpot_ms=math.fsum(float(r["tpot_ms"]) for r in items),
            )
    # Candidate-only C1 appears outside the paired table; retain its full
    # published aggregates separately without implying existence of a control.
    return dict(
        source_sha256={
            "reports/" + p.relative_to(reports).as_posix(): hashlib.sha256(
                p.read_bytes()
            ).hexdigest()
            for p in (a, b, c)
        },
        sr1=groups,
        sr4_r8_controls={r["id"]: r["arms"][0] for r in sr4["rows"][1:5]},
        c1_candidate_only=sr4["c1_candidate_only"],
    )


def collect(root):
    """Return exactly the previously rate-only rows, indexed to the SR table."""

    def read(path):
        return json.loads((root / path).read_bytes())

    extra = read(EVIDENCE)
    entries = read(WEB)["entries"]
    controls = read(R8)["groups"]["B1"]
    require([e["id"] for e in entries] == ["sr1", "sr2", "sr4"], WEB)
    require(set(extra["c1_candidate_only"]) == set(TASKS[1:]), SR4)
    observed = {}
    for k, role in enumerate(("r8", "sr1")):
        for j, task in enumerate(TASKS):
            raw = extra["sr1"][role][task]
            where = f"{EVIDENCE}#/sr1/{role}/{task}"
            row = entries[0]["rows"][j]
            ref = row["arms"][k]
            require(row["id"] == task, where)
            counts = raw["output_length_histogram"]
            require(
                counts
                and all(type(x) is int and x > 0 for pair in counts for x in pair),
                where,
            )
            n = sum(count for _, count in counts)
            tokens = sum(length * count for length, count in counts)
            require(n == raw["requests"] and tokens == raw["output_tokens"], where)
            for label in ("ttft", "tpot"):
                # The CSV rounds individual request times to 0.001 ms.
                require(
                    abs(
                        raw["summed_" + label + "_ms"] / n
                        - ref["mean_" + label + "_ms"]
                    )
                    <= 0.000501,
                    where,
                )
            require(raw["reported_rate"] == ref[RATE], where)
            observed[(role, task)] = (tokens, raw["duration_seconds"], where)
    require(
        sum(r["requests"] for g in extra["sr1"].values() for r in g.values()) == 1251,
        SR1,
    )
    results = []
    for i, entry in enumerate(entries):
        for j, row in enumerate(entry["rows"]):
            for k, arm in enumerate(row["arms"]):
                if (
                    arm.get("output_tokens") is not None
                    and arm.get("duration_seconds") is not None
                ):
                    continue
                task = row["id"]
                label = f"{WEB}#/entries/{i}/rows/{j}/arms/{k}"
                tokens = seconds = rate = source = None
                status = (
                    "missing_duration"
                    if "output_tokens" in arm
                    else (
                        "missing_token_count"
                        if "duration_seconds" in arm
                        else "missing_count_and_duration"
                    )
                )
                if i == 0:
                    tokens, seconds, source = observed[
                        ("r8" if k == 0 else "sr1", task)
                    ]
                    status = "sr1_csv_count_and_report_clock"
                elif k == 0:
                    # No run identity is inferred from numeric equality. Link the
                    # corroborating report and leave the original columns intact.
                    status = "matching_control_metrics_only"
                    if i == 1 and task in TASKS:
                        other = entries[0]["rows"][TASKS.index(task)]["arms"][0]
                        require(other == arm, label)
                        tokens, seconds, source = observed[("r8", task)]
                    elif i == 1:
                        other = extra["sr4_r8_controls"][task]
                        require(
                            len(arm) >= 7
                            and all(other[name] == x for name, x in arm.items()),
                            label,
                        )
                        tokens = other["output_tokens"]
                        seconds = other["duration_seconds"]
                        source = f"{EVIDENCE}#/sr4_r8_controls/{task}"
                    else:
                        baseline = task.replace("-repeat", "-formal")
                        other = controls[baseline]
                        require(
                            len(other) >= 10
                            and all(
                                arm[name] == x
                                for name, x in other.items()
                                if name != "cohort_wall_seconds"
                            ),
                            label,
                        )
                        tokens = other["output_tokens"]
                        seconds = other["cohort_wall_seconds"]
                        source = f"{R8}#/groups/B1/{baseline}"
                if source:
                    require(seconds > 0 and tokens > 0, source)
                    rate = tokens / seconds
                    require(math.isclose(rate, arm[RATE], rel_tol=1e-11), label)
                results.append(
                    dict(
                        series=entry["id"],
                        task=task,
                        variant=row["variant"],
                        arm="r8" if k == 0 else entry["id"],
                        publication=label,
                        reported_tok_s=arm[RATE],
                        published_tokens=arm.get("output_tokens"),
                        published_seconds=arm.get("duration_seconds"),
                        status=status,
                        check_source=source,
                        check_tokens=tokens,
                        check_seconds=seconds,
                        check_tok_s=rate,
                    )
                )
    stats = Counter(r["status"] for r in results)
    require(
        stats
        == {
            "sr1_csv_count_and_report_clock": 6,
            "matching_control_metrics_only": 11,
            "missing_count_and_duration": 7,
            "missing_duration": 4,
            "missing_token_count": 4,
        },
        WEB,
    )
    return results
