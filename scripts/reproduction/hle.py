"""Recalculate HLE tallies from public votes. No model inference or regrading."""

import json
from collections import Counter
from pathlib import Path

BASE = {
    "023": ("official-0.23.0", "official-b0-023-full-report-20261122-v1"),
    "028": (
        "candidate-0.28.0rc1-source",
        "official-b0-028-source-full-report-20261123-v1",
    ),
    "030": ("official-0.30.0", "official-b0-030-full-report-20261122-v1"),
}
OUTCOMES = ("correct", "incorrect", "unresolved")
TRACKS = {"gold": 74, "revision": 126}
VERSIONS = ("r6", "r8", "r9", "r10initial", "r10native", "r10stable", "r10", "r11")
HISTORY = "engine-release-history-v1.json"
R4 = "five-datasets-standard-20261113/summary-public-v2.json"
R6 = "five-datasets-r6-20261114/summary-public-v3.json"
R11 = "r11-comparison-coverage-v1.json"
SR = "sr-development-results-v1.json"
TRIALS = {
    "r10native": "r10-native-rms-fixed-five-20261121/summary.json",
    "r10stable": "r10-contiguous-restore-fixed-five-20261121/summary.json",
}


def check(ok, label):
    if not ok:
        raise ValueError("HLE mismatch: " + label)


def one(items, key="hle", attr="id"):
    (result,) = [r for r in items if r[attr] == key]
    return result


def quality(tracks):
    result = {}
    for name, n in TRACKS.items():
        t = tracks[name]
        c, u = t["successes"], t["unresolved"]
        check(t["total"] == n and t["graded"] == n - u and t["accuracy"] == c / n, name)
        result[name] = [c, n - c - u, u]
    return result


def totals(stats):
    for name, n in TRACKS.items():
        counts = stats[name]
        check(
            len(counts) == 3
            and all(type(x) is int and x >= 0 for x in counts)
            and sum(counts) == n,
            name,
        )
    return [sum(col) for col in zip(stats["gold"], stats["revision"])]


def cap_tally(rows):
    def hit(r, col):
        return r[col + "_chars"] == 1024

    return {
        "n": len(rows),
        **{
            k: [sum(r[k] == v for r in rows) for v in OUTCOMES]
            for k in ("A1", "B1", "A2", "B2")
        },
        "hits": [sum(hit(r, k) for r in rows) for k in ("B1", "B2")],
        "any_hit": sum(hit(r, "B1") or hit(r, "B2") for r in rows),
        "repeated_at_limit": sum(
            hit(r, k) and r[k + "_loop"] >= 512 for r in rows for k in ("B1", "B2")
        ),
        "same_B": sum(r["B1"] == r["B2"] != "unresolved" for r in rows),
        "flips": [
            sum(r["A" + i] == a and r["B" + i] == b for r in rows)
            for i in "12"
            for a, b in (("incorrect", "correct"), ("correct", "incorrect"))
        ],
        "repeat_flips": [
            sum({r[k + "1"], r[k + "2"]} == set(OUTCOMES[:2]) for r in rows)
            for k in "AB"
        ],
    }


def verify_cap(evidence, cap, blind):
    decisions, trials = evidence["decisions"], evidence["cap_trials"]
    check(
        len(decisions) == 1000
        and len(trials) == 149
        and cap["requests"] == 596
        and cap["limit_chars"] == 1024
        and cap["overlap"] == 4,
        "judge scope",
    )
    check(
        len({r["index"] for r in trials}) == len(trials)
        and all(1 <= r["index"] <= 1000 for r in trials),
        "response index",
    )
    for cohort, field in (("target", "target"), ("main", "main"), ("tail", "extra")):
        check(
            cap_tally([r for r in trials if r["cohort"] == cohort]) == cap[field], field
        )
    check(
        cap_tally([r for r in trials if r["previous_chars"] > 768]) == cap["stress"],
        "stress",
    )
    targets = [r for r in trials if r["cohort"] == "target"]
    check(
        {r["index"] for r in targets}
        == {i for i, r in enumerate(decisions, 1) if r["new"] == "unresolved"},
        "unresolved set",
    )
    check(
        blind["passes"] == 2 and len(blind["rows"]) == len(targets) == 13,
        "review scope",
    )
    for r in targets:
        run = decisions[r["index"] - 1]["run"]
        name = BASE[run][0] if run in BASE else run
        expected = one(
            [x for x in blind["rows"] if x["run"] == name], r["probe"], "probe"
        )
        hit = max(r["B1_chars"], r["B2_chars"]) == 1024
        check(
            expected["hit"] == hit
            and expected["capped"] == r["B1"] == r["B2"]
            and expected["reviews"] == r["votes"]
            and len(r["votes"]) == 2
            and r["votes"][0] == r["votes"][1] in OUTCOMES[:2],
            name,
        )
    for key, subset in (
        ("combined", targets),
        ("added", [r for r in targets if max(r["B1_chars"], r["B2_chars"]) == 1024]),
    ):
        result = blind[key]
        check(
            result["n"] == len(subset)
            and result["split"] == 0
            and result["capped_correct"] == sum(r["B1"] == "correct" for r in subset)
            and result["review_correct"]
            == [sum(r["votes"][i] == "correct" for r in subset) for i in (0, 1)]
            and result["differences"]
            == [sum(r["votes"][i] != r["B1"] for r in subset) for i in (0, 1)],
            key,
        )
    return targets


