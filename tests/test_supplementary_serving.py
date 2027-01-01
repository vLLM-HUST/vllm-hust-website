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
