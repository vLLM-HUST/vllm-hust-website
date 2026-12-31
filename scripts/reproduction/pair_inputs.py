"""Recover denominators for the full pair catalog, preserving published precision."""

import json
import math
import re

SUPPORT = "data/extra/sr/paired.json"


def require(test, what):
    if not test:
        raise ValueError("Inconsistent pair evidence: " + str(what))


def diagnostic_rows(root):
    payload = json.loads((root / SUPPORT).read_bytes())
    rows = payload["hle_diagnostics"]
    for item in payload["gdn_mmlu"]:
        require(
            item["requests"] == 200
            and item["correct"] <= item["requests"]
            and math.isclose(
                item["output_tokens"] / item["duration_seconds"],
                item["reported_rate"],
                rel_tol=1e-11,
            ),
            SUPPORT,
        )
    raw = payload["pegaflow"]
    for judge in raw["judges"]:
        _, arm, task = judge["name"].split("-")
        tracks = raw["tracks"][task][arm]
        require(
            sum(t["total"] for t in tracks.values())
            == judge["attempted"]
            == judge["planned"],
            SUPPORT,
        )
        require(
            sum(t["judge_invalid"] for t in tracks.values())
            == judge["status_counts"]["invalid_judge"],
            SUPPORT,
        )
        require(
            sum(t["graded"] for t in tracks.values()) == judge["status_counts"]["ok"],
            SUPPORT,
        )
    require([r["arm"] for r in rows] == ["native", "pegaflow"], SUPPORT)
    for r in rows:
        require(
            r["selected"] == 200
            and r["gold_selected"] == 74
            and r["revision_selected"] == 126,
            SUPPORT,
        )
        require(
            r["correct"] + r["incorrect"] + r["unresolved"] == r["selected"]
            and r["original_pct"] == r["correct"] / 2,
            SUPPORT,
        )
        for field in ("correct", "unresolved"):
            require(r[field] == r["gold_" + field] + r["revision_" + field], SUPPORT)
        for name, track in raw["tracks"]["hle"][r["arm"]].items():
            require(
                r[name + "_correct"] == track["successes"]
                and r[name + "_unresolved"] == track["unresolved"],
                SUPPORT,
            )
        r["source"] = SUPPORT
    return rows


def collect(root, catalog, pairs, sr):
    raw = json.loads((root / SUPPORT).read_bytes())["pairs"]
    snapshots = {(r["record"], r["workload"], str(r["variant"])): r for r in raw}
    require(len(snapshots) == len(raw) == 26, SUPPORT)
    index = {r["number"]: r["data"] for r in catalog["records"]}
    indirect = {(r["series"], r["task"], r["arm"]): r for r in sr}
    output = []
    for pair in pairs:
        n = pair["record"]
        task = pair["workload"]
        variant = pair["variant"]
        key = (n, task, str(variant))
        record = dict(record=n, workload=task, variant=variant)
        original = index[n]
        if 34 <= n <= 41:
            matches = [
                v
                for v in original["pairs"]
                if (v["workload"], v.get("variant", "")) == (task, variant)
            ]
            require(len(matches) == 1, key)
            data = matches[0]
            record["timing"] = "see_workload_protocol"
        else:
            data = snapshots.pop(key)
            record["timing"] = data["timing"]
        for role in ("control", "candidate"):
            ref = data[role]
            tokens = ref.get("output_tokens")
            seconds = ref.get("duration_seconds")
            source = "records.json" if 34 <= n <= 41 else SUPPORT
            state = "verified"
            if 34 <= n <= 36 and not pair[role + "_recomputed"]:
                group = {34: "sr1", 35: "sr2", 36: "sr4"}[n]
                supplement = indirect.pop(
                    (group, task, "r8" if role == "control" else group)
                )
                require(supplement["variant"] == variant, key)
                tokens = supplement["check_tokens"]
                seconds = supplement["check_seconds"]
                source = supplement["check_source"]
                state = supplement["status"]
            if source == SUPPORT:
                require(re.fullmatch("[0-9a-f]{64}", ref["source_sha256"]), key)
                if n in (5, 44):
                    require(
                        seconds == original["window_s"]
                        and ref["completed"] + ref["drained"] == ref["started"],
                        key,
                    )
                if n == 7:
                    require(tokens == original["output_tokens_per_arm"], key)
            require(type(tokens) is int and tokens > 0 and seconds > 0, key)
            rate = tokens / seconds
            published = pair[role + "_tok_s"]
            # The lightweight display values are rounded for some reports.
            digits = {4: 3, 7: 3, 47: 2}.get(n)
            if digits is not None:
                require(abs(rate - published) <= 0.5 * 10 ** (-digits) + 1e-10, key)
                state = "verified_at_published_precision"
            else:
                require(math.isclose(rate, published, rel_tol=1e-10), key)
            record.update(
                {
                    role + "_" + k: v
                    for k, v in dict(
                        output_tokens=tokens,
                        seconds=seconds,
                        reported_tok_s=published,
                        checked_tok_s=rate,
                        status=state,
                        source=source,
                    ).items()
                }
            )
        ratio = record["candidate_checked_tok_s"] / record["control_checked_tok_s"]
        record["throughput_change_pct"] = (ratio - 1) * 100
        record["equal_rate_cost_ratio"] = 1 / ratio
        output.append(record)
    require(len(output) == 80 and not indirect and not snapshots, SUPPORT)
    return output