def verify_regrade(run, rows, original, judge):
    check(
        len(rows) == judge["matched_requests"] == judge["verified_streams"] == 200, run
    )
    after = {}
    for track, n in TRACKS.items():
        sample = [r for r in rows if r["track"] == track]
        t = judge["tracks"][track]
        matrix = [
            [sum(r["old"] == a and r["new"] == b for r in sample) for b in OUTCOMES]
            for a in OUTCOMES
        ]
        before = [sum(line) for line in matrix]
        after[track] = [sum(line) for line in zip(*matrix)]
        check(
            len(sample) == t["total"] == n
            and matrix == t["transitions"]
            and before == original[track] == [t["original"][k] for k in OUTCOMES]
            and after[track] == [t["rejudged"][k] for k in OUTCOMES],
            run,
        )
    for phase in ("old", "new"):
        errors = Counter(r[phase + "_failure"] for r in rows)
        check(
            errors["structure"] == judge[phase + "_structural_tails"]
            and errors["string"] == judge[phase + "_string_truncations"]
            and sum(r[phase + "_tokens"] for r in rows)
            == judge[phase + "_completion_tokens"],
            run,
        )
    return after


def collect(root: Path):
    """Return 23 arm-level rows. Counts and percentage points use 200 selected cases."""

    def data(path):
        return json.loads((root / "data" / path).read_bytes())

    evidence = json.loads((root / "hle-evidence.json").read_bytes())
    judge = data("hle-judge-recheck-20261230-v1.json")
    blind = data("hle-blind-review-20261231-v1.json")
    cap = data("hle-reasoning-cap-20261230-v1.json")
    scores = data("hle-supplement-20261231-v1.json")
    prior = data("hle-remaining-20261231-v1.json")
    final = data("hle-r10-decision-20261231-v1.json")
    for doc in (judge, blind, cap, scores, prior, final):
        check(
            doc["formal_pair"] is False and doc.get("score_updates", 0) == 0,
            doc["schema"],
        )
    check(
        all(x["denominator"] == 200 for x in (scores, prior, final))
        and all(x["official_changed"] is False for x in (prior, final)),
        "scope",
    )
    targets = verify_cap(evidence, cap, blind)
    history = data(HISTORY)
    r11 = data(R11)
    r4 = one(data(R4)["datasets"])["quality"]
    r6 = one(data(R6)["datasets"])["quality"]
    result = {}

    def add(name, scope, source, before, yes, no, split=0, regraded=None):
        c, w, u = before if isinstance(before, list) else totals(before)
        base = totals(regraded) if regraded is not None else [c, w, u]
        check(base[2] == yes + no + split, name)
        result[name] = dict(
            run=name,
            scope=scope,
            source=source if source == "hle-evidence.json" else "data/" + source,
            selected=200,
            original_correct=c,
            original_incorrect=w,
            original_unresolved=u,
            original_pct=c / 2,
            regraded_correct=base[0] if regraded is not None else "",
            regraded_incorrect=base[1] if regraded is not None else "",
            regraded_unresolved=base[2] if regraded is not None else "",
            regraded_pct=base[0] / 2 if regraded is not None else "",
            both_correct=yes,
            both_incorrect=no,
            split=split,
            adjudicated_incorrect=split,
            supplemental_correct=base[0] + yes,
            supplemental_incorrect=base[1] + no + split,
            supplemental_pending=0,
            supplemental_pct=(base[0] + yes) / 2,
            comparison_control="",
            original_gap_pp="",
            regraded_gap_pp="",
            supplemental_gap_pp="",
        )

    def compare(left, right):
        control, candidate = result[left], result[right]
        candidate["comparison_control"] = left
        for k in ("original", "regraded", "supplemental"):
            if candidate[k + "_pct"] != "":
                candidate[k + "_gap_pp"] = candidate[k + "_pct"] - control[k + "_pct"]
        return candidate

    for run in (*BASE, "r4B0", "r4B1"):
        if run in BASE:
            name, folder = BASE[run]
            source = folder + "/observations.json"
            report = data(source)
            profile = one(report["profiles"])
            item = judge["baselines"][name]
            check(
                report["baseline_id"] == name
                and profile["arm"]["requests"] == 200
                and profile["arm"]["source_seal_sha256"]
                == item["source_seal_sha256"]
                == r11["observations"][name]["hle"]["source_seal_sha256"],
                name,
            )
            quality_row = profile["quality"]
        else:
            name, source = run, R4
            item = judge["historical_r4"]["arms"][run[2:]]
            quality_row = r4[run[2:]]
        before = quality(quality_row["tracks"])
        rows = [r for r in evidence["decisions"] if r["run"] == run]
        after = verify_regrade(name, rows, before, item)
        pending = [
            t for t in targets if evidence["decisions"][t["index"] - 1]["run"] == run
        ]
        check(cap_tally(pending) == cap["runs"][name], name)
        accepted = Counter(
            evidence["decisions"][t["index"] - 1]["track"]
            for t in pending
            if t["votes"][0] == "correct"
        )
        yes = sum(accepted.values())
        no = len(pending) - yes
        add(
            name,
            "independent" if run in BASE else "historical",
            source,
            before,
            yes,
            no,
            regraded=after,
        )
        scored = {k: after[k][0] + accepted[k] for k in TRACKS}
        check(
            scores["scores"][name]
            == dict(
                original=totals(before)[0],
                rejudged=totals(after)[0],
                added_correct=yes,
                added_incorrect=no,
                correct=sum(scored.values()),
                incorrect=200 - sum(scored.values()),
                **scored,
            ),
            name,
        )
    compare("r4B0", "r4B1")

    decision = final["review"]
    check(
        decision["run"] == "r10B0"
        and decision["track"] == "revision"
        and decision["review_1"] == "incorrect"
        and decision["review_2"] == "correct"
        and decision["rule"] == "exact_final_answer"
        and decision["decision"] == "incorrect"
        and decision["reason"] == "undefined_at_required_case",
        "adjudication",
    )
    groups = {}
    reviews = evidence["reviews"]
    check(
        len(reviews) == prior["rows"] == 29 and len(evidence["tracks"]) == 16,
        "review count",
    )
    for name, track, group, a, b in reviews:
        check(
            name in evidence["tracks"]
            and track in TRACKS
            and a in OUTCOMES[:2]
            and b in OUTCOMES[:2]
            and groups.setdefault(group, (track, a, b)) == (track, a, b),
            name,
        )
        if a != b:
            check(
                (name, track, a, b) == ("r10B0", "revision", "incorrect", "correct"),
                name,
            )
    check(len(groups) == prior["unique_prompts"] == 26, "shared reviews")
    total_yes = total_no = total_split = 0
    for version in VERSIONS:
        for side in ("B0", "B1"):
            name = version + side
            before = evidence["tracks"][name]
            c, w, u = totals(before)
            if version in scores["references"]:
                check(
                    scores["references"][version][side]
                    == dict(correct=c, unresolved=u),
                    name,
                )
            if version == "r6":
                source = R6
                check(before == quality(r6[side]["tracks"]), name)
            elif version == "r11":
                source = R11
                check(before == quality(r11["paired_quality"]["hle"][side]), name)
            else:
                if version == "r10initial":
                    source = "hle-evidence.json"
                    arm = evidence["r10initial"]["B0" if side == "B0" else "r10"]
                elif version in TRIALS:
                    source = TRIALS[version]
                    arm = data(source)["measurements"]["hle"][
                        "B0" if side == "B0" else "candidate"
                    ]
                else:
                    source = HISTORY
                    m = one(one(history["entries"], version)["measurements"])
                    arm = one(m["arms"], "B0" if side == "B0" else version, "role")
                check(
                    (arm["requests"], arm["correct"], arm["unresolved"]) == (200, c, u),
                    name,
                )
            votes = [r for r in reviews if r[0] == name]
            check(
                all(sum(t == r[1] for r in votes) == before[t][2] for t in TRACKS), name
            )
            yes = sum(r[3] == r[4] == "correct" for r in votes)
            no = sum(r[3] == r[4] == "incorrect" for r in votes)
            split = u - yes - no
            total_yes += yes
            total_no += no
            total_split += split
            check(
                split == int(name == "r10B0")
                and prior["pairs"][version][side]
                == dict(
                    original=c,
                    unresolved=u,
                    added_correct=yes,
                    added_incorrect=no,
                    split=split,
                    missing=0,
                    correct=c + yes,
                ),
                name,
            )
            check(
                final["pairs"][version][side]
                == dict(correct=c + yes, incorrect=w + no + split, pending=0),
                name,
            )
            add(name, "comparison", source, before, yes, no, split)
        pair = compare(version + "B0", version + "B1")
        p = prior["pairs"][version]
        gap = pair["supplemental_gap_pp"]
        check(
            p["original_gap_pp"] == pair["original_gap_pp"]
            and p["gap_pp"] == final["pairs"][version]["gap_pp"] == gap
            and p["min_gap_pp"] == gap - p["B0"]["split"] / 2
            and p["max_gap_pp"] == gap + p["B1"]["split"] / 2,
            version,
        )
    check(
        final["total"]
        == dict(
            rows=len(reviews),
            correct=total_yes,
            incorrect=total_no + total_split,
            pending=0,
            adjudicated=total_split,
        ),
        "review total",
    )

    sr = data(SR)
    dev = prior["development"]
    check(
        dev["control"] == sr["control"] == "B1-r8"
        and dev["control_correct"] == result["r8B1"]["supplemental_correct"],
        "control",
    )
    for version in ("sr2", "sr4"):
        trial = one(one(sr["entries"], version)["rows"])
        base, candidate = trial["arms"]
        check(
            base["requests"] == candidate["requests"] == 200
            and [base["correct"], base["unresolved"]] == [52, 1],
            version,
        )
        c, u = candidate["correct"], candidate["unresolved"]
        if version == "sr4":
            extra = evidence["sr4"]
            check(
                extra["reviews"] == ["incorrect", "incorrect"]
                and extra["track"] == "revision"
                and totals(extra["stats"]) == [c, 200 - c - u, u]
                and u == 1,
                version,
            )
        else:
            check(u == 0 and trial["variant"] == "v2", version)
        check(
            dev[version]
            == dict(
                original=c,
                unresolved=u,
                added_correct=0,
                added_incorrect=u,
                split=0,
                correct=c,
            ),
            version,
        )
        add(version, "development", SR, [c, 200 - c - u, u], 0, u)
        compare("r8B1", version)
    check(len(result) == 23, "coverage")
    return list(result.values())


