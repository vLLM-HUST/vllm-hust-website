"""Offline checks for the supplementary parser and ReAct experiments."""

import copy
import json
from pathlib import Path
import runpy

import pytest


ROOT = Path(__file__).resolve().parents[1]
CHECKS = runpy.run_path(str(ROOT / "scripts/reproduction/live_gaps.py"))
collect = CHECKS["collect"]
VERSIONS = CHECKS["VERSIONS"]


def sample_run(version):
    """A synthetic two-call response with one segment after each call."""
    kept = version == VERSIONS[0]
    return dict(
        version=version,
        counts=dict(
            responses=4,
            plain_text_responses=3,
            call_responses=1,
            calls=2,
            empty_objects=1,
            with_fields=1,
            unclosed_responses=0,
            responses_with_body=1,
            assistant_responses_with_body=1,
            user_responses_with_body=0,
            between=1,
            suffix=1,
            segments=2,
            segments_kept=2 if kept else 0,
            segment_chars=6,
            segment_chars_kept=6 if kept else 0,
            segment_bytes=8,
            segment_bytes_kept=8 if kept else 0,
        ),
        tool_results=dict(
            ok=1,
            other_role=1,
            neither=0,
            unexpected_keyword=0,
            billing_rule=0,
            customer_not_found=0,
        ),
        entries=[
            dict(
                request=2,
                episode=1,
                turn=2,
                message=3,
                role="assistant",
                tools=2,
                fields=1,
                content_chars=11 if kept else 3,
                prefix_chars=3,
                official_match=True,
                next_history_match=True,
                non_eos_tokens=19,
                splits=18,
                intervals=7,
                partitions=25,
                parts=[
                    dict(
                        after_index=i,
                        location=loc,
                        chars=3,
                        utf8_bytes=3 + 2 * i,
                        retained=kept,
                    )
                    for i, loc in enumerate(["between", "suffix"])
                ],
            )
        ],
    )


def sample_hotpot(version, phase, limit):
    """Include a non-answer and a length stop to check the all-question denominator."""
    items = [
        dict(
            id=i,
            requests=2,
            ok=2,
            status="completed",
            em=1,
            f1=1.0,
            retrievals=1,
            last_tokens=8,
            reason="stop",
            first_same=phase not in ("e", "f"),
            failure_kind="ok",
        )
        for i in range(1, 101)
    ]
    items[0].update(
        status="length_limit",
        failure_kind="length",
        ok=1,
        last_tokens=limit,
        reason="length",
        em=0,
        f1=0.0,
    )
    items[1].update(status="invalid_format", failure_kind="lookup", em=0, f1=0.0)
    items[2].update(em=0, f1=0.5)
    return dict(
        version=version,
        phase=phase,
        limit=limit,
        items=items,
        requests=200,
        ok=199,
        completed=98,
        em=97,
        f1=0.975,
    )


def sample_engine():
    revisions = {"51937": "1" * 40, "72084": "2" * 40, "75006": "3" * 40}
    engine = dict(
        schema=1,
        frontend="Python ParserManager/DelegatingParser",
        cpu_only=True,
        scores_changed=False,
        generated_responses=0,
        observed_responses=[4, 4],
        with_extra_text=[1, 1],
        inter_call=[1, 1],
        after_last=[1, 1],
        intervals=[1, 2, 5, 512],
        tokenizer_sha256="a" * 64,
        revisions=revisions,
        runs=[],
    )
    candidates = []
    for prs in ([51937], [51937, 72084], [51937, 75006], [51937, 72084, 75006]):
        order = 75006 in prs
        full = 72084 in prs
        row = dict(
            prs=prs,
            synthetic_stream="A12D" if order else "A21D",
            synthetic_full="A12D" if full else "A",
            splits=dict(
                tests=36,
                calls_ok=36,
                exact=36 if order else 34,
                visible=36 if order else 35,
                permuted=0 if order else 1,
                affected_responses=0 if order else 1,
            ),
        )
        for key, mode in (("stream", "stream"), ("parse", "nonstream")):
            kept = 4 if key == "stream" or full else 0
            row[key] = dict(
                equal=4,
                extra_equal=4,
                visible_found=kept,
                extra_strip=kept // 2,
                extra_exact=kept // 2,
            )
            candidates.append(
                dict(
                    ref="+".join("#" + str(n) for n in prs),
                    revision=revisions["51937"],
                    patches=",".join(revisions[str(n)] for n in prs[1:]),
                    mode=mode,
                    segments=4,
                    kept=kept,
                    calls=4,
                    matched=4,
                    expected_empty=2,
                    expected_nonempty=2,
                )
            )
        engine["runs"].append(row)
    return engine, candidates


