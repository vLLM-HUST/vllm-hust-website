"""Run from an extracted public bundle. Only the Python 3.10+ standard library is used."""

import csv
from collections import Counter
from pathlib import Path
import hashlib
import io
import json
import math
import re
import runpy
import sys

SEAL = "@SHA256SUMS@"
COMMAND = "python -I -B -X utf8 verify.py"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def finite(s):
    x = float(s)
    require(math.isfinite(x), "Non-finite number")
    return x


def load(f):
    return json.loads(f.read_bytes(), parse_float=finite, parse_constant=finite)


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def integrity(root, seal):
    sums = root / "SHA256SUMS"
    require(digest(sums) == seal, "Invalid SHA256SUMS")
    checked = {}
    for line in sums.read_text("utf8").splitlines():
        code, name = line.split("  ", 1)
        f = root / name
        require(
            name not in checked
            and not f.is_symlink()
            and f.resolve().is_relative_to(root.resolve())
            and f.is_file()
            and digest(f) == code,
            "Missing or changed: " + name,
        )
        checked[name] = code
        if f.suffix == ".json":
            load(f)
    for prefix in ("data", "assets", "expected", "replay"):
        for p in (root / prefix).rglob("*"):
            if p.is_file():
                require(
                    p.relative_to(root).as_posix() in checked,
                    "Unlisted input " + p.name,
                )
    info = load(root / "snapshot.json")
    with (root / "sources.csv").open(encoding="utf8", newline="") as f:
        sources = list(csv.DictReader(f))
    require(
        len({r["source"] for r in sources})
        == len(sources)
        == info["manifest_entries"] + info["other_sources"],
        "Source count mismatch",
    )
    included = set()
    for r in sources:
        k = r["file"]
        if not k:
            require(
                r["category"] in ("non_measurement", "presentation", "utility"),
                "Missing export " + r["source"],
            )
            continue
        require(
            k not in included
            and checked.get(k) == r["sha256"]
            and (root / k).stat().st_size == int(r["bytes"]),
            k,
        )
        included.add(k)
    require(len(included) == info["exported"], "Incomplete data files")
    return info


def csv_bytes(rows):
    s = io.StringIO(newline="")
    w = csv.DictWriter(s, fieldnames=list(rows[0]))
    w.writeheader()
    for row in rows:
        # Treat labels in exported spreadsheet files as text.
        w.writerow(
            {
                k: "'" + v
                if isinstance(v, str)
                and v.lstrip().startswith(("=", "@", "+", "-"))
                and not re.fullmatch(r"-?[0-9.]+", v)
                else v
                for k, v in row.items()
            }
        )
    return s.getvalue().encode()


def comparison(csv_data, sample):
    def fields(blob):
        return list(csv.reader(io.StringIO(blob.decode("utf8"), newline="")))

    a, b = fields(csv_data), fields(sample)
    require(len(a) == len(b), "Unexpected result count")
    for i, (left, right) in enumerate(zip(a, b), 1):
        require(len(left) == len(right), "Changed columns")
        for x, y in zip(left, right):
            if x != y:
                require(
                    "." in x
                    and "." in y
                    and math.isclose(
                        finite(x), finite(y), abs_tol=1e-12, rel_tol=1e-12
                    ),
                    f"Changed result at row {i}",
                )


