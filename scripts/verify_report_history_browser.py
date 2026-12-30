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


def read_cap(request, base, manifest):
    entries = [f for f in manifest["files"] if f["website_path"] == HLE_CAP]
    if not entries:
        return None
    (entry,) = entries
    response = request.get(base.rstrip("/") + "/" + HLE_CAP)
    body = response.body()
    assert response.ok and len(body) == entry["bytes"]
    assert hashlib.sha256(body).hexdigest() == entry["sha256"]
    report = json.loads(body)
    assert report["formal_pair"] is False and report["score_updates"] == 0
    return report


def verify_cap_section(section, report, commit, lang, *runs):
    """Compare the B0 and archive views with the same source, including both repeats."""
    expect(section).to_be_visible()
    zh = lang == "zh"
    expect(section.locator("[role=region]")).to_have_accessible_name(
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


def open_invalid_cap(page, base, path, manifest, report, fault):
    """Isolate transport, integrity and semantic failures without mutating the publication."""
    fake = deepcopy(manifest)
    entry = next(f for f in fake["files"] if f["website_path"] == HLE_CAP)
    changed = deepcopy(report)
    if fault == "unpublished":
        fake["files"].remove(entry)
    elif fault == "decisions":
        digest = changed["decisions_sha256"]
        changed["decisions_sha256"] = ("0" if digest[0] != "0" else "1") + digest[1:]
    elif fault == "scores":
        changed["score_updates"] += 1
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
    url = base.rstrip("/") + "/" + HLE_CAP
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
        expect(page.locator('[data-detail="hle-cap"], [data-hle-cap]')).to_have_count(0)
    finally:
        page.unroute(url)
        page.unroute(manifest_url)


def verify_recheck(page, evidence, lang):
    section = page.locator(ARCHIVE + " [data-r4-hle-recheck]")
    if evidence is None:
        expect(section).to_have_count(0)
        return
    expect(section).to_have_count(1)
    expect(section.locator("h4")).to_contain_text(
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
        cap = read_cap(context.request, args.url, manifest)
        if cap is not None:
            assert evidence and cap["decisions_sha256"] == evidence["decisions_sha256"]
            for fault in CAP_FAULTS:
                page = context.new_page()
                page.add_init_script("localStorage.setItem('vllm-hust_lang','zh')")
                open_invalid_cap(
                    page,
                    args.url,
                    "report-history.html#r4-hle-recheck",
                    manifest,
                    cap,
                    fault,
                )
                verify_recheck(page, evidence, "zh")
                page.close()
            checks.append({"r4_cap_invalid_sources_rejected": CAP_FAULTS})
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
                section = root.locator(
                    ARCHIVE + " [data-r4-hle-recheck] [data-hle-cap]"
                )
                if cap is None:
                    expect(page.locator("[data-hle-cap]")).to_have_count(0)
                else:
                    expect(section).to_have_attribute("data-hle-cap", "r4")
                    verify_cap_section(
                        section, cap, manifest["commit"], lang, "r4B0", "r4B1"
                    )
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
                if cap is not None:
                    verify_cap_section(
                        section, cap, manifest["commit"], switched, "r4B0", "r4B1"
                    )
                    assert page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth + 1"
                    )
                if evidence:
                    page.locator('a[href="#r4-hle-recheck"]').click()
                    expect(page.locator("[data-r4-hle-recheck]")).to_be_in_viewport()
                    page.screenshot(path=str(args.output / f"r4-{lang}-{width}.png"))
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