@pytest.fixture
def doc():
    engine, candidates = sample_engine()
    return dict(
        schema=1,
        bodies=dict(
            distinct_sequences=7,
            distinct_affected_sequences=2,
            distinct_segments=3,
            runs=[sample_run(v) for v in VERSIONS],
        ),
        hotpot=dict(
            runs=[
                sample_hotpot(v, p, k)
                for v in VERSIONS
                for p, k in CHECKS["LIMITS"].items()
            ]
        ),
        pairs=[
            dict(
                version=v,
                origin=o,
                request=2,
                same_prompt=True,
                same_output=True,
                stream_tokens=9,
                full_tokens=9,
                stream_calls=1,
                full_calls=1,
                stream_segments=1,
                full_segments=1,
                stream_kept=1,
                full_kept=0,
            )
            for v in VERSIONS
            for o in VERSIONS
        ],
        engine=engine,
        candidates=candidates
        + [
            dict(
                ref="main",
                revision="b" * 40,
                patches="",
                mode=m,
                segments=4,
                kept=0,
                calls=4,
                matched=2,
                expected_empty=2,
                expected_nonempty=2,
            )
            for m in ["stream", "nonstream"]
        ],
    )


def test_unique_requests_and_flat_tables(doc):
    doc["pairs"][1].update(same_output=False, full_segments=0, full_tokens=6)
    doc["hotpot"]["runs"][0]["items"][1]["answer"] = "not exported"
    saved = copy.deepcopy(doc)
    result = collect(doc)
    assert saved == doc
    assert {k: len(v) for k, v in result.items()} == dict(
        hermes_segments=4,
        hermes_calls=2,
        hermes_pairs=4,
        hermes_replay=10,
        hermes_partitions=4,
        hotpot_runs=12,
        hotpot_items=1200,
    )
    assert result["hermes_calls"][0]["partitions"] == 25
    assert (
        sum(r["partitions"] for r in result["hermes_segments"] if r["first_segment"])
        == 50
    )
    assert result["hermes_calls"][1]["segments_dropped"] == 2
    assert result["hermes_replay"][-1]["unmatched"] == 2
    assert [r["whitespace_only"] for r in result["hermes_partitions"]] == [1, 1, 0, 0]
    assert not result["hermes_pairs"][1]["same_ids"]
    assert "answer" not in result["hotpot_items"][1]
    assert result["hotpot_runs"][0]["length_limit"] == 1
    for rows in result.values():
        assert all(list(r) == list(rows[0]) for r in rows)
        assert all(type(v) in (bool, str, int, float) for r in rows for v in r.values())


def test_combined_parser_sources(doc):
    combined = dict(
        doc["candidates"][-2], ref="main+#123+#456", patches="a" * 40 + "," + "c" * 40
    )
    doc["candidates"].append(combined)
    assert collect(doc)["hermes_replay"][-1]["patches"] == combined["patches"]
    combined["patches"] = "a" * 40 + "," + "b" * 40
    with pytest.raises(ValueError):
        collect(doc)


def test_reject_missing_or_duplicate_experiments(doc):
    for sequence in (doc["pairs"], doc["hotpot"]["runs"], doc["candidates"]):
        before = sequence[-1]
        sequence[-1] = sequence[0]
        with pytest.raises(ValueError):
            collect(doc)
        sequence[-1] = before
    for sequence in (doc["pairs"], doc["hotpot"]["runs"]):
        before = sequence.pop()
        with pytest.raises(ValueError):
            collect(doc)
        sequence.append(before)


