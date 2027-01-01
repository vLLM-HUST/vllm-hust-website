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


def test_hermes_diagnostics(tmp_path):
    report = DATA / CHECKS["REPORT"]
    if not report.exists():
        pytest.skip("Run after benchmark materialization")
    doc = json.loads(report.read_bytes())
    audit = doc["hermes_audit"]
    tool = audit["toolbench"]
    derive = CHECKS["hermes_diagnostics"]
    rows = derive(DATA)
    assert [row["step"] for row in rows] == [1, 2, 3, 4, 5]
    assert [row["requests"] for row in rows] == [2, 2, 2, 4, 4]
    for key in ("requests", "total_inputs", "total_outputs"):
        assert sum(row[key] for row in rows) == tool[key]
    for row in rows:
        assert row["stream_generated_sha256"] == row["nonstream_generated_sha256"]
        assert row["stream_historical_fields_match"] is True
        assert row["nonstream_historical_fields_match"] is (row["step"] <= 3)
        assert row["nonstream"] == ("parsed" if row["step"] <= 3 else "no_call")
    # These checks must also fail before sealing a new (self-consistent) ZIP.
    for path, bad in [
        (("scores_changed",), True),
        (("tau", "reward"), -1),
        (("tau", "agent_errors"), 0),
        (("tau", "raw_frames_saved"), True),
        (("upstream", "stable_pass"), 0),
        (("toolbench", "steps", 1, "inputs"), 1),
        (("toolbench", "steps", 3, "historical_fields_match"), False),
        (("toolbench", "steps", 4, "nonstream_historical_fields_match"), True),
        (("toolbench", "steps", 1, "nonstream_prompt_sha256"), "0" * 64),
        (("toolbench", "steps", 3, "stream_generated_sha256"), "0" * 64),
        (("toolbench", "steps", 3, "plain_generated_sha256"), "0" * 64),
        (("toolbench", "steps", 3, "replay_nonstream"), "parsed"),
        (("toolbench", "steps", 4, "literal_lf"), 0),
        (("toolbench", "steps", 4, "nonstream_chars"), 0),
        (("toolbench", "steps", 4, "escape_pass"), 0),
        (("toolbench", "total_outputs"), 1),
        (("toolbench", "grades", "nonstream", "finish_with_answer"), 1),
        (("toolbench", "grades", "only_escape", "exact_hits"), -1),
    ]:
        changed = copy.deepcopy(audit)
        cursor = changed
        for key in path[:-1]:
            cursor = cursor[key]
        cursor[path[-1]] = bad
        (tmp_path / report.name).write_text(
            json.dumps(dict(doc, hermes_audit=changed)), encoding="utf8"
        )
        with pytest.raises(ValueError):
            derive(tmp_path)


def test_tau14_retest(tmp_path):
    report = DATA / CHECKS["REPORT"]
    if not report.exists():
        pytest.skip("Run after benchmark materialization")
    doc = json.loads(report.read_bytes())
    a = doc["tau14_retest"]
    derive = runpy.run_path(str(ROOT / "scripts/reproduction/tau14.py"))["collect"]
    result = derive(DATA)
    tasks, calls = result["tau14_tasks"], result["tau14_calls"]
    assert len(tasks) == 6
    assert sum(t["original"] for t in tasks) == sum(t["reward18"] for t in tasks) == 2
    assert sum(t["reward30"] for t in tasks) == 1
    assert [t["episode"] for t in tasks if t["reward_delta"]] == [4]
    assert len(calls) == 54
    assert len({c["request"] for c in calls}) == 51
    assert [c["id"] for c in calls if c["error"]] == [26, 27]
    assert [c["id"] for c in calls if c["stream30"] == "invalid_json"] == [53]
    assert sum(t["objects30"] for t in tasks) == 49
    assert sum(c["stream30"] == "empty_object" for c in calls) == 53
    assert len({c["request"] for c in calls if c["same_output"]}) == 49
    assert sum(c["nonstream30"] == "empty_object" for c in calls) == 52

    # Exercise pre-seal rejection, including cases that preserve total scores.
    for path, bad in [
        (("scores_changed",), True),
        (("config", "same_device"), False),
        (("history", "reconstructed"), 0),
        (("run18", "inputs"), 0),
        (("run30", "ids_verified"), 1),
        (("run30", "adapter"), True),
        (("fixed30", "zero_bytes"), 1),
        (("swap", "score18"), 0),
        (("swap", "changed30"), 1),
        (("swap", "same_rewards30"), False),
        (("control", "insert_close_stream30"), ["empty_object"]),
        (("tasks", 3, "transfer30"), True),
        (("tasks", 3, "env30"), 0),
        (("tasks", 3, "original"), 0),
        (("tasks", 3, "no_tools"), False),
        (("tasks", 3, "requests30"), 0),
        (("tasks", 3, "objects30"), 0),
        (("calls", 1, "request"), calls[0]["request"]),
        (("calls", 0, "raw18"), "missing"),
        (("calls", 0, "missing18"), 0),
        (("calls", 0, "bytes18"), 2),
        (("calls", 25, "error"), False),
        (("calls", 52, "closed"), True),
        (("calls", 52, "bytes30"), 2),
        (("calls", 52, "stream30"), "empty_object"),
        (("calls", 52, "cpu30"), "empty_object"),
        (("calls", 51, "nonstream30"), "empty_object"),
        (("calls", 52, "tokens30"), 0),
        (("calls", 52, "same_prompt"), False),
        (("calls", 52, "same_output"), False),
    ]:
        changed = copy.deepcopy(a)
        cursor = changed
        for key in path[:-1]:
            cursor = cursor[key]
        cursor[path[-1]] = bad
        (tmp_path / report.name).write_text(
            json.dumps(dict(doc, tau14_retest=changed)), encoding="utf8"
        )
        with pytest.raises(ValueError):
            derive(tmp_path)


