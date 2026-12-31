"""Verify current/archive separation, dates, source integrity and old bookmarks."""

import argparse
import hashlib
import json
import os
import re
from copy import deepcopy
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

from verify_five_dataset_comparison_browser import latest_official_release


RECHECK = "data/hle-judge-recheck-20261230-v1.json"
HLE_CAP = "data/hle-reasoning-cap-20261230-v1.json"
HLE_BLIND = "data/hle-blind-review-20261231-v1.json"
HLE_SUPPLEMENT = "data/hle-supplement-20261231-v1.json"
HLE_REMAINING = "data/hle-remaining-20261231-v1.json"
HLE_DECISION = "data/hle-r10-decision-20261231-v1.json"
DECISION_FAULTS = (
    "unpublished",
    "digest",
    "official",
    "rebind",
    "award",
    "extraction",
    "scope",
    "prior",
)
REMAINING_FAULTS = ("reference", "gap", "credit")
R4_REMAINING_FAULTS = (
    *REMAINING_FAULTS,
    "unpublished",
    "missing",
    "digest",
    "parent",
    "official",
)
SUPPLEMENT_FAULTS = ("missing", "source", "verdict")
R4_SUPPLEMENT_FAULTS = (*SUPPLEMENT_FAULTS, "unpublished", "digest", "scores")
R4_BLIND_FAULTS = (
    "unpublished",
    "missing",
    "digest",
    "decisions",
    "scores",
    "batch",
    "duplicate",
    "passes",
)
CAP_FAULTS = (
    "unpublished",
    "missing",
    "digest",
    "decisions",
    "scores",
    "counts",
    "review",
)
ARCHIVE = '[data-report-id="five-datasets-standard-20261113"]'


def read_diagnostic(request, base, manifest, source):
    entries = [f for f in manifest["files"] if f["website_path"] == source]
    if not entries:
        return None
    (entry,) = entries
    response = request.get(base.rstrip("/") + "/" + source)
    body = response.body()
    assert response.ok and len(body) == entry["bytes"]
    assert hashlib.sha256(body).hexdigest() == entry["sha256"]
    report = json.loads(body)
    assert report["formal_pair"] is False and report["score_updates"] == 0
    return report


def blind_totals(rows):
    """Recount both review passes from the public labels, independently of the UI."""
    return {
        "n": len(rows),
        "capped_correct": sum(r["capped"] == "correct" for r in rows),
        "review_correct": [
            sum(r["reviews"][i] == "correct" for r in rows) for i in range(2)
        ],
        "differences": [
            sum(r["reviews"][i] != r["capped"] for r in rows) for i in range(2)
        ],
        "split": sum(r["reviews"][0] != r["reviews"][1] for r in rows),
        "to_correct": sum(
            r["capped"] == "incorrect" and r["reviews"] == ["correct"] * 2 for r in rows
        ),
        "to_incorrect": sum(
            r["capped"] == "correct" and r["reviews"] == ["incorrect"] * 2 for r in rows
        ),
    }


def read_diagnostics(request, base, manifest):
    cap = read_diagnostic(request, base, manifest, HLE_CAP)
    blind = read_diagnostic(request, base, manifest, HLE_BLIND)
    if blind is not None:
        assert cap and blind["passes"] == 2 and blind["scope"] == "final_answer_only"
        assert (
            blind["schema"] == "hle-blind-review/v1" and blind["date"] == "2026-12-31"
        )
        assert re.fullmatch(r"[0-9a-f]{64}", blind["review_sha256"])
        for key in ("ledger_sha256", "decisions_sha256"):
            assert blind[key] == cap[key]
        rows = blind["rows"]
        assert (
            len({(r["run"], r["probe"]) for r in rows})
            == len(rows)
            == cap["target"]["n"]
        )
        assert all(
            r["run"] in cap["runs"]
            and type(r["probe"]) is int
            and r["probe"] > 0
            and isinstance(r["hit"], bool)
            and len(r["reviews"]) == 2
            and {r["capped"], *r["reviews"]} <= {"correct", "incorrect"}
            for r in rows
        )
        for run, group in cap["runs"].items():
            subset = [r for r in rows if r["run"] == run]
            assert len(subset) == group["n"]
            assert sum(r["hit"] for r in subset) == group["any_hit"]
            assert (
                sum(r["capped"] == "correct" for r in subset)
                == group["B1"][0]
                == group["B2"][0]
            )
        added = [r for r in rows if r["hit"]]
        assert len(added) == cap["review"]["held"]
        assert blind["added"] == blind_totals(added)
        assert blind["combined"] == blind_totals(rows)
    return cap, blind