@pytest.mark.parametrize(
    "path,bad",
    [
        ("schema", True),
        ("scores_changed", True),
        ("bodies.distinct_affected_sequences", 4),
        ("bodies.runs.0.counts.segment_bytes", 6),
        ("bodies.runs.1.tool_results.ok", 2),
        ("bodies.runs.0.entries.0.next_history_match", False),
        ("bodies.runs.1.entries.0.partitions", 24),
        ("bodies.runs.1.entries.0.parts.1.location", "between"),
        ("bodies.runs.0.entries.0.parts.0.retained", 1),
        ("bodies.runs.0.entries.0.parts.0.utf8_bytes", 2),
        ("pairs.0.request", 1),
        ("pairs.0.stream_kept", 2),
        ("pairs.0.full_segments", 0),
        ("pairs.0.stream_tokens", 3),
        ("candidates.0.matched", 5),
        ("candidates.0.expected_empty", 3),
        ("candidates.0.revision", "c" * 40),
        ("candidates.0.patches", "e" * 40),
        ("hotpot.runs.4.items.0.first_same", True),
        ("hotpot.runs.5.items.0.failure_kind", "ok"),
        ("hotpot.runs.1.items.1.failure_kind", "bad_index"),
        ("engine.runs.1.synthetic_stream", "A12D"),
        ("engine.runs.1.synthetic_full", "A"),
        ("engine.runs.1.splits.tests", 72),
        ("engine.runs.1.splits.permuted", 2),
        ("engine.runs.2.splits.affected_responses", 1),
        ("engine.runs.2.stream.visible_found", 0),
        ("engine.runs.2.parse.extra_exact", 2),
        ("engine.revisions.72084", "a" * 40),
        ("engine.observed_responses.0", 2),
        ("engine.inter_call.0", 0),
        ("engine.tokenizer_sha256", "x" * 64),
        ("hotpot.runs.1.limit", 96),
        ("hotpot.runs.1.completed", 97),
        ("hotpot.runs.1.f1", 0.97),
        ("hotpot.runs.1.items.0.reason", "stop"),
        ("hotpot.runs.1.items.0.last_tokens", 128),
        ("hotpot.runs.1.items.1.em", 1),
        ("hotpot.runs.1.items.1.f1", float("nan")),
        ("hotpot.runs.1.items.1.id", 1),
    ],
)
def test_reject_inconsistent_observation(doc, path, bad):
    obj = doc
    keys = path.split(".")
    for k in keys[:-1]:
        obj = obj[int(k) if isinstance(obj, list) else k]
    obj[int(keys[-1]) if isinstance(obj, list) else keys[-1]] = bad
    with pytest.raises(ValueError):
        collect(doc)


def test_public_capture():
    path = ROOT / "data/serving-coverage-v1.json"
    if not path.is_file():
        pytest.skip("Run after benchmark materialization")
    source = json.loads(path.read_bytes())
    if "extra_checks" not in source:
        pytest.skip("Predates the supplemental experiments")
    data, tau = source["extra_checks"], source["tau14_retest"]
    digest = source["profiles"]["14b"]["model_files"]["tokenizer.json"]["sha256"]
    tables = collect(data, tau, digest)
    partitions = tables["hermes_partitions"]
    assert len(partitions) == 4
    assert all(r["tests"] == 1896 for r in partitions)
    assert sorted(r["permuted"] for r in partitions) == [0, 0, 58, 58]
    with pytest.raises(ValueError):
        collect(data, tau, "0" * 64)
    assert len(tables["hermes_segments"]) == 24
    assert len(tables["hermes_pairs"]) == 46
    assert sum(r["calls"] for r in tables["hermes_calls"]) == 183
    assert sum(r["partitions"] for r in tables["hermes_calls"]) == 2057
    assert sum(r["errors"] for r in tables["hermes_calls"]) == 31
    trials = [r for r in tables["hermes_replay"] if r["boundary_tests"] != ""]
    assert len(trials) == 4
    for r in trials:
        assert r["boundary_tests"] == r["boundary_calls_ok"] == 2057
        assert r["boundary_prefix_only"] == 2057 and r["boundary_any_kept"] == 0
    changed = copy.deepcopy(data)
    first = next(r for r in changed["candidates"] if "boundary_checks" in r)
    first["boundary_checks"][0]["tests"] += 1
    with pytest.raises(ValueError):
        collect(changed, tau)
    assert len(tables["hotpot_items"]) == 1200
    assert len(tables["hotpot_runs"]) == 12
    for field in ("turn", "non_eos_tokens"):
        altered = copy.deepcopy(data)
        response = next(
            r
            for r in altered["bodies"]["runs"][0]["entries"]
            if r["fields"] < r["tools"]
        )
        response[field] += 1
        if field == "non_eos_tokens":
            # Self-consistent counts must still agree with the earlier 0.18 ledger.
            response["splits"] += 1
            response["partitions"] += 1
        with pytest.raises(ValueError):
            collect(altered, tau)