def matrices(data):
    solutions = load(data / "dataset-matrix-v1.json")
    rows = []
    for r in solutions["records"]:
        p = r["performance"] or {}
        if p.get("request_throughput") and p.get("duration"):
            require(
                math.isclose(
                    p["completed"] / p["duration"],
                    p["request_throughput"],
                    rel_tol=1e-8,
                ),
                r["id"],
            )
        for q in r["quality"]:
            score = q["correct"] / q["total"]
            require(
                0 <= score <= 1 and math.isclose(q["value"], score, rel_tol=1e-9),
                r["id"],
            )
            rows.append(
                dict(
                    record=r["id"],
                    label=q["label"],
                    correct=q["correct"],
                    total=q["total"],
                    fraction=score,
                )
            )
    validation = []
    for file in sorted(data.glob("dataset_validation*.json")):
        seen = set()
        for r in load(file).get("results", []):
            key = (r["dataset_id"], r["metric_id"])
            require(key not in seen, "Duplicate cell " + str(key))
            seen.add(key)
            a, b = r.get("baseline_value"), r.get("value")
            status = r["status"]
            if status in ("not_applicable", "not_tested"):
                require(a is None and b is None, str(key))
            elif status == "baseline_only":
                require(a is not None and b is None, str(key))
            else:
                require(
                    status == "passed" and a is not None and b is not None, str(key)
                )
            validation.append(
                dict(
                    source=file.name,
                    dataset=key[0],
                    metric=key[1],
                    status=status,
                    baseline=a,
                    value=b,
                )
            )
    return rows, validation


def leaderboards(data):
    board = []
    live = load(data / "leaderboard_frontier.json")
    for kind, entries in [
        ("points", live["points"]),
        ("archived_points", live["archived_points"]),
        *(
            (name, load(data / ("leaderboard_" + name + ".json")))
            for name in ("single", "multi", "historical")
        ),
    ]:
        ids = set()
        for entry in entries:
            key = entry.get("id") or entry["entry_id"]
            require(key and key not in ids, "Invalid leaderboard key")
            ids.add(key)
            metrics = entry["metrics"]
            require("output_tps" in metrics or "throughput_tps" in metrics, key)
            for field, value in metrics.items():
                board.append(
                    dict(group=kind, entry=key, metric=field, reported_value=value)
                )
    return board


def trials(data):
    with (data / "optimization-exploration-20261115-v1/all-trials.csv").open(
        encoding="utf8", newline=""
    ) as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["checked_output_tok_s"] = ""
        if row["state"] == "sealed-failed":
            require(row["failure"] and row["timing_eligible"] == "False", row["point"])
            continue
        rate = int(row["output_tokens"]) / finite(row["duration_seconds"])
        require(
            math.isclose(rate, finite(row["output_tokens_per_second"]), rel_tol=1e-8),
            row["point"],
        )
        row["checked_output_tok_s"] = rate
    return rows


def reconcile(arms, sr):
    """Resolve SR measurements using the original candidate or frozen control."""
    refs = {r["publication"]: r for r in sr}
    require(len(refs) == len(sr), "Duplicate SR record")
    for row in arms:
        row["supplement"] = None
        if row["status"] != "reported_rate_only":
            continue
        key = row["source"] + "#" + row["pointer"]
        ref = refs.pop(key)
        require(
            ref["task"] == row["task"] and ref["reported_tok_s"] == row["output_tok_s"],
            key,
        )
        row["supplement"] = ref["check_source"]
        row.update(
            requests=ref["check_requests"],
            output_tokens=ref["check_tokens"],
            seconds=ref["check_seconds"],
            checked_tok_s=ref["check_tok_s"],
            status="reused_control_verified"
            if ref["status"] == "reused_control_verified"
            else "supplement_verified",
        )
    require(not refs, "Unlinked SR evidence")