def read_hle_supplement(request, base, manifest, evidence, blind):
    report = read_diagnostic(request, base, manifest, HLE_SUPPLEMENT)
    if report is None:
        return None
    assert report["schema"] == "hle-supplement/v1" and report["date"] == "2026-12-31"
    assert report["denominator"] == 200 and blind and not blind["combined"]["split"]
    digests = {f["website_path"]: f["sha256"] for f in manifest["files"]}
    sources = (
        RECHECK,
        HLE_CAP,
        HLE_BLIND,
        "data/engine-release-history-v1.json",
        "data/five-datasets-r6-20261114/summary-public-v3.json",
        "data/r11-comparison-coverage-v1.json",
    )
    assert report["sources"] == {path: digests[path] for path in sources}
    assert set(report["references"]) == {"r6", "r8", "r9", "r10", "r11"}
    records = evidence["baselines"] | {
        "r4" + arm: row for arm, row in evidence["historical_r4"]["arms"].items()
    }
    assert set(report["scores"]) == set(records) and len(blind["rows"]) == 13
    for run, score in report["scores"].items():
        tracks = records[run]["tracks"]
        rows = [row for row in blind["rows"] if row["run"] == run]
        assert len(rows) == sum(t["rejudged"]["unresolved"] for t in tracks.values())
        added = sum(r["reviews"] == ["correct", "correct"] for r in rows)
        revised = sum(t["rejudged"]["correct"] for t in tracks.values())
        assert all(type(n) is int for n in score.values())
        assert score["original"] == sum(
            t["original"]["correct"] for t in tracks.values()
        )
        assert score["rejudged"] == revised and score["added_correct"] == added
        assert score["added_incorrect"] == len(rows) - added
        assert score["correct"] == revised + added == score["gold"] + score["revision"]
        assert score["incorrect"] == 200 - score["correct"]
        for name, track in tracks.items():
            counts = track["rejudged"]
            assert 0 <= score[name] - counts["correct"] <= counts["unresolved"]
    return report


def read_hle_remaining(request, base, manifest, previous):
    report = read_diagnostic(request, base, manifest, HLE_REMAINING)
    if report is None:
        return None
    assert report["schema"] == "hle-remaining/v1" and previous
    assert report["official_changed"] is False and report["date"] == previous["date"]
    assert report["denominator"] == previous["denominator"] == 200
    digests = {f["website_path"]: f["sha256"] for f in manifest["files"]}
    source_paths = {
        HLE_SUPPLEMENT,
        "data/engine-release-history-v1.json",
        "data/five-datasets-r6-20261114/summary-public-v3.json",
        "data/r11-comparison-coverage-v1.json",
        "data/r10-native-rms-fixed-five-20261121/summary.json",
        "data/r10-contiguous-restore-fixed-five-20261121/summary.json",
    }
    if "development" in report:
        source_paths.add("data/sr-development-results-v1.json")
        dev = report["development"]
        ref = report["pairs"]["r8"]["B1"]
        assert dev["control"] == "B1-r8"
        assert (
            ref["original"]
            == ref["correct"]
            == dev["control_correct"]
            == dev["sr2"]["correct"]
        )
        assert ref["unresolved"] == ref["added_incorrect"] == 1
        for tag, expected in (("sr2", 0), ("sr4", 1)):
            sr = dev[tag]
            assert (
                expected
                == sr["unresolved"]
                == sr["added_correct"] + sr["added_incorrect"] + sr["split"]
            )
            assert sr["original"] + sr["added_correct"] == sr["correct"]
    assert set(report["sources"]) == source_paths
    for path, sha in report["sources"].items():
        assert sha == digests[path]
    assert set(report["pairs"]) == set(previous["references"]) | {
        "r10initial",
        "r10native",
        "r10stable",
    }
    total = 0
    for key, pair in report["pairs"].items():
        for side in ("B0", "B1"):
            arm = pair[side]
            if key in previous["references"]:
                ref = previous["references"][key][side]
                assert (arm["original"], arm["unresolved"]) == (
                    ref["correct"],
                    ref["unresolved"],
                )
            assert arm["unresolved"] == sum(
                arm[k] for k in ("added_correct", "added_incorrect", "missing", "split")
            )
            assert arm["correct"] == arm["original"] + arm["added_correct"]
            total += arm["unresolved"]
        b0, b1 = pair["B0"], pair["B1"]
        assert pair["original_gap_pp"] == (b1["original"] - b0["original"]) / 2
        gap = (b1["correct"] - b0["correct"]) / 2
        assert pair["gap_pp"] == gap
        assert pair["min_gap_pp"] == gap - (b0["split"] + b0["missing"]) / 2
        assert pair["max_gap_pp"] == gap + (b1["split"] + b1["missing"]) / 2
    assert report["rows"] == total and 0 < report["unique_prompts"] <= total
    ruling = read_diagnostic(request, base, manifest, HLE_DECISION)
    if ruling is not None:
        assert (
            ruling["schema"] == "hle-r10-decision/v1"
            and ruling["official_changed"] is False
        )
        assert ruling["sources"] == {HLE_REMAINING: digests[HLE_REMAINING]}
        assert ruling["total"] == dict(
            rows=29, correct=3, incorrect=26, pending=0, adjudicated=1
        )
        r = ruling["review"]
        assert (r["run"], r["track"], r["decision"]) == (
            "r10B0",
            "revision",
            "incorrect",
        )
        assert (
            r["correct_field_present"] is False
            and r["matches_extracted"] == r["explicit_answers"] == 4
        )
        assert r["judge_finish"] == "length" and r["judge_completion_tokens"] == 8192
        for name, pair in report["pairs"].items():
            current = ruling["pairs"][name]
            assert current["gap_pp"] == pair["gap_pp"]
            for side in ("B0", "B1"):
                original = pair[side]["correct"]
                assert current[side] == dict(
                    correct=original, incorrect=200 - original, pending=0
                )
        report = {**report, "_ruling": ruling}
    return report


