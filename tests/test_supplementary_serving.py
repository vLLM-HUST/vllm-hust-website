"""Validated against the benchmark revision checked out by website CI."""

from pathlib import Path
import copy
import json
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[1]
CHECKS = runpy.run_path(str(ROOT / "scripts/reproduction/serving.py"))
DATA = ROOT / "data"


def test_measured_counts_and_latency():
    # Small synthetic scalars for arithmetic testing, no benchmark claim.
    value = dict(
        planned=200,
        completed=200,
        failed=0,
        requests=[[1, 1.0]] * 200,
        start="2000-01-01T00:00:00+00:00",
        end="2000-01-01T00:00:03+00:00",
        seconds=2,
        input_tokens=200,
        counter_prompt=200,
        output_tokens=51200,
        counter_generation=51200,
        output_range=[256, 256],
        mean_e2el_ms=1255,
        client_exit=0,
        input_sha256="0" * 64,
        raw_sha256="1" * 64,
        values=[100, 25600, 25700, 1000, 1, 100],
    )
    calculate = CHECKS["measured"]
    assert list(calculate(value)) == value["values"]
    for key in [
        "seconds",
        "counter_prompt",
        "counter_generation",
        "mean_e2el_ms",
        "client_exit",
        "planned",
        "failed",
    ]:
        changed = copy.deepcopy(value)
        changed[key] += 1
        with pytest.raises(ValueError):
            calculate(changed)


def test_all_legacy_gaps_have_one_disposition(tmp_path):
    data = DATA / CHECKS["REPORT"]
    if not data.exists():
        pytest.skip("Run after benchmark materialization")
    original = json.loads(data.read_bytes())
    verify = runpy.run_path(str(ROOT / "scripts/reproduction/verify.py"))
    _, matrix = verify["matrices"](DATA)
    CHECKS["verify_sessions"](DATA)
    cells, counts = CHECKS["collect"](DATA, copy.deepcopy(matrix))
    missing = {
        (r["source"], r["dataset"], r["metric"])
        for r in matrix
        if r["status"] == "not_tested"
    }
    assert {(r["source"], r["dataset"], r["metric"]) for r in cells} == missing
    assert sum(counts.values()) == len(missing)
    reference = CHECKS["REFERENCE"]
    (tmp_path / reference).write_bytes((DATA / reference).read_bytes())
    for error in ("duplicate", "wrong-link", "bad-value", "missing-receipt"):
        doc = copy.deepcopy(original)
        groups = doc["groups"]
        if error == "duplicate":
            groups.append(groups[0])
        elif error == "wrong-link":
            next(g for g in groups if g["kind"] == "reused")["values"][0] += 1
        elif error == "bad-value":
            next(g for g in groups if g["kind"] == "measured")["run"]["values"][-1] += 1
        else:
            if not counts.get("restricted"):
                continue
            next(g for g in groups if g["kind"] == "restricted")["receipt"][
                "checked"
            ] = False
        (tmp_path / data.name).write_text(json.dumps(doc), encoding="utf-8")
        with pytest.raises(ValueError):
            CHECKS["collect"](tmp_path, copy.deepcopy(matrix))
    for error in ("request-count", "client-exit", "release", "model-config", "raw"):
        doc = copy.deepcopy(original)
        session = doc["sessions"]["35b"]
        if error == "request-count":
            session["chat_requests_http_200"] -= 1
        elif error == "client-exit":
            session["stopped"] = session["ready"]
        elif error == "release":
            session["post_run_idle"] = False
        elif error == "model-config":
            doc["profiles"]["35b"]["config_sha256"] = "0" * 64
        else:
            runs = [g["run"] for g in doc["groups"] if g["kind"] == "measured"]
            runs[1]["raw_sha256"] = runs[0]["raw_sha256"]
        (tmp_path / data.name).write_text(json.dumps(doc), encoding="utf-8")
        with pytest.raises(ValueError):
            CHECKS["verify_sessions"](tmp_path)

    for error in ("session", "model", "wrong-profile", "outside"):
        doc = copy.deepcopy(original)
        row = next(g for g in doc["groups"] if "session_id" in g)
        run = doc["sessions"][row["session_id"]]
        if error == "session":
            row["session_id"] = "unknown"
        elif error == "model":
            run["model"] = "14b" if row["model"] == "35b" else "35b"
        elif error == "wrong-profile":
            run["model_config_sha256"] = "0" * 64
        else:
            row["date"] = run["started"]
        (tmp_path / data.name).write_text(json.dumps(doc), encoding="utf8")
        with pytest.raises(ValueError):
            CHECKS["verify_sessions"](tmp_path)