def test_hermes_upstream_replay(tmp_path):
    report = DATA / CHECKS["REPORT"]
    if not report.exists():
        pytest.skip("Run after benchmark materialization")
    doc = json.loads(report.read_bytes())
    if "hermes_followup" not in doc:
        pytest.skip("Snapshot predates the upstream replay")
    derive = runpy.run_path(str(ROOT / "scripts/reproduction/tau14.py"))["collect"]
    results = derive(DATA)
    runs = results.pop("hermes_followup")
    evidence = doc.pop("hermes_followup")
    # An older source remains usable without the optional table. The two
    # original retest tables must be identical with or without it.
    (tmp_path / report.name).write_text(json.dumps(doc), encoding="utf8")
    assert derive(tmp_path) == results
    assert len(runs) == 4 and {r["ref"] for r in runs} == {
        "v0.36.0",
        "main",
        "#65247",
        "#53638",
    }
    for row in runs:
        assert (row["call"], row["requests"], row["targets"]) == (53, 51, 54)
        assert (row["non_eos_tokens"], row["token_splits"], row["partitions"]) == (
            82,
            81,
            88,
        )
        assert row["nonstream_missing"] == 2
        if row["kind"] == "candidate":
            assert row["stream_empty"] == 54 and row["chunks_ok"] == 88
            assert row["bytes53"] == 2 and row["malformed_outer"] == "empty"
        else:
            assert row["stream_empty"] == 53 and row["chunks_invalid"] == 88
            assert row["bytes53"] == 298 and row["malformed_outer"] == "invalid"
    for path, bad in [
        (("scores_changed",), True),
        (("frontend",), "other"),
        (("cpu_only",), False),
        (("call",), 52),
        (("requests",), 54),
        (("targets",), 51),
        (("response_tokens",), 82),
        (("token_splits",), 82),
        (("intervals", 0), 2),
        (("runs", 1, "parser_blob"), "0" * 40),
        (("runs", 2, "pr"), 0),
        (("runs", 3, "revision"), runs[2]["revision"]),
        (("runs", 0, "stream_invalid"), 0),
        (("runs", 0, "bytes53"), 2),
        (("runs", 1, "nonstream_missing"), 0),
        (("runs", 2, "chunks_invalid"), 1),
        (("runs", 3, "malformed_outer"), "invalid"),
        (("runs", 0, "synthetic"), "empty"),
        (("runs", 1), evidence["runs"][0]),
    ]:
        changed = copy.deepcopy(evidence)
        cursor = changed
        for key in path[:-1]:
            cursor = cursor[key]
        cursor[path[-1]] = bad
        (tmp_path / report.name).write_text(
            json.dumps(dict(doc, hermes_followup=changed)), encoding="utf8"
        )
        with pytest.raises(ValueError):
            derive(tmp_path)