def verify_hle_remaining(parent, report, commit):
    section = parent.locator("[data-hle-supplement] [data-hle-remaining]")
    if report is None:
        expect(section).to_have_count(0)
        return
    expect(section).to_be_visible()
    expect(section.locator("[data-remaining-json]")).to_have_attribute(
        "href", "./" + HLE_REMAINING
    )
    expect(section.locator("[data-remaining-report]")).to_have_attribute(
        "href",
        f"https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/{commit}/"
        "reports/hle-remaining-20261231/README.md",
    )
    expect(section.locator("tr[data-remaining-run]")).to_have_count(
        len(report["pairs"])
    )

    def score(arm):
        prefix = f"{arm['original']} → " if arm["added_correct"] else ""
        return prefix + f"{arm['correct']}/200 ({arm['correct'] / 2:.1f}%)"

    def signed(value):
        return f"{value:+.1f}" if value else "0.0"

    ruling = report.get("_ruling")
    note = section.locator("[data-hle-decision]")
    if ruling:
        expect(note).to_be_visible()
        expect(section.locator("[data-remaining-bounds]")).to_have_count(0)
        for item in ("48/200", "64/200", "+8.0", "8192", "correct"):
            expect(note).to_contain_text(item)
        expect(note.locator("[data-decision-basis]")).to_contain_text(
            re.compile("零的对数|logarithm of zero")
        )
        expect(note.locator("[data-decision-json]")).to_have_attribute(
            "href", "./" + HLE_DECISION
        )
        expect(note.locator("[data-decision-report]")).to_have_attribute(
            "href",
            f"https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/{commit}/reports/hle-r10-decision-20261231/README.md",
        )
    else:
        expect(note).to_have_count(0)
    for key, pair in report["pairs"].items():
        b0, b1 = pair["B0"], pair["B1"]
        gap = signed(pair["gap_pp"])
        if pair["gap_pp"] != pair["original_gap_pp"]:
            gap = signed(pair["original_gap_pp"]) + " → " + gap
        expect(section.locator(f'tr[data-remaining-run="{key}"] td')).to_have_text(
            [
                score(b0),
                score(b1),
                gap,
                "0 / 0"
                if ruling
                else f"{b0['split'] + b0['missing']} / {b1['split'] + b1['missing']}",
            ]
        )
        if not ruling and pair["min_gap_pp"] != pair["max_gap_pp"]:
            bounds = section.locator("[data-remaining-bounds]")
            expect(bounds).to_contain_text(signed(pair["min_gap_pp"]))
            expect(bounds).to_contain_text(signed(pair["max_gap_pp"]))
    development = section.locator("[data-remaining-development]")
    if "development" in report:
        dev = report["development"]
        sr4 = dev["sr4"]
        outcome = (
            r"仍未决|remains pending"
            if sr4["split"]
            else r"均判对|marked it correct"
            if sr4["added_correct"]
            else r"均判错|marked it incorrect"
        )
        expect(development).to_contain_text(re.compile(outcome))
        for value in (
            "R8 B1",
            "SR2 v2",
            "SR4",
            f"{dev['control_correct']}/200",
            f"{sr4['correct']}/200",
            f"{(sr4['correct'] - dev['control_correct']) / 2:.1f}",
        ):
            expect(development).to_contain_text(value)
    else:
        expect(development).to_have_count(0)
    for key in ("rows", "unique_prompts"):
        expect(section.locator("[data-remaining-review]")).to_contain_text(
            str(report[key])
        )


