"""Check archived B0/B1 workload arms. Source pointers are zero-based JSON Pointers.

Rows are observations, not independent trials. Native 4.1 timings are never
combined with server throughput. No interpolation between releases or devices.
"""

import json
import math
from decimal import Decimal

HISTORY = "engine-release-history-v1.json"
BASE = "original018-cann8.5.1"
FIVE = ["mmlu", "hle", "frontier", "swe", "terminal"]
COUNTS = dict(zip(FIVE, (200, 200, 160, 64, 48)))
C8 = ["4096-formal", "16384-formal"]
PHASES = C8 + ["32768-formal", "multi-tenant-formal"]
REAL = ["real-context-" + p for p in PHASES]
OFFICIAL = ["official-0.23.0", "candidate-0.28.0rc1-source", "official-0.30.0"]
OLD, NEW = "full-answer-b1-20261121-r10", "full-answer-b1-20261124-r10"


def require(condition, where):
    if not condition:
        raise ValueError("Incomplete or inconsistent B0/B1 evidence at " + where)


def near(x, y, where):
    require(math.isclose(float(x), float(y), rel_tol=1e-10, abs_tol=1e-10), where)


def rate(m, where):
    tokens = m.get("output_tokens", m.get("successful_output_tokens"))
    seconds = m.get("duration_seconds", m.get("cohort_wall_seconds"))
    published = m["output_tokens_per_second"]
    require(published > 0 and math.isfinite(published), where)
    calculated = None
    if tokens is not None and seconds is not None:
        require(type(tokens) is int and tokens > 0 and seconds > 0, where)
        calculated = tokens / seconds
        near(calculated, published, where)
    return tokens, seconds, published, calculated


def window_check(phase, overall, where):
    windows = phase["windows"]
    require([w["submission_window"] for w in windows] == list(range(5)), where)
    metrics = [w["metrics"] for w in windows]
    for m in metrics:
        require(rate(m, where)[3] is not None, where)
    for field in ("requests", "successful", "failed", "output_tokens"):
        require(sum(m[field] for m in metrics) == overall[field], where)
    return metrics


def revised_gate(revision, windows):
    audit = revision["assessment_4_3"]
    limit = {
        "throughput": 1.5,
        "ttft_p95": 2,
        "ttft_p99": 2,
        "tpot_p95": 1.25,
        "tpot_p99": 1.25,
    }
    passed = True
    for name, threshold in limit.items():
        if name == "throughput":
            values = [m["output_tokens_per_second"] for m in windows]
        else:
            field, quantile = name.split("_")
            values = [m[field + "_ms"][quantile] for m in windows]
        ratio = max(values) / min(values)
        near(ratio, audit["measured_window_ratios"][name], NEW + "/" + name)
        passed = passed and ratio <= threshold
    require(
        audit["milestone"]["met"] and audit["final"]["met"] is passed and not passed,
        NEW + "/4.3",
    )