def calculate(root):
    catalog = load(root / "records.json")
    pairs, rates, (archives, changes) = runpy.run_path(str(root / "recompute.py"))[
        "calculate"
    ](catalog)
    require(
        len({(p["record"], p["workload"], p["variant"]) for p in pairs}) == len(pairs),
        "Duplicate pair",
    )
    for row in pairs:
        a, b = row["control_tok_s"], row["candidate_tok_s"]
        require(
            math.isclose(row["throughput_change_pct"], (b - a) * 100 / a, abs_tol=1e-9)
            and math.isclose(row["equal_rate_cost_ratio"], a / b),
            "Pair arithmetic",
        )
    arms = runpy.run_path(str(root / "arms.py"))["collect"](root)
    sr_checks = runpy.run_path(str(root / "sr_rates.py"))
    sr = sr_checks["collect"](root)
    reconcile(arms, sr)
    pair_checks = runpy.run_path(str(root / "pair_inputs.py"))
    inputs = pair_checks["collect"](root, catalog, pairs, sr)
    hle = runpy.run_path(str(root / "hle.py"))
    data = root / "data"
    matrix, validation = matrices(data)
    archived = [dict(row) for row in validation]
    service = runpy.run_path(str(root / "serving.py"))
    service["verify_sessions"](data)
    serving, resolved = service["collect"](data, validation)
    result = {
        "ratios": pairs,
        "pair_inputs": inputs,
        "measurements": arms,
        "sr_inputs": sr,
        "sr_additional": sr_checks["additional"](root),
        "hle": hle["collect"](root),
        "hle_diagnostics": hle["diagnostics"](root)
        + pair_checks["diagnostic_rows"](root),
        "accuracy": matrix,
        "validation_archive": archived,
        "validation": validation,
        "serving": serving,
        "specialist": service["specialist"](data, serving),
        "hermes_diagnostics": service["hermes_diagnostics"](data),
        **runpy.run_path(str(root / "tau14.py"))["collect"](data),
        "serving_history": service["history"](data),
        "leaderboard": leaderboards(data),
        "trials": trials(data),
    }
    coverage = load(data / "r11-comparison-coverage-v1.json")
    if "historical_tails" in coverage:
        historical = runpy.run_path(str(root / "historical_tails.py"))
        result["historical_tails"] = historical["verify"](
            coverage["historical_tails"], data, coverage
        )
    evidence = load(data / "serving-coverage-v1.json")
    if "extra_checks" in evidence:
        more = runpy.run_path(str(root / "live_gaps.py"))["collect"]
        result.update(
            more(
                evidence["extra_checks"],
                evidence["tau14_retest"],
                evidence["profiles"]["14b"]["model_files"]["tokenizer.json"]["sha256"],
            )
        )
    validation_status = Counter(r["status"] for r in validation)
    validation_status.setdefault("not_tested", 0)
    stats = dict(
        rows={k: len(v) for k, v in result.items()},
        token_time_checks=rates,
        full_pair_side_checks=2 * len(inputs),
        diagnostic_unresolved=sum(x["unresolved"] for x in result["hle_diagnostics"]),
        archive_fields=archives,
        c15_deltas=changes,
        measurement_status=dict(Counter(r["status"] for r in arms)),
        sr_status=dict(Counter(r["status"] for r in sr)),
        validation_status=dict(validation_status),
        historical_status=dict(Counter(r["status"] for r in archived)),
        serving_resolution=resolved,
        specialist_status=dict(Counter(r["status"] for r in result["specialist"])),
    )
    return {name + ".csv": csv_bytes(rows) for name, rows in result.items()}, stats


def verify(root, seal=SEAL):
    info = integrity(root, seal)
    files, stats = calculate(root)
    require(stats == info["checks"], "Coverage differs from snapshot")
    out = root / "results"
    require(not out.is_symlink(), "Unexpected results symlink")
    for k, v in files.items():
        comparison(v, (root / "expected" / k).read_bytes())
        f = out / k
        if f.exists():
            require(f.is_file() and not f.is_symlink(), "Cannot use " + str(f))
            comparison(v, f.read_bytes())
    out.mkdir(exist_ok=True)
    for name, body in files.items():
        path = out / name
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(body)
    print("PASS", info["publication"])
    print("CSV rows:", stats["rows"])
    print("Measurement status:", stats["measurement_status"])
    print(
        "Paired rates checked from output counts and elapsed time:",
        stats["full_pair_side_checks"],
    )
    print("SR evidence:", stats["sr_status"])
    print("Validation cells:", stats["validation_status"])
    print("Historical placeholders:", stats["serving_resolution"])
    print("Separate specialist cells:", stats["specialist_status"])
    print(
        "See results/. Missing values stay blank. Arithmetic and coverage checks only."
    )


if __name__ == "__main__":
    try:
        verify(Path(__file__).resolve().parent)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        ArithmeticError,
        AssertionError,
    ) as error:
        print("FAIL:", error, file=sys.stderr)
        sys.exit(1)