def verify_hle_supplement(parent, report, commit):
    section = parent.locator("[data-hle-supplement]")
    if report is None:
        expect(section).to_have_count(0)
        return
    expect(section).to_be_visible()
    expect(section.locator("[data-supplement-json]")).to_have_attribute(
        "href", "./" + HLE_SUPPLEMENT
    )
    expect(section.locator("[data-supplement-report]")).to_have_attribute(
        "href",
        f"https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/{commit}/"
        "reports/hle-supplement-20261231/README.md",
    )
    expect(section.locator("tr[data-score-run]")).to_have_count(len(report["scores"]))
    for run, score in report["scores"].items():
        expect(section.locator(f'tr[data-score-run="{run}"] td')).to_have_text(
            [
                f"{score['original']}/200",
                f"{score['rejudged']}/200",
                f"{score['added_correct']} / {score['added_incorrect']}",
                f"{score['correct']}/200 ({score['correct'] / 2:.1f}%)",
            ]
        )
    for label, values in (
        ("r4", ("+0.5", "+1.0", "+2.0")),
        ("r11", ("59/200", "55/200", "+2.0")),
        ("independent", ("+2.0", "+1.0", "+3.5")),
    ):
        summary = section.locator(f"[data-score-{label}]")
        expect(summary).to_be_visible()
        text = summary.inner_text()
        assert all(value in text for value in values), (label, text)
    references = section.locator("details[data-other-hle] tr[data-reference]")
    keys = references.evaluate_all("rows => rows.map(row => row.dataset.reference)")
    assert sorted(keys) == sorted(report["references"])


def verify_blind_followup(section, blind, commit, lang):
    detail = section.locator("[data-blind-followup]")
    if blind is None:
        expect(detail).to_have_count(0)
        return
    zh = lang == "zh"
    expect(detail).to_be_visible()
    expect(detail.locator("[data-blind-json]")).to_have_attribute(
        "href", "./" + HLE_BLIND
    )
    expect(detail.locator("[data-blind-report]")).to_have_attribute(
        "href",
        f"https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/{commit}/"
        "reports/hle-blind-review-20261231/README.md",
    )
    batch = detail.locator("[data-blind-batch]")
    added = blind["added"]
    expect(batch).to_contain_text(
        f"触顶的 {added['n']} 份"
        if zh
        else f"{added['n']} answers that reached the cap"
    )
    for value in added["review_correct"]:
        expect(batch).to_contain_text(
            f"{value} 对、{added['n'] - value} 错"
            if zh
            else f"{value} correct and {added['n'] - value} incorrect"
        )
    total = blind["combined"]
    summary = detail.locator("[data-blind-total]")
    expect(summary).to_contain_text(
        f"合计 {total['n']} 份" if zh else f"Across all {total['n']} answers"
    )
    for node, subset in [(batch, added), (summary, total)]:
        for delta in subset["differences"]:
            expect(node).to_contain_text(f"{delta}/{subset['n']}")


def verify_blind_rows(section, blind, lang):
    details = section.locator("[data-blind-followup] details")
    toggle = details.locator("summary")
    toggle.click()
    rows = details.locator("tr[data-blind-row]")
    expect(rows).to_have_count(len(blind["rows"]))
    expect(rows.first).to_be_visible()
    labels = (
        {"correct": "对", "incorrect": "错"}
        if lang == "zh"
        else {"correct": "Correct", "incorrect": "Incorrect"}
    )
    for row in blind["rows"]:
        key = f"{row['run']}-{row['probe']}"
        expect(details.locator(f'tr[data-blind-row="{key}"] td')).to_have_text(
            [labels[value] for value in (row["capped"], *row["reviews"])]
        )
    assert section.evaluate(
        "s => s.ownerDocument.documentElement.scrollWidth <= innerWidth + 1"
    )
    toggle.click()
    expect(rows.first).to_be_hidden()