def collect(root):
    """Return one row per reported arm. Blanks are unavailable or not applicable."""

    def read(name):
        return json.loads((root / "data" / name).read_bytes())

    rows = []
    hist = read(HISTORY)
    coverage_file = "r11-comparison-coverage-v1.json"
    coverage = read(coverage_file)
    quote = coverage["rental_quote"]
    cost_rate = (
        2 * quote["cny_per_card_month"] * 1e6 / (quote["days_per_month"] * 86400)
    )
    reviewed = set()

    def add(
        source, pointer, scope, version, task, role, m, *, match=None, sparse=False
    ):
        tokens, sec, reported, check = rate(m, source + pointer)
        require(sparse or check is not None, source + pointer)
        n = m.get("requests", m.get("recorded"))
        failed = m.get("failed")
        if task in COUNTS and not (sparse and n is None):
            require(n == COUNTS[task], source + pointer)
        if "successful" in m and failed is not None:
            require(n == m["successful"] + failed, source + pointer)
        other = {}
        if match:
            other = coverage["observations"][match][task]
            require(
                other["requests"] == n and other["output_tokens"] == tokens,
                match + task,
            )
            require(
                m["source_seal_sha256"] == other["source_seal_sha256"], match + task
            )
            near(sec, other["duration_seconds"], match + task)
            near(
                cost_rate / check,
                other["estimated_cny_per_million_output_tokens"],
                match + task,
            )
            reviewed.add((match, task))

        def latency(kind, stat):
            key = f"mean_{kind}_ms" if stat == "mean" else f"{kind}_{stat}_ms"
            return m.get(key, m.get(kind + "_ms", {}).get(stat, other.get(key)))

        rows.append(
            dict(
                source="data/" + source,
                pointer=pointer,
                scope=scope,
                version=version,
                task=task,
                arm=role,
                requests=n,
                failed=failed,
                output_tokens=tokens,
                seconds=sec,
                output_tok_s=reported,
                checked_tok_s=check,
                status="rate_verified" if check is not None else "reported_rate_only",
                **{
                    f"{k}_{s}_ms": latency(k, s)
                    for k in ("ttft", "tpot")
                    for s in ("mean", "p95", "p99")
                },
                coverage_version=match,
                estimated_cny_per_million_tokens=other.get(
                    "estimated_cny_per_million_output_tokens"
                ),
                ai_core_sample_mean_pct=other.get("ai_core_sample_mean_percent"),
                ai_core_window_mean_pct=other.get("ai_core_window_mean_percent"),
            )
        )

    def native(source, path, version, role, arm, *, original=False, report=None):
        reps = arm.get("repetitions", [])
        label = source + path
        if reps:
            require([p["repetition"] for p in reps] == [1, 2, 3], label)
            seconds = sum(Decimal(str(p["T_seconds"])) for p in reps)
            require(all(float(p["T_seconds"]) > 0 for p in reps), label)
        else:
            require(source == coverage_file, label)
            seconds = Decimal(arm["T_seconds"])
        require(seconds > 0, label)
        row = dict(
            source="data/" + source,
            pointer=path,
            scope="native_4.1",
            version=version,
            arm=role,
            task="mmlu200_out256",
            seconds=str(seconds),
            status="timing_only_4.1_ineligible"
            if original
            else "interval_arithmetic_verified",
        )
        row.update({f"rep_{i + 1}_seconds": v["T_seconds"] for i, v in enumerate(reps)})
        if original:
            require(
                arm.get("F_interval") is None and arm.get("efficiency_percent") is None,
                label,
            )
            row["output_tokens"] = sum(p["output_tokens"] for p in reps)
            require(row["output_tokens"] == 3 * 200 * 256, label)
        else:
            require(seconds == Decimal(str(arm["T_seconds"])), label)
            f = [int(x) for x in arm["F_interval"]]
            require(0 < f[0] <= f[1], label)
            if reps:
                for i in range(2):
                    require(sum(int(r["F_interval"][i]) for r in reps) == f[i], label)
            proof = report if report is not None else arm
            if report is not None:
                require(
                    report["F_interval"] == f
                    and Decimal(report["T_seconds"]) == seconds,
                    label,
                )
            tflops = [Decimal(v) / (seconds * Decimal("2e12")) for v in f]
            recorded = proof.get(
                "tflops_per_card_interval",
                proof.get("achieved_tflops_per_card_interval"),
            )
            if recorded:
                for i in range(2):
                    near(tflops[i], recorded[i], label)
            ref = proof["reference_tflops_per_card_upper"]
            pct = proof.get(
                "efficiency_lower_percent",
                proof.get("reference_normalized_lower_percent"),
            )
            near(100 * tflops[0] / Decimal(str(ref)), pct, label)
            row.update(
                flops_lower=f[0],
                flops_upper=f[1],
                tflops_per_card_lower=str(tflops[0]),
                tflops_per_card_upper=str(tflops[1]),
                ref_tflops_per_card_upper=ref,
                efficiency_lower_pct=pct,
            )
        rows.append(row)

    def contexts(source, path, release, comps, revision=None):
        require([p["phase"] for p in comps] == PHASES, source + path)
        for j, comp in enumerate(comps):
            arms = comp.get("arms", comp)
            for role in ("B0", "B1"):
                phase = arms[role]
                pos = f"{path}/{j}/" + ("arms/" if "arms" in comp else "") + role
                require(phase["phase"] == comp["phase"], path)
                windows = window_check(phase, phase["metrics"], pos)
                if revision and role == "B1" and j == 2:
                    revised_gate(revision, windows)
                add(
                    source,
                    pos + "/metrics",
                    "context_supplement",
                    BASE if role == "B0" else release,
                    REAL[j],
                    role,
                    phase["metrics"],
                )
            ratio = (
                arms["B1"]["metrics"]["output_tokens_per_second"]
                / arms["B0"]["metrics"]["output_tokens_per_second"]
            )
            near(ratio, comp["throughput_ratio"], source + path)

    expected = {
        "r4": ["mmlu200"] + C8,
        "r5": [],
        "r6": [],
        "r7": ["4096", "16384"],
        "r8": FIVE,
        "r9": FIVE + C8,
        "r10": FIVE + C8,
        "r11": FIVE + REAL,
    }
    require([e["id"] for e in hist["entries"]] == list(expected), HISTORY)
    require(hist["baseline"]["id"] == BASE, HISTORY)
    old = hist["archived_r10"]
    new, latest = hist["entries"][-2:]
    revision = new["r10_revision"]
    require(
        old["release"] == OLD
        and new["release"] == NEW
        and revision["previous_version"]
        == old["stable_evidence"]["pypi_version"]
        == "2026.11.21.10"
        and revision["pypi_version"] == "2026.11.24.10",
        NEW,
    )
    require(
        coverage["release"] == latest["release"]
        and coverage["paired_baseline"] == BASE,
        coverage_file,
    )
    for i, entry in enumerate(hist["entries"] + [old]):
        group, release = entry["id"], entry["release"]
        path = "/archived_r10" if entry is old else f"/entries/{i}"
        require(entry["baseline_id"] == BASE, path)
        for kind in (
            ["measurements", "development_measurements"]
            if group == "r7"
            else ["measurements"]
        ):
            dev = kind == "development_measurements"
            measures = entry[kind]
            require([m["id"] for m in measures] == expected[group], path)
            for j, task in enumerate(measures):
                require(
                    [a["role"] for a in task["arms"]] == ["r6" if dev else "B0", group],
                    path,
                )
                for k, arm in enumerate(task["arms"]):
                    version = release if k else ("r6" if dev else BASE)
                    add(
                        HISTORY,
                        f"{path}/{kind}/{j}/arms/{k}",
                        "development" if dev else release,
                        version,
                        task["id"],
                        arm["role"],
                        arm,
                        match=("r11" if k else BASE) if group == "r11" else None,
                    )
        if group in ("r8", "r9", "r10") and entry is not old:
            ctx = entry["context_tenant_supplement"]
            require(ctx["engine_release"] == release, path)
            contexts(
                HISTORY,
                path + "/context_tenant_supplement/comparisons",
                release,
                ctx["comparisons"],
                revision if group == "r10" else None,
            )
            for role in ("B0", "B1"):
                native(
                    HISTORY,
                    path + "/compute_reference/arms/" + role,
                    BASE if role == "B0" else release,
                    role,
                    entry["compute_reference"]["arms"][role],
                )

    # Reused fixed-five and C8 measurements are identifiable by their seals.
    # This check does not transfer the candidate's 4.1/4.3 to the stable release.
    file = "r10-contiguous-restore-fixed-five-20261121/summary.json"
    prior = read(file)
    require(
        prior["release"] == OLD + "-contiguous-restore"
        and prior["baseline_id"] == BASE,
        file,
    )
    for m in old["measurements"]:
        for arm, role in zip(m["arms"], ("B0", "candidate")):
            other = prior["measurements"][m["id"]][role]
            for k in (
                "requests",
                "output_tokens",
                "duration_seconds",
                "output_tokens_per_second",
                "source_seal_sha256",
            ):
                require(arm[k] == other[k], file + "/" + m["id"] + "/" + role + "/" + k)

    # The stable 11/21 release retained the V2 native measurements.
    # Keep them separate from the V5 context rerun and the patched B0 study.
    f = "r10-v2-assessment-20261122.json"
    entry = read(f)["candidates"]["contiguous-restore"]
    stable_id = old["stable_evidence"]
    assessed = entry["targets"]["4.1"]
    identity = entry["targets"]["4.3"]["candidate_runtime"]
    require(
        entry["selection"]["release"]
        == stable_id["measured_release"]
        == assessed["native"]["release"]
        == prior["release"]
        and entry["selection"]["baseline_id"] == BASE
        and identity["runtime_overlay_sha256"] == stable_id["runtime_overlay_sha256"]
        and entry["fixed_five"] in old["sources"],
        f,
    )
    for role in ("B0", "B1"):
        m = assessed["native"]["arms"][role]
        native(
            f,
            "/candidates/contiguous-restore/targets/4.1/native/arms/" + role,
            BASE if role == "B0" else OLD,
            role,
            m,
        )
        row = rows[-1]
        row["scope"] = "native_4.1_r10_v2_reused"
        near(
            row["tflops_per_card_lower"],
            assessed["achieved_tflops_per_card_lower"][role],
            f,
        )
        near(row["efficiency_lower_pct"], assessed["efficiency_lower_percent"][role], f)

    # Preserve the official 11/21 release and isolated experiment separately.
    # Their B0 is reused. Both use linear interpolation, unlike the revised
    # release's nearest-rank analysis. Only their aggregate window ratios exist.
    f = "extra/r10-context.json"
    extra = read(f)
    prior = extra["official_r10"]
    near(
        revision["previous_b1_throughput_32k"],
        prior["phases"][PHASES[2]]["B1"]["output_tokens_per_second"],
        f,
    )
    limits = {
        "throughput": 1.5,
        "ttft_p95": 2,
        "ttft_p99": 2,
        "tpot_p95": 1.25,
        "tpot_p99": 1.25,
    }
    for key, version in (
        ("official_r10", OLD),
        ("isolated_r10_candidate", "isolated_r10_candidate"),
    ):
        phases = extra[key]["phases"]
        decision = extra[key]["decision_4_3"]
        require(
            set(phases) == set(PHASES)
            and decision["percentile_method"] == "linear_interpolation_(n-1)q",
            f,
        )
        require(extra[key]["arm_seals"]["B0"] == prior["arm_seals"]["B0"], f)
        for i, phase in enumerate(PHASES):
            require(phases[phase]["B0"] == prior["phases"][phase]["B0"], f)
            for role in ("B0", "B1"):
                add(
                    f,
                    f"/{key}/phases/{phase}/{role}",
                    key,
                    BASE if role == "B0" else version,
                    REAL[i],
                    role,
                    phases[phase][role],
                )
        small, large = (phases[p]["B1"] for p in C8)
        interim = True
        final = True
        for name, threshold in limits.items():
            if name == "throughput":
                ratio = (
                    large["output_tokens_per_second"]
                    / small["output_tokens_per_second"]
                )
                interim = interim and ratio >= 0.5
            else:
                metric, percentile = name.split("_")
                ratio = (
                    large[metric + "_ms"][percentile]
                    / small[metric + "_ms"][percentile]
                )
                interim = interim and ratio <= (3 if metric == "ttft" else 2)
            near(ratio, decision["measured_ratios"][name], key)
            final = (
                final
                and 1 <= float(decision["measured_window_ratios"][name]) <= threshold
            )
        require(
            decision["milestone"]["met"] is interim
            and decision["final"]["met"] is final,
            key,
        )
        require(interim == final == (key == "isolated_r10_candidate"), key)

    r6file = "five-datasets-r6-20261114/summary-public-v3.json"
    r6 = read(r6file)
    release = r6["runtime"]["engine_release"]
    require(
        release == hist["entries"][2]["release"]
        and [d["id"] for d in r6["datasets"]] == FIVE,
        r6file,
    )
    for role in ("B0", "B1"):
        for j, ds in enumerate(r6["datasets"]):
            add(
                r6file,
                f"/datasets/{j}/arms/{role}",
                release,
                BASE if role == "B0" else release,
                ds["id"],
                role,
                ds["arms"][role],
            )
        for task in C8:
            add(
                r6file,
                f"/continuous/{role}/groups/{task}",
                release,
                BASE if role == "B0" else release,
                task,
                role,
                r6["continuous"][role]["groups"][task],
            )
    contexts(
        r6file,
        "/acceptance_supplement/comparisons",
        release,
        r6["acceptance_supplement"]["comparisons"],
    )
    f = "r8-continuous-20261117/summary-v1.json"
    groups = read(f)["groups"]
    for role in ("B0", "B1"):
        for task in C8:
            add(
                f,
                f"/groups/{role}/{task}",
                "r8_first_c8",
                BASE if role == "B0" else "r8",
                task,
                role,
                groups[role][task],
            )
    f = "sr-development-results-v1.json"
    sr = read(f)
    require(
        sr["control"] == "B1-r8"
        and [e["id"] for e in sr["entries"]] == ["sr1", "sr2", "sr4"],
        f,
    )
    for i, entry in enumerate(sr["entries"]):
        tasks = (
            [["mmlu"] + C8, FIVE + C8, FIVE + C8 + ["4096-repeat", "16384-repeat"]]
        )[i]
        require([m["id"] for m in entry["rows"]] == tasks, f)
        for j, task in enumerate(entry["rows"]):
            require(len(task["arms"]) == 2, f)
            for k, arm in enumerate(task["arms"]):
                role = entry["id"] if k else sr["control"]
                add(
                    f,
                    f"/entries/{i}/rows/{j}/arms/{k}",
                    "development_" + entry["id"],
                    role,
                    task["id"],
                    role,
                    arm,
                    sparse=True,
                )
                rows[-1]["variant"] = task["variant"]

    f = "fixed-b0-original018-v1.json"
    original = read(f)
    require(
        original["baseline"]["id"] == BASE
        and [p["id"] for p in original["profiles"]] == FIVE,
        f,
    )
    for i, prof in enumerate(original["profiles"]):
        add(f, f"/profiles/{i}/arm", "fixed_b0", BASE, prof["id"], "B0", prof["arm"])
    obs = original["context"]["observations"]
    require([p["phase"] for p in obs] == PHASES, f)
    for i, p in enumerate(obs):
        window_check(p["B0"], p["B0"]["metrics"], f)
        add(
            f,
            f"/context/observations/{i}/B0/metrics",
            "fixed_b0",
            BASE,
            REAL[i],
            "B0",
            p["B0"]["metrics"],
        )
    four = read("b0-four-indicators-20261125-v1/report.json")["baselines"]
    native(
        f,
        "/compute/arm",
        BASE,
        "B0",
        original["compute"]["arm"],
        report=four[BASE]["4.1"],
    )

    ids = ["023", "028-source", "030"]
    require([b["id"] for b in hist["comparison_baselines"]] == OFFICIAL, HISTORY)
    for version, short in zip(OFFICIAL, ids):
        f = f"official-b0-original-sse-replay-20261125-v1/official-b0-{short}-observations.json"
        data = read(f)
        require(
            data["baseline_id"] == version
            and data["pairs"] is None
            and sorted(p["id"] for p in data["profiles"]) == sorted(FIVE + REAL + C8),
            f,
        )
        for i, p in enumerate(data["profiles"]):
            require(p["arm"]["role"] == "B0", f)
            if p["id"] in REAL:
                window_check(p, p["arm"], f)
            add(
                f,
                f"/profiles/{i}/arm",
                "independent_b0",
                version,
                p["id"],
                "B0",
                p["arm"],
                match=version,
            )
        require(
            data["necessary_work_certified"] is False
            and data["F"] is None
            and data["automatic_ft_audit"]["status"] == "ineligible"
            and data["efficiency_percent"] is None,
            f,
        )
        native(f, "/native_timing", version, "B0", data["native_timing"], original=True)

    f = "r10-stable-patched-b0-ft-20261123-v1/report.json"
    stable = read(f)
    require(
        stable["B1"]["release"] == OLD
        and stable["B1"]["package_version"] == "2026.11.21.10",
        f,
    )
    native(f, "/B1", OLD, "B1", stable["B1"])
    rows[-1]["scope"] = "native_4.1_r10_vs_patched_b0"
    for v, original_version in zip(["0.23.0", "0.28.0rc1-source", "0.30.0"], OFFICIAL):
        report = four[original_version]["4.1"]
        version = v + "-selected-kv-prefix-repair"
        require(report["identity"] == version, version)
        if v == "0.28.0rc1-source":
            f = "b0-four-indicators-20261125-v1/0.28-prefix-repair-4.1.json"
            patch = read(f)
            path = ""
        else:
            f = "b0-mtp-kv-prefix-repair-v1/report.json"
            patch = read(f)["versions"][v]
            path = "/versions/" + v
            paired = stable["pairs"][v]["B0"]
            require(
                paired["F_interval"] == patch["F_interval"]
                and paired["T_seconds"] == patch["T_seconds"]
                and paired["source_variant"] == "selected-kv-prefix-repair",
                v,
            )
            bounds = stable["pairs"][v]["B1_over_B0_effective_compute_interval"]
            for index in (0, 1):
                b1 = stable["B1"]
                ratio = (
                    int(b1["F_interval"][index])
                    * float(paired["T_seconds"])
                    / (int(paired["F_interval"][1 - index]) * float(b1["T_seconds"]))
                )
                near(ratio, bounds[index], "R10/" + v)
        native(f, path, version, "B0", patch, report=report)

    f = "r11-35b-synthetic-c8-20261230-v1.json"
    synth = read(f)
    require(
        synth["release"] == latest["release"]
        and synth["paired"] is False
        and [p["id"] for p in synth["profiles"]] == C8,
        f,
    )
    for j, p in enumerate(synth["profiles"]):
        task = p["id"]
        add(
            f,
            f"/profiles/{j}/arm",
            "independent_c8",
            synth["release"],
            task,
            "B1",
            p["arm"],
            match="r11",
        )
        m = coverage["observations"][BASE][task]
        require(m["historical_only"] is True, task)
        historical = "r10-35b-paired-full-20261125/continuous-c8.json"
        previous = read(historical)
        require(
            previous["engine_release"] == NEW and previous["baseline_id"] == BASE,
            historical,
        )
        raw = previous["arms"]["B0"]
        add(
            historical,
            f"/arms/B0/formal/{task}",
            "historical_c8_" + NEW,
            BASE,
            task,
            "B0",
            dict(raw["formal"][task], source_seal_sha256=raw["source_seal"]),
            match=BASE,
        )
    require(
        reviewed
        == {(b, t) for b in OFFICIAL + [BASE, "r11"] for t in FIVE + REAL + C8},
        coverage_file,
    )
    for role in ("B0", "B1"):
        m = coverage["paired_native"][role]
        native(
            coverage_file,
            "/paired_native/" + role,
            BASE if role == "B0" else latest["release"],
            role,
            m,
        )
    near(
        latest["full_acceptance"]["targets"]["4.1"]["efficiency_lower_percent"],
        coverage["paired_native"]["B1"]["efficiency_lower_percent"],
        coverage_file,
    )
    columns = dict.fromkeys(k for row in rows for k in row)
    return [columns | row for row in rows]