def test_specialist_variable_length_arithmetic():
    # Unsorted, overlapping requests with one single-token output and a failure.
    run = {
        "requests": [
            [3.5, 4, 4.125, 2, 1, 1],
            [2, 2.25, 2.75, 5, 3, 1],
            [2.25, 3, 4.5, 6, 6, 1],
            [5, None, 6, 110, 6, 0],
        ],
        "calls": 4,
        "success": 3,
        "metrics": [0.75, 2.5, 5.75, 500, 275, 75],
    }
    calc = CHECKS["specialist_rates"]
    assert list(calc(run)) == run["metrics"]
    for i in range(6):
        changed = copy.deepcopy(run)
        changed["metrics"][i] += 1
        with pytest.raises(ValueError):
            calc(changed)
    for index, field, bad in [(0, 1, None), (1, 1, 3), (2, 4, 0), (3, 1, 5), (3, 5, 2)]:
        changed = copy.deepcopy(run)
        changed["requests"][index][field] = bad
        with pytest.raises(ValueError):
            calc(changed)


def test_separate_specialist_evidence(tmp_path):
    report = DATA / CHECKS["REPORT"]
    if not report.exists():
        pytest.skip("Run after benchmark materialization")
    verify = runpy.run_path(str(ROOT / "scripts/reproduction/verify.py"))
    _, validation = verify["matrices"](DATA)
    serving, _ = CHECKS["collect"](DATA, validation)
    lookup = {
        (cell["model"], cell["dataset"], cell["metric"]): cell
        for cell in serving
        if cell["resolution"] == "specialist"
    }
    assert len(lookup) == 60
    doc = json.loads(report.read_bytes())
    runs = {(r["model"], r["dataset"]): r for r in doc["specialist"]}
    assert len(runs) == 10
    observed = CHECKS["specialist"](DATA, serving)
    assert len(observed) == 60
    for row in observed:
        group = (row["model"], row["dataset"])
        cell = lookup.pop((*group, row["metric"]))
        assert cell["baseline"] is None and cell["status"] == "not_applicable"
        assert row["unit"] == cell["unit"]
        assert row["raw_sha256"] == runs[group]["sha256"]
        assert row["stream_manifest_sha256"] == runs[group].get(
            "stream_manifest_sha256"
        )
        assert json.loads(row["counts"]) == runs[group]["counts"]
        assert json.loads(row["scores"]) == runs[group]["scores"]
        if group == ("14b", "visionarena"):
            assert row["status"] == "unsupported" and row["value"] is None
        else:
            assert row["status"] == "measured"
            expected = runs[group]["metrics"][CHECKS["METRICS"].index(row["metric"])]
            assert row["value"] == pytest.approx(expected)
    assert not lookup

    for run in runs.values():
        if run["status"] != "measured":
            continue
        for field in ("planned", "completed"):
            changed = copy.deepcopy(run)
            changed[field] += 1
            with pytest.raises(ValueError):
                CHECKS["check_tasks"](changed)
        for field in ("counts", "scores"):
            for key in run[field]:
                changed = copy.deepcopy(run)
                changed[field][key] += 1
                with pytest.raises(ValueError):
                    CHECKS["check_tasks"](changed)
        changed = copy.deepcopy(run)
        changed["task_rows"].pop()
        with pytest.raises(ValueError):
            CHECKS["check_tasks"](changed)
        changed = copy.deepcopy(run)
        changed["calls"] += 1
        with pytest.raises(ValueError):
            CHECKS["specialist_rates"](changed)

    for key, index, bad in [
        ("hotpotqa-react-100", 6, 2),
        ("syfi-coding-trace", 5, -1),
        ("syfi-coding-trace", 0, "unknown"),
        ("toolbench", 3, 5),
        ("tau2-bench", 2, -1),
        ("visionarena", 7, "unknown"),
    ]:
        changed = copy.deepcopy(runs["35b", key])
        changed["task_rows"][0][index] = bad
        with pytest.raises(ValueError):
            CHECKS["check_tasks"](changed)
    for key in (
        "duplicate",
        "missing",
        "receipt",
        "stream",
        "missing-stream",
        "device-count",
        "simulator-count",
        "changed-episode",
        "unsupported",
    ):
        groups = copy.deepcopy(doc["specialist"])
        measured = [g for g in groups if g["status"] == "measured"]
        if key == "duplicate":
            groups.append(groups[0])
        elif key == "missing":
            groups.pop()
        elif key == "receipt":
            measured[0]["sha256"] = "invalid"
        elif key == "stream":
            stream_key = "stream_manifest_sha256"
            measured[0][stream_key] = measured[1][stream_key]
        elif key == "device-count":
            measured[0]["server_tokens"][0] += 1
        elif key == "simulator-count":
            next(r for r in measured if r["dataset"] == "tau2-bench")[
                "simulator_tokens"
            ].pop()
        elif key == "changed-episode":
            next(r for r in measured if r["dataset"] == "tau2-bench")["task_rows"][0][
                0
            ] = "unexpected"
        elif key == "missing-stream":
            measured[0].pop("stream_manifest_sha256")
        else:
            next(g for g in groups if g["status"] == "unsupported")["scores"] = {
                "char_f1": 0
            }
        (tmp_path / report.name).write_text(
            json.dumps(
                {
                    "specialist": groups,
                    "specialist_protocol": doc["specialist_protocol"],
                }
            ),
            encoding="utf8",
        )
        with pytest.raises(ValueError):
            CHECKS["specialist"](tmp_path, serving)