def verify_cap_section(section, report, commit, lang, *runs, blind=None):
    """Compare the B0 and archive views with the same source, including both repeats."""
    expect(section).to_be_visible()
    zh = lang == "zh"
    expect(
        section.locator("[role=region]:has([data-cap-row])")
    ).to_have_accessible_name(
        "限长复判与盲审" if zh else "Reasoning cap and blind review"
    )
    expect(section).to_contain_text(
        "保留原有正式成绩" if lang == "zh" else "Official scores are unchanged"
    )
    expect(section.locator("[data-cap-json]")).to_have_attribute("href", "./" + HLE_CAP)
    expect(section.locator("[data-cap-report]")).to_have_attribute(
        "href",
        f"https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/{commit}/"
        "reports/hle-reasoning-cap-20261230/README.md",
    )
    expected = {
        "target": report["target"],
        **{name: report["runs"][name] for name in runs},
        "main": report["main"],
        "stress": report["stress"],
    }
    expect(section.locator("[data-cap-row]")).to_have_count(len(expected))
    for name, group in expected.items():
        row = section.locator(f'[data-cap-row="{name}"]')
        expect(row).to_be_visible()
        expect(row.locator('th[scope="row"]')).to_contain_text(f"({group['n']})")
        expect(row.locator("td")).to_have_text(
            [" / ".join(map(str, group[key])) for key in ("A1", "B1", "A2", "B2")]
        )
    for field in ("limit_chars", "max_tokens", "requests", "excluded_pilot"):
        expect(section).to_contain_text(str(report[field]))
    review = report["review"]
    expect(section.locator("p").first).to_contain_text(
        f"{review['held']} 份至少一次触顶" if zh else f"On {review['held']} of them"
    )
    details = section.locator("[data-cap-review]")
    expect(details).to_be_visible()
    expect(details).to_contain_text(
        f"{review['unmatched']} 份不匹配" if zh else f"{review['unmatched']} mismatches"
    )
    expect(details).to_contain_text(
        f"分歧的 {review['disagreements']} 份"
        if zh
        else f"differed from the capped judge on {review['disagreements']} answer from 0.23"
    )
    controls = section.locator("[data-cap-controls]")
    expect(controls).to_be_visible()
    expect(controls).to_contain_text(
        f"{report['overlap']} 份也在主要对照中"
        if zh
        else f"{report['overlap']} main controls"
    )
    gain1, loss1, gain2, loss2 = report["stress"]["flips"]
    expect(controls).to_contain_text(
        f"由错转对分别为 {gain1}、{gain2} 份，由对转错分别为 {loss1}、{loss2} 份"
        if zh
        else f"incorrect to correct on {gain1} and {gain2} answers in the two passes, and correct to incorrect on {loss1} and {loss2}"
    )
    verify_blind_followup(section, blind, commit, lang)


def open_invalid_diagnostic(page, base, path, manifest, source, report, fault):
    """Isolate transport, integrity and semantic failures without mutating the publication."""
    fake = deepcopy(manifest)
    entry = next(f for f in fake["files"] if f["website_path"] == source)
    changed = deepcopy(report)
    if fault == "unpublished":
        fake["files"].remove(entry)
    elif fault in ("decisions", "ledger"):
        key = f"{fault}_sha256"
        digest = changed[key]
        changed[key] = ("0" if digest[0] != "0" else "1") + digest[1:]
    elif fault == "rebind":
        changed["review"]["run"] = "r10B1"
    elif fault == "award":
        changed["review"]["decision"] = "correct"
    elif fault == "extraction":
        changed["review"]["correct_field_present"] = True
    elif fault == "scope":
        changed["pairs"]["r8"]["B1"]["pending"] = 1
    elif fault == "prior":
        changed["sources"][HLE_REMAINING] = "0" * 64
    elif fault == "batch":
        changed["added"]["differences"][1] += 1
    elif fault == "duplicate":
        first, second = changed["rows"][:2]
        second.update(run=first["run"], probe=first["probe"])
    elif fault == "passes":
        changed["passes"] = 1
    elif fault == "reference":
        # Shift both arms together to preserve gaps, but break the frozen comparison.
        for side in ("B0", "B1"):
            arm = changed["pairs"]["r11"][side]
            arm["original"] += 1
            arm["correct"] += 1
    elif fault == "gap":
        changed["pairs"]["r10"]["min_gap_pp"] -= 0.5
    elif fault == "credit":
        changed["pairs"]["r10"]["B0"]["added_correct"] += 1
    elif fault == "parent":
        changed["sources"][HLE_SUPPLEMENT] = "0" * 64
    elif fault == "development":
        changed["development"]["control"] = "B0"
    elif fault == "official":
        changed["official_changed"] = True
    elif fault == "scores":
        changed["score_updates"] += 1
    elif fault == "source":
        changed["sources"][HLE_BLIND] = "0" * 64
    elif fault == "verdict":
        # Credit the disputed 0.23 answer while keeping totals and track counts consistent.
        score = changed["scores"]["official-0.23.0"]
        score["added_correct"] += 1
        score["added_incorrect"] -= 1
        score["revision"] += 1
        score["correct"] += 1
        score["incorrect"] -= 1
    elif fault == "counts":
        # Keep the row total valid, but break its agreement with the per-run totals.
        changed["target"]["A1"][1] += 1
        changed["target"]["A1"][2] -= 1
    elif fault == "review":
        changed["review"]["unmatched"] += 1
    else:
        assert fault in ("missing", "digest")
    raw = json.dumps(changed).encode()
    # Keep the JSON parseable and the byte count accurate even for a bad digest.
    digest = hashlib.sha256(raw).hexdigest()
    if fault == "digest":
        digest = ("0" if digest[0] != "0" else "1") + digest[1:]
    entry.update(bytes=len(raw), sha256=digest)
    manifest_url = base.rstrip("/") + "/data/benchmark-source-manifest.json"
    url = base.rstrip("/") + "/" + source
    page.route(manifest_url, lambda route: route.fulfill(json=fake))
    page.route(
        url,
        lambda route: route.fulfill(
            status=404 if fault == "missing" else 200,
            body=raw,
            content_type="application/json",
        ),
    )
    try:
        with page.expect_response(manifest_url if fault == "unpublished" else url):
            page.goto(base.rstrip("/") + "/" + path)
        page.locator(
            "#report-history[data-loaded], #comparison-export"
        ).first.wait_for()
        if source == HLE_DECISION:
            expect(page.locator("[data-hle-decision]")).to_have_count(0)
            expect(page.locator("[data-remaining-bounds]")).to_be_visible()
            expect(page.locator('tr[data-remaining-run="r10"] td').last).to_have_text(
                "1 / 0"
            )
            return
        if source == HLE_REMAINING:
            expect(page.locator("[data-hle-supplement]")).to_be_visible()
            expect(page.locator("[data-hle-remaining]")).to_have_count(0)
            return
        expect(
            page.locator('[data-detail="hle-supplement"], [data-hle-supplement]')
        ).to_have_count(0)
        if source != HLE_SUPPLEMENT:
            expect(page.locator("[data-blind-followup]")).to_have_count(0)
        if source == HLE_CAP and fault != "ledger":
            expect(
                page.locator('[data-detail="hle-cap"], [data-hle-cap]')
            ).to_have_count(0)
    finally:
        page.unroute(url)
        page.unroute(manifest_url)