def diagnostics(root: Path):
    """Seven non-series solver arms. Keep all unresolved grades and original denominators."""
    rows = []

    def record(path, group, arm, tracks):
        stats = quality(tracks)
        c, w, u = totals(stats)
        rows.append(
            dict(
                experiment=group,
                arm=arm,
                source=path,
                selected=200,
                gold_selected=74,
                gold_correct=stats["gold"][0],
                gold_unresolved=stats["gold"][2],
                revision_selected=126,
                revision_correct=stats["revision"][0],
                revision_unresolved=stats["revision"][2],
                correct=c,
                incorrect=w,
                unresolved=u,
                original_pct=c / 2,
                supplemental_review="not_in_review_ledger",
            )
        )

    for version in ("r8", "r11"):
        path = f"data/controller-{version}-fixed-profiles-repeat-v1.json"
        doc = json.loads((root / path).read_bytes())
        profile = one(doc["profiles"])
        check(
            doc["engine_release"].endswith("-" + version)
            and profile["status"] == "complete",
            path,
        )
        for arm in ("direct", "controller"):
            row = profile[arm]
            check(
                row["arm"] == arm
                and row["dataset"] == "hle"
                and row["planned"] == row["returned"] == row["successful"] == 200,
                path,
            )
            q = row["quality"]
            for name, track in q["tracks"].items():
                for stat in ("total", "successes", "graded", "unresolved"):
                    subtotal = sum(
                        q["groups"][name + "/" + mode][stat]
                        for mode in ("image", "text")
                    )
                    check(subtotal == track[stat], path)
            record(path, version + "-controller-repeat", arm, q["tracks"])

    path = "data/greedy-bf16-v2-20261124/summary.json"
    doc = json.loads((root / path).read_bytes())
    check(
        doc["series_kind"] == "same-device-r10-development-comparison"
        and doc["formal_complete"] is False,
        path,
    )
    for arm, label in (
        ("original018", "B0"),
        ("bf16_v2", "B1"),
        ("frozen_r10", "frozen-r10"),
    ):
        for phase in ("hle-solver", "hle-judge"):
            stage = doc["workloads"][phase]
            check(
                stage["protocol"]["requests_per_arm"]
                == stage["arms"][arm]["projected_records"]
                == 200
                and stage["arms"][arm]["state"] == "sealed",
                path,
            )
        record(path, "greedy-bf16-v2", arm, doc["quality"]["hle-" + label])
    return rows