def verify_recheck(page, evidence, lang):
    section = page.locator(ARCHIVE + " [data-r4-hle-recheck]")
    if evidence is None:
        expect(section).to_have_count(0)
        return
    expect(section).to_have_count(1)
    expect(section.locator("#r4-hle-heading")).to_contain_text(
        "原判" if lang == "zh" else "original"
    )
    expect(section.locator("[data-hle-json]")).to_have_attribute("href", "./" + RECHECK)
    expect(section.locator("[data-hle-report]")).to_have_attribute(
        "href",
        re.compile(
            r"^https://github\.com/vLLM-HUST/vllm-hust-benchmark/blob/[a-f0-9]{40}/reports/hle-judge-recheck-20261230/README\.md$"
        ),
    )
    expect(section).to_contain_text("R8")
    for arm, record in evidence["historical_r4"]["arms"].items():
        row = section.locator(f'[data-r4-arm="{arm}"]')
        tracks = list(record["tracks"].values())
        for field in ("correct", "unresolved"):
            nums = [
                sum(t[side][field] for t in tracks) for side in ("original", "rejudged")
            ]
            suffix = "/200" if field == "correct" else ""
            expect(row).to_contain_text(" → ".join(f"{i}{suffix}" for i in nums))
            if field == "correct":
                expect(row).to_contain_text(" → ".join(f"{n / 2:.1f}%" for n in nums))
        expect(row).to_contain_text(
            f"{record['old_structural_tails']} → {record['new_structural_tails']}"
        )
    expect(page.locator('a[href="#r4-hle-recheck"]')).to_have_count(1)


def verify_rejection(context, base, manifest, evidence):
    for mismatch in ("digest", "solver", "seal", "request", "transition", "protocol"):
        altered = json.loads(json.dumps(evidence))
        arm = altered["historical_r4"]["arms"]["B1"]
        if mismatch == "solver":
            arm["solver_index_sha256"] = altered["historical_r4"]["arms"]["B0"][
                "solver_index_sha256"
            ]
        elif mismatch == "seal":
            arm["source_seal_sha256"] = altered["historical_r4"]["arms"]["B0"][
                "source_seal_sha256"
            ]
        elif mismatch == "request":
            arm["request_comparison"] = "exclude_cache_salt_only"
        elif mismatch == "transition":
            arm["tracks"]["gold"]["transitions"][1][0] += 1
        elif mismatch == "protocol":
            altered["formal_pair"] = True
        raw = json.dumps(altered).encode() + b"\n "
        fake = json.loads(json.dumps(manifest))
        if mismatch != "digest":
            entry = next(f for f in fake["files"] if f["website_path"] == RECHECK)
            entry.update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        page = context.new_page()
        page.route(
            "**/data/benchmark-source-manifest.json",
            lambda route, _request, payload=fake: route.fulfill(json=payload),
        )
        page.route(
            "**/" + RECHECK,
            lambda route, _request, content=raw: route.fulfill(
                body=content, content_type="application/json"
            ),
        )
        page.goto(base + "/report-history.html#r4-hle-recheck")
        expect(page.locator(ARCHIVE)).to_have_count(1)
        expect(page.locator("[data-r4-hle-recheck]")).to_have_count(0)
        expect(page.locator("[data-hle-cap]")).to_have_count(0)
        expect(page.locator("[data-blind-followup]")).to_have_count(0)
        expect(page.locator("[data-hle-supplement]")).to_have_count(0)
        expect(page.locator('a[href="#r4-hle-recheck"]')).to_have_count(0)
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    checks = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.environ.get("VLLMHUST_BROWSER_EXECUTABLE")
        )
        context = browser.new_context()
        data = context.request.get(args.url + "/data/report-history-v1.json").json()
        catalog = context.request.get(
            args.url + "/data/engine-release-history-v1.json"
        ).json()
        latest = latest_official_release(catalog)
        manifest = context.request.get(
            args.url + "/data/benchmark-source-manifest.json"
        ).json()
        published = any(f["website_path"] == RECHECK for f in manifest["files"])
        evidence = (
            context.request.get(args.url + "/" + RECHECK).json() if published else None
        )
        cap, blind = read_diagnostics(context.request, args.url, manifest)
        supplement = read_hle_supplement(
            context.request, args.url, manifest, evidence, blind
        )
        remaining = read_hle_remaining(context.request, args.url, manifest, supplement)
        if cap is not None:
            assert evidence and cap["decisions_sha256"] == evidence["decisions_sha256"]
            cases = [(HLE_CAP, cap, fault) for fault in CAP_FAULTS]
            if blind is not None:
                cases.extend((HLE_BLIND, blind, fault) for fault in R4_BLIND_FAULTS)
                # A different valid parent ledger must invalidate only the linked review.
                cases.append((HLE_CAP, cap, "ledger"))
            if supplement is not None:
                cases.extend(
                    (HLE_SUPPLEMENT, supplement, fault)
                    for fault in R4_SUPPLEMENT_FAULTS
                )
            if remaining is not None:
                cases.extend(
                    (HLE_REMAINING, remaining, fault) for fault in R4_REMAINING_FAULTS
                )
            if remaining is not None and "development" in remaining:
                cases.append((HLE_REMAINING, remaining, "development"))
            if remaining and "_ruling" in remaining:
                cases.extend(
                    (HLE_DECISION, remaining["_ruling"], fault)
                    for fault in DECISION_FAULTS
                )
            for source, report, fault in cases:
                page = context.new_page()
                page.add_init_script("localStorage.setItem('vllm-hust_lang','zh')")
                open_invalid_diagnostic(
                    page,
                    args.url,
                    "report-history.html#r4-hle-recheck",
                    manifest,
                    source,
                    report,
                    fault,
                )
                verify_recheck(page, evidence, "zh")
                if source == HLE_REMAINING:
                    verify_hle_supplement(
                        page.locator(ARCHIVE), supplement, manifest["commit"]
                    )
                if (
                    source in (HLE_BLIND, HLE_SUPPLEMENT, HLE_REMAINING)
                    or fault == "ledger"
                ):
                    verify_cap_section(
                        page.locator(ARCHIVE + ' [data-hle-cap="r4"]'),
                        cap,
                        manifest["commit"],
                        "zh",
                        "r4B0",
                        "r4B1",
                        blind=blind
                        if source in (HLE_SUPPLEMENT, HLE_REMAINING)
                        else None,
                    )
                page.close()
            checks.append({"r4_cap_invalid_sources_rejected": CAP_FAULTS})
            if remaining is not None:
                checks.append(
                    {"r4_remaining_invalid_sources_rejected": R4_REMAINING_FAULTS}
                )
            if supplement is not None:
                checks.append(
                    {"r4_supplement_invalid_sources_rejected": R4_SUPPLEMENT_FAULTS}
                )
            if blind is not None:
                checks.append(
                    {
                        "r4_blind_invalid_sources_rejected": R4_BLIND_FAULTS,
                        "r4_blind_stale_parent_ledger_rejected": True,
                    }
                )
        if evidence:
            verify_rejection(context, args.url, manifest, evidence)
            checks.append({"recheck_invalid_sources_rejected": 4})
        for lang in ("zh", "en"):
            for width in (390, 1440):
                page = context.new_page()
                page.set_viewport_size({"width": width, "height": 1000})
                page.add_init_script(
                    f"localStorage.setItem('vllm-hust_lang', '{lang}')"
                )
                page.goto(args.url + "/b0-b1.html")
                expect(page.locator("#five-dataset-comparison")).to_have_attribute(
                    "data-release", latest, timeout=30000
                )
                expect(page.locator("#comparison")).to_have_count(0)
                page.locator("#release-history-link").click()
                root = page.locator("#report-history")
                expect(root).to_have_attribute("data-loaded", data["schema"])
                expect(root.locator(".report-history-entry")).to_have_count(
                    len(data["entries"])
                )
                verify_recheck(page, evidence, lang)
                recheck = root.locator(ARCHIVE + " [data-r4-hle-recheck]")
                verify_hle_supplement(recheck, supplement, manifest["commit"])
                verify_hle_remaining(recheck, remaining, manifest["commit"])
                section = root.locator(
                    ARCHIVE + " [data-r4-hle-recheck] [data-hle-cap]"
                )
                if cap is None:
                    expect(page.locator("[data-hle-cap]")).to_have_count(0)
                else:
                    expect(section).to_have_attribute("data-hle-cap", "r4")
                    verify_cap_section(
                        section,
                        cap,
                        manifest["commit"],
                        lang,
                        "r4B0",
                        "r4B1",
                        blind=blind,
                    )
                if blind is not None:
                    verify_blind_rows(section, blind, lang)
                days = root.locator("h2 time").all_text_contents()
                assert days == sorted(
                    set(r["date"] for r in data["entries"]), reverse=True
                )
                expect(root.locator('[data-status="current"]')).to_have_count(1)
                for release in catalog["order"]:
                    expect(
                        root.locator(f'[data-archive-release="{release}"] a')
                    ).to_have_attribute("href", f"./b0-b1.html?release={release}")
                expect(
                    root.locator('[data-archive-release="sr5"] a')
                ).to_have_attribute(
                    "href", "./b0-b1.html?release=sr5&comparison=development"
                )
                for entry in data["entries"]:
                    row = root.locator(f'[data-report-id="{entry["id"]}"]')
                    expect(row).to_contain_text(
                        entry["title_zh" if lang == "zh" else "title_en"]
                    )
                    expect(row.locator("a").first).to_have_attribute(
                        "href", entry["report_url"]
                    )
                    if entry.get("website_view") == "b0-b1.html":
                        expect(
                            row.locator('a[href="./b0-b1.html?release=r6"]')
                        ).to_have_count(1)
                    if entry.get("artifact_path"):
                        assert context.request.get(
                            args.url + "/" + entry["artifact_path"]
                        ).ok
                expect(page.locator("#report-history-links a")).to_have_count(1)
                expect(page.locator("#report-history-links a")).to_have_attribute(
                    "href", "./b0-b1.html"
                )
                expect(page.locator("#history-lead")).to_contain_text(
                    "修订不是新增推理"
                    if lang == "zh"
                    else "a revision is not new inference"
                )
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= innerWidth + 1"
                )
                page.screenshot(path=str(args.output / f"archive-{lang}-{width}.png"))
                page.locator("#langToggle").click()
                expect(page.locator("#history-title")).to_have_text(
                    "Report archive" if lang == "zh" else "历史报告"
                )
                switched = "en" if lang == "zh" else "zh"
                verify_recheck(page, evidence, switched)
                verify_hle_supplement(recheck, supplement, manifest["commit"])
                verify_hle_remaining(recheck, remaining, manifest["commit"])
                if cap is not None:
                    verify_cap_section(
                        section,
                        cap,
                        manifest["commit"],
                        switched,
                        "r4B0",
                        "r4B1",
                        blind=blind,
                    )
                    assert page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth + 1"
                    )
                if evidence:
                    page.locator('a[href="#r4-hle-recheck"]').click()
                    expect(page.locator("[data-r4-hle-recheck]")).to_be_in_viewport()
                    page.screenshot(path=str(args.output / f"r4-{lang}-{width}.png"))
                # A new document cannot rely on native fragment navigation before the archive is ready.
                day = days[len(days) // 2]
                page.goto(args.url + f"/report-history.html?archive=1#date-{day}")
                expect(page.locator(f"#date-{day} h2")).to_be_in_viewport()
                page.goto(args.url + "/b0-b1.html#method-1")
                expect(page).to_have_url(args.url + "/b0-b1.html#method-1")
                catalog = context.request.get(
                    args.url + "/data/engine-release-history-v1.json"
                ).json()
                latest = latest_official_release(catalog)
                expect(page.locator("#five-dataset-comparison")).to_have_attribute(
                    "data-release", latest, timeout=30000
                )
                expect(page.locator("#comparison-detail-dialog")).to_be_visible()
                expect(page.locator("#comparison")).to_have_count(0)
                page.goto(args.url + "/b0-b1.html?release=r8")
                expect(page.locator("#five-dataset-comparison")).to_have_attribute(
                    "data-loaded", "r8-continuous-20261117", timeout=30000
                )
                checks.append(
                    {
                        "language": lang,
                        "width": width,
                        "entries": len(data["entries"]),
                        "r4_hle_cap_verified": cap is not None,
                        "r4_blind_followup_verified": blind is not None,
                        "r4_hle_supplement_verified": supplement is not None,
                    }
                )
                page.close()
        page = context.new_page()
        page.route(
            "**/data/report-history-v1.json",
            lambda route: route.fulfill(json={"entries": []}),
        )
        page.goto(args.url + "/report-history.html")
        expect(page.locator("#report-history")).to_have_attribute(
            "data-error", "publication-rejected"
        )
        expect(page.locator(".report-history-entry")).to_have_count(0)
        checks.append({"corrupt_source": "rejected"})
        browser.close()
    (args.output / "receipt.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(f"PASS: {len(checks)} report archive cases; no inference requests")


if __name__ == "__main__":
    main()
