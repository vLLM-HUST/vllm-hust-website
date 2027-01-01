"""Check the assembled site's B0/B1 selectors; does not generate measurements."""

import argparse
import hashlib
import json
import os
from copy import deepcopy
from decimal import ROUND_DOWN, Decimal
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from playwright.sync_api import expect, sync_playwright

from verify_report_history_browser import (
    CAP_FAULTS,
    HLE_BLIND,
    HLE_CAP,
    HLE_REMAINING,
    HLE_SUPPLEMENT,
    REMAINING_FAULTS,
    SUPPLEMENT_FAULTS,
    open_invalid_diagnostic,
    read_diagnostics,
    read_hle_remaining,
    read_hle_supplement,
    verify_cap_section,
    verify_hle_remaining,
    verify_hle_supplement,
)

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--base-url", default="http://127.0.0.1:8000")
parser.add_argument(
    "--output", type=Path, default=Path("output/playwright/baseline-version")
)
parser.add_argument("--language", choices=("zh", "en"), default="zh")
args = parser.parse_args()
export_events = {}
R11_SUPPLEMENT = "data/r11-35b-synthetic-c8-20261230-v1.json"
COVERAGE = "data/r11-comparison-coverage-v1.json"
OFFICIAL_030 = "official-0.30.0"
B0_BLIND_FAULTS = ("missing", "digest", "ledger")
HLE_RECHECK = "data/hle-judge-recheck-20261230-v1.json"
HLE_BASELINES = ("official-0.23.0", "candidate-0.28.0rc1-source", OFFICIAL_030)
DRAFT_AUDIT = "data/b0-030-draft-envelope-audit-v1.json"
C8_PHASES = ("4096-formal", "16384-formal")


def reveal_options(page):
    panel = page.locator(".comparison-options")
    if panel.get_attribute("open") is None:
        panel.locator("summary").click()


def observe_exports(page):
    events = []
    export_events[page] = events
    page.on(
        "console",
        lambda message: events.append(
            {"kind": "console", "type": message.type, "text": message.text}
        ),
    )
    page.on(
        "pageerror",
        lambda error: events.append({"kind": "pageerror", "text": str(error)}),
    )
    page.on(
        "download",
        lambda download: events.append(
            {"kind": "download", "filename": download.suggested_filename}
        ),
    )
    cdp = page.context.new_cdp_session(page)
    cdp.send("Log.enable")
    cdp.on(
        "Log.entryAdded",
        lambda event: events.append({"kind": "browser-log", "entry": event}),
    )
    page.add_init_script("""(()=>{
      const probe=window.__comparisonExportProbe=[];
      const save=(kind,value={})=>{probe.push({kind,at:performance.now(),...value});if(probe.length>100)probe.shift()};
      document.addEventListener('click',event=>{const button=event.target.closest?.('#comparison-export');
        if(button)save('click',{trusted:event.isTrusted,onclickBound:typeof button.onclick==='function'})},true);
      const create=URL.createObjectURL,revoke=URL.revokeObjectURL,click=HTMLAnchorElement.prototype.click;
      URL.createObjectURL=function(blob){const url=create.call(this,blob);save('blob-created',{url,bytes:blob.size});return url};
      URL.revokeObjectURL=function(url){save('blob-revoked',{url});return revoke.call(this,url)};
      HTMLAnchorElement.prototype.click=function(){if(this.download)save('anchor-click',{url:this.href,filename:this.download});return click.call(this)};
    })()""")


def download_selection(page):
    def state():
        try:
            return page.evaluate("""()=>({url:location.href,root:{...document.querySelector('#five-dataset-comparison').dataset},
          baseline:document.querySelector('#comparison-baseline-select')?.value,
          release:document.querySelector('#comparison-release-select')?.value,
          onclickBound:typeof document.querySelector('#comparison-export')?.onclick==='function',
          events:window.__comparisonExportProbe||[]})""")
        except Exception as error:
            return {"url": page.url, "state_error": str(error)}

    before = state()
    stage = "click-and-wait-for-download"
    try:
        with page.expect_download() as download:
            page.locator("#comparison-export").click()
        stage = "download-started"
        failure = download.value.failure()
        assert failure is None, "Export download failed: " + str(failure)
        stage = "download-completed"
        return json.loads(Path(download.value.path()).read_bytes())
    except Exception as error:
        args.output.mkdir(parents=True, exist_ok=True)
        evidence = {
            "stage": stage,
            "before": before,
            "after": state(),
            "error": str(error),
            "browser_events": export_events[page],
        }
        (args.output / "export-failure.json").write_text(
            json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print("EXPORT_FAILURE", json.dumps(evidence, ensure_ascii=False), flush=True)
        try:
            page.screenshot(
                path=str(args.output / "export-failure.png"), full_page=True
            )
        except Exception as screenshot_error:
            print("Export screenshot failed:", screenshot_error, flush=True)
        raise


def read_export_blob(page):
    # Verify each pairing's actual link and Blob without repeated native download events.
    name, payload = page.locator("#comparison-export").evaluate(
        """button=>new Promise((resolve,reject)=>{
          const controller=new AbortController();
          const timer=setTimeout(()=>{
            controller.abort();
            reject(new Error('Export did not emit a download link'));
          },5000);
          document.addEventListener('click',async event=>{
            const link=event.target.closest('a[download]');
            if(!link||!link.href.startsWith('blob:'))return;
            event.preventDefault();
            clearTimeout(timer);
            controller.abort();
            try {
              const response=await fetch(link.href);
              if(!response.ok)throw Error('Export Blob unreadable');
              resolve([link.download,await response.json()]);
            } catch(error) { reject(error); }
          },{capture:true,signal:controller.signal});
          button.click();
        })"""
    )
    assert name == f"{payload['baseline']}-B1-{payload['candidate']}.json"
    return payload


def context_contrasts(page):
    return page.locator(
        "#context-tenant-supplement th,#context-tenant-supplement td"
    ).evaluate_all(
        """nodes=>{
          const rgba=color=>{const v=color.match(/[\\d.]+/g).map(Number);return v.length===3?[...v,1]:v};
          const over=(a,b)=>a.slice(0,3).map((v,i)=>v*a[3]+b[i]*(1-a[3]));
          const luminance=rgb=>rgb.map(v=>v/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4)
            .reduce((sum,v,i)=>sum+v*[0.2126,0.7152,0.0722][i],0);
          return nodes.map(node=>{
            const ancestors=[];for(let n=node;n;n=n.parentElement)ancestors.push(n);
            const bg=ancestors.reverse().reduce((color,n)=>over(rgba(getComputedStyle(n).backgroundColor),color),[255,255,255]);
            const foreground=over(rgba(getComputedStyle(node).color),bg);
            const values=[luminance(foreground),luminance(bg)].sort((a,b)=>a-b);
            return (values[1]+0.05)/(values[0]+0.05);
          });
        }"""
    )


def verify_development_priority(page, releases, baselines):
    original = "original018-cann8.5.1"
    assert "sr1" in releases
    sr = ["sr1"] + [
        item for item in releases if item.startswith("sr") and item != "sr1"
    ]
    alternate = next(item for item in baselines if item != original)
    base = args.base_url.rstrip("/") + "/b0-b1.html"

    def wait_release(value):
        page.wait_for_function(
            '(id)=>document.querySelector("#five-dataset-comparison").dataset.release===id',
            arg=value,
        )

    def verify_original(native=False):
        page.wait_for_function(
            '(id)=>document.querySelector("#five-dataset-comparison").dataset.baselineId===id',
            arg=original,
        )
        assert page.locator("#comparison-baseline-select").input_value() == original
        assert page.locator('[data-comparison="selected-b0"]').count() == 1
        assert page.locator(".metric-change").count() == 0
        assert page.locator("[data-baseline-observation]").count() > 0
        assert "comparison" not in parse_qs(urlparse(page.url).query)
        exported = download_selection(page) if native else read_export_blob(page)
        assert exported["baseline"] == original and exported["candidate"] == sr[0]
        assert exported["paired"] is False

    page.goto(base + "?" + urlencode({"release": sr[0], "comparison": "development"}))
    page.wait_for_selector('[data-baseline-id="B1-r8"]', timeout=60000)
    assert page.locator("#comparison-baseline-select").count() == 0
    if len(sr) > 1:
        page.select_option("#comparison-release-select", sr[1])
        wait_release(sr[1])
        assert parse_qs(urlparse(page.url).query)["comparison"] == ["development"]
    page.select_option("#comparison-release-select", "r10")
    wait_release("r10")
    assert "comparison" not in parse_qs(urlparse(page.url).query)
    reveal_options(page)
    page.select_option("#comparison-baseline-select", alternate)
    page.select_option("#comparison-release-select", sr[0])
    wait_release(sr[0])
    reveal_options(page)
    page.select_option("#comparison-baseline-select", original)
    verify_original(native=True)
    page.reload()
    verify_original()
    page.goto(
        base
        + "?"
        + urlencode({"release": sr[0], "comparison": "development", "b0": original})
    )
    verify_original()
    page.reload()
    verify_original()


def table_rows(table):
    return table.locator("tbody tr").evaluate_all(
        "rows=>rows.map(row=>[...row.cells].map(cell=>cell.textContent.trim()))"
    )


def hle_recheck_tables(record):
    """Use the published marginals for scores and the transitions for label changes."""
    scores, changes = [], []
    for name in ("gold", "revision"):
        track = record["tracks"][name]
        old, new = track["original"], track["rejudged"]
        scores.append(
            [
                old["correct"],
                new["correct"],
                track["total"],
                old["incorrect"],
                new["incorrect"],
                old["unresolved"],
                new["unresolved"],
            ]
        )
        right, wrong, unresolved = track["transitions"]
        changes.append([*unresolved, right[1], wrong[0], right[2] + wrong[2]])
    for rows in (scores, changes):
        rows.insert(0, [sum(values) for values in zip(*rows, strict=True)])
    assert scores[0][2] == record["matched_requests"]
    labels = ["合计" if args.language == "zh" else "Total", "gold", "revision"]
    return (
        [
            [label, f"{old}/{total}", f"{new}/{total}", *map(str, counts)]
            for label, (old, new, total, *counts) in zip(labels, scores, strict=True)
        ],
        [[label, *map(str, row)] for label, row in zip(labels, changes, strict=True)],
    )


def verify_cap_dialog(page, report, baseline, commit, linked=False, blind=None):
    title = (
        "限长复判与盲审" if args.language == "zh" else "Reasoning cap and blind review"
    )
    button = page.locator('[data-hle-recheck-overview] button[data-detail="hle-cap"]')
    expect(button).to_be_visible()
    expect(button).to_contain_text(title)
    if not linked:
        button.focus()
        page.keyboard.press("Enter")
    dialog = page.locator("#comparison-detail-dialog[open]")
    expect(dialog.locator("h2")).to_have_text(title)
    verify_cap_section(
        dialog.locator(f'[data-hle-cap="{baseline}"]'),
        report,
        commit,
        args.language,
        baseline,
        blind=blind,
    )
    assert dialog.evaluate("d=>d.scrollWidth<=d.clientWidth+1")
    page.keyboard.press("Escape")
    expect(dialog).to_have_count(0)
    if not linked:
        expect(button).to_be_focused()


def verify_hle_supplement_dialog(page, report, commit, remaining, linked=False):
    button = page.locator('button[data-detail="hle-supplement"]')
    if report is None:
        expect(button).to_have_count(0)
        return
    expect(button).to_be_visible()
    if not linked:
        button.press("Enter")
    dialog = page.locator("#comparison-detail-dialog[open]")
    verify_hle_supplement(dialog, report, commit)
    verify_hle_remaining(dialog, remaining, commit)
    assert dialog.evaluate("d=>d.scrollWidth<=d.clientWidth+1")
    closed_url = page.url.split("#", 1)[0]
    page.keyboard.press("Escape")
    expect(dialog).to_have_count(0)
    if linked:
        expect(page).to_have_url(closed_url)
    else:
        expect(button).to_be_focused()


def verify_hle_absent(page, payload):
    expect(page.locator('[data-detail="hle-supplement"]')).to_have_count(0)
    expect(page.locator("[data-blind-followup]")).to_have_count(0)
    expect(page.locator('[data-detail="hle-cap"], [data-hle-cap]')).to_have_count(0)
    expect(page.locator("[data-hle-recheck-overview]")).to_have_count(0)
    expect(page.locator('[data-detail="hle-recheck"]')).to_have_count(0)
    assert (
        "hle_judge_recheck" not in payload and "hle_judge_recheck_source" not in payload
    )


def verify_hle_recheck(page, report, descriptor, payload, commit):
    """Use the real per-selection download and exercise the dedicated dialog."""
    if report is None:
        verify_hle_absent(page, payload)
        return
    baseline = payload["baseline"]
    overview = page.locator("[data-hle-recheck-overview]")
    record = report["baselines"][baseline]
    protocol = {
        k: v for k, v in report.items() if k not in ("baselines", "historical_r4")
    }
    assert payload["paired"] is protocol["formal_pair"] is False
    assert payload["hle_judge_recheck"] == dict(
        protocol, baseline=baseline, record=record
    )
    assert payload["hle_judge_recheck_source"] == descriptor
    scores, changes = hle_recheck_tables(record)
    _, before, after, _, _, old_unknown, new_unknown = scores[0]
    zh = args.language == "zh"
    title = "B0 HLE 复判" if zh else "B0 HLE regrade"
    expect(overview).to_be_visible()
    expect(overview.locator("strong")).to_have_text(title)
    expect(overview).to_contain_text(f"{before} → {after}")
    expect(overview).to_contain_text(f"{old_unknown} → {new_unknown}")
    button = overview.locator('[data-detail="hle-recheck"]')
    button.focus()
    page.keyboard.press("Enter")
    dialog = page.locator("#comparison-detail-dialog[open]")
    expect(dialog.locator("h2")).to_have_text(title)
    section = dialog.locator(f'[data-hle-recheck="{baseline}"]')
    expect(section).to_be_visible()
    expect(section).to_contain_text(
        "不计入正式配对验收" if zh else "does not count toward formal paired acceptance"
    )
    for term in (
        "B1 R8",
        "disable_any_whitespace",
        "strict_json",
        str(report["max_tokens"]),
    ):
        expect(section).to_contain_text(term)
    for stage in ("old", "new"):
        outside = record[stage + "_structural_tails"]
        inside = record[stage + "_string_truncations"]
        if stage == "new" and new_unknown == "0":
            expect(section).to_contain_text(
                "复判已全部判定" if zh else "All answers received a valid grade"
            )
        else:
            prefix = (
                ("原判未决" if zh else "Originally unresolved")
                if stage == "old"
                else ("复判未决" if zh else "Unresolved after regrading")
            )
            suffix = (
                f"字符串外长空白 {outside}，字符串内截断 {inside}"
                if zh
                else f"{outside} with long whitespace outside JSON strings, {inside} truncated inside a string"
            )
            expect(section).to_contain_text(f"{prefix} · {suffix}")
    for name, expected in (("scores", scores), ("changes", changes)):
        table = section.locator(f"[data-hle-recheck-{name}] table")
        expect(table).to_be_visible()
        assert table_rows(table) == expected
    sources = section.locator("[data-hle-recheck-sources]")
    report_url = (
        f"https://github.com/vLLM-HUST/vllm-hust-benchmark/blob/{commit}/"
        "reports/hle-judge-recheck-20261230/README.md"
    )
    expect(sources.locator(f'a[href="{report_url}"]')).to_be_visible()
    expect(sources.locator(f'a[href="./{HLE_RECHECK}"]')).to_be_visible()
    assert dialog.evaluate("d=>d.scrollWidth<=d.clientWidth+1")
    page.keyboard.press("Escape")
    expect(button).to_be_focused()


def verify_original_hle_grades(page, result, baselines, has_recheck):
    baseline = result["baseline"]
    historical = next(p for p in baselines[baseline]["profiles"] if p["id"] == "hle")
    original = next(row for row in result["rows"] if row["id"] == "hle")
    assert original["baselineQuality"] == historical["quality"]
    assert (
        original["baselineObservation"]["source_seal_sha256"]
        == historical["arm"]["source_seal_sha256"]
    )
    page.locator('[data-detail="quality"]').click()
    dialog = page.locator("#comparison-detail-dialog[open]")
    if not has_recheck:
        expect(
            dialog.locator("[data-hle-recheck], [data-hle-recheck-sources]")
        ).to_have_count(0)
    grades = dialog.locator("[data-score-tracks] table").first
    expect(grades).to_be_visible()
    rows = [
        row[2:]
        for row in table_rows(grades)
        if row[1] == historical.get("label", "hle")
    ]
    for name, track in historical["quality"]["tracks"].items():
        assert [
            name,
            f"{track['successes']}/{track['total']}",
            str(track["graded"]),
            str(track["unresolved"]),
        ] in rows
    page.keyboard.press("Escape")


def verify_cap_rejections(
    page, publication, cap, blind, report, descriptor, baselines, supplement, remaining
):
    """A rejected follow-up must leave both the archived score and the first regrade intact."""
    base = args.base_url.rstrip("/")
    commit = publication["commit"]
    cases = [(HLE_CAP, cap, fault) for fault in CAP_FAULTS]
    if blind is not None:
        cases.extend((HLE_BLIND, blind, fault) for fault in B0_BLIND_FAULTS)
    if supplement is not None:
        cases.extend((HLE_SUPPLEMENT, supplement, fault) for fault in SUPPLEMENT_FAULTS)
    if remaining is not None:
        cases.extend((HLE_REMAINING, remaining, fault) for fault in REMAINING_FAULTS)
    for index, (source, diagnostic, fault) in enumerate(cases):
        baseline = HLE_BASELINES[index % len(HLE_BASELINES)]
        release, detail = (
            ("r11", "hle-supplement")
            if source in (HLE_SUPPLEMENT, HLE_REMAINING)
            else ("r10", "hle-cap")
        )
        path = f"b0-b1.html?release={release}&b0={baseline}#{detail}"
        open_invalid_diagnostic(
            page, base, path, publication, source, diagnostic, fault
        )
        if source == HLE_REMAINING:
            verify_hle_supplement_dialog(page, supplement, commit, None, linked=True)
        if source == HLE_BLIND:
            verify_cap_dialog(page, cap, baseline, commit, linked=True)
        expect(page.locator("#comparison-detail-dialog[open]")).to_have_count(0)
        if source == HLE_SUPPLEMENT:
            verify_cap_dialog(page, cap, baseline, commit, blind=blind)
        result = read_export_blob(page)
        assert (result["baseline"], result["candidate"]) == (baseline, release)
        verify_hle_recheck(page, report, descriptor, result, commit)
        verify_original_hle_grades(page, result, baselines, has_recheck=True)


def verify_hle_rejections(page, publication, report, baselines):
    """Fail closed for the regrade only. Original scores must stay accessible."""
    base = args.base_url.rstrip("/") + "/"
    manifest_url = base + "data/benchmark-source-manifest.json"
    url = base + HLE_RECHECK
    for baseline, fault in zip(
        HLE_BASELINES, ("checksum", "denominator", "answers"), strict=True
    ):
        changed = deepcopy(report)
        record = changed["baselines"][baseline]
        if fault == "denominator":
            record["tracks"]["gold"]["total"] += 1
        elif fault == "answers":
            other = changed["baselines"][HLE_BASELINES[0]]
            key = "solver_index_sha256"
            assert record[key] != other[key]
            record[key], other[key] = other[key], record[key]
        # Update the manifest for semantic faults so the digest check alone cannot reject them.
        body = json.dumps(changed).encode()
        manifest = deepcopy(publication)
        entry = next(f for f in manifest["files"] if f["website_path"] == HLE_RECHECK)
        digest = hashlib.sha256(body).hexdigest()
        if fault == "checksum":
            digest = ("0" if digest[0] != "0" else "1") + digest[1:]
        entry.update(sha256=digest, bytes=len(body))
        page.route(manifest_url, lambda route: route.fulfill(json=manifest))
        page.route(
            url, lambda route: route.fulfill(content_type="application/json", body=body)
        )
        try:
            with page.expect_response(url):
                page.goto(
                    base + "b0-b1.html?" + urlencode({"release": "r10", "b0": baseline})
                )
            page.locator("#comparison-export").wait_for()
            result = read_export_blob(page)
            assert (result["baseline"], result["candidate"]) == (baseline, "r10")
            verify_hle_absent(page, result)
            verify_original_hle_grades(page, result, baselines, has_recheck=False)
        finally:
            page.unroute(url)
            page.unroute(manifest_url)


def verify_full_baseline_details(
    page,
    source,
    label,
    width,
    scheme,
    prefix="",
    repair=None,
    commit=None,
    ft_pair=None,
    recheck=None,
):
    """Read the two existing dialogs; do not invent paired goals or grades."""
    expected_tracks = [
        [
            label,
            row.get("label", row["id"]),
            track,
            str(grade["successes"]) + "/" + str(grade["total"]),
            str(grade["graded"]),
            str(grade.get("unresolved", grade.get("judge_unresolved", "—"))),
        ]
        for row in source["profiles"]
        for track, grade in (row.get("quality") or {}).get("tracks", {}).items()
        if row.get("quality")
    ]
    page.evaluate("window.scrollTo(0,0)")
    page.screenshot(
        path=str(args.output / f"{prefix}layout-{width}-{scheme}.png"), full_page=True
    )
    page.locator('[data-detail="quality"]').click()
    dialog = page.locator("#comparison-detail-dialog")
    assert dialog.is_visible()
    actual_tracks = table_rows(dialog.locator("table").nth(1))
    assert actual_tracks == expected_tracks
    if recheck:
        detail = dialog.locator(f'[data-hle-recheck="{source["baseline_id"]}"]')
        expect(detail).to_be_visible()
        scores, changes = hle_recheck_tables(recheck)
        assert table_rows(detail.locator("[data-hle-recheck-scores] table")) == scores
        assert table_rows(detail.locator("[data-hle-recheck-changes] table")) == changes
    text = dialog.inner_text()
    hle = next(row for row in source["profiles"] if row["id"] == "hle")
    scope = hle["execution_scope"]
    assert (
        "B0 HLE " + str(scope["selected_tasks"]) + "/" + str(scope["source_tasks"])
        in text
    )
    assert hle["quality"]["judge_model"] in text
    assert "替代裁判" in text or "substitute judge" in text
    assert "SWE/Terminal" in text and ("轨迹推理" in text or "trace inference" in text)
    page.screenshot(
        path=str(args.output / f"{prefix}quality-{width}-{scheme}.png"), full_page=True
    )
    if width == 390:
        last_grade = (
            dialog.locator("table").nth(1).locator("tbody tr").last.locator("td").last
        )
        last_grade.scroll_into_view_if_needed()
        bounds, frame = last_grade.bounding_box(), dialog.bounding_box()
        assert (
            frame["x"] <= bounds["x"]
            and bounds["x"] + bounds["width"] <= frame["x"] + frame["width"]
        )
        dialog.locator("p").last.scroll_into_view_if_needed()
        page.screenshot(
            path=str(args.output / f"{prefix}quality-right-{width}-{scheme}.png"),
            full_page=True,
        )
    dialog.locator(".dialog-close").click()
    assert not dialog.is_visible()
    page.locator('[data-detail="compute"]').click()
    assert dialog.is_visible()
    actual_native = dialog.locator("tbody tr").evaluate_all(
        "rows=>rows.map(row=>[...row.cells].map(cell=>cell.textContent.trim()))"
    )
    native = source["native_timing"]
    assert len(actual_native) == len(native["repetitions"]) == 3
    for actual, expected in zip(actual_native, native["repetitions"], strict=True):
        assert int(actual[0]) == expected["repetition"]
        assert float(actual[1]) == expected["T_seconds"]
        assert int(actual[2]) == expected["output_tokens"]
    assert source["F"] is source["efficiency_percent"] is native["F_interval"] is None
    assert source["automatic_ft_audit"]["status"] == "ineligible"
    text = dialog.inner_text()
    assert "F 与效率未计算" in text or "F and efficiency are uncomputed" in text
    assert (
        "算量适用性未通过" in text or "Arithmetic applicability is ineligible" in text
    )
    patch_detail = dialog.locator("[data-b0-kv-prefix-repair]")
    if repair:
        assert patch_detail.is_visible()
        interval = "–".join(
            f"{float(value):.3f}" for value in repair["tflops_per_card_interval"]
        )
        assert interval in patch_detail.inner_text()
        assert "3 × 200" in patch_detail.inner_text()
        assert patch_detail.locator(":scope > p > a").get_attribute("href") == (
            f"https://github.com/vLLM-HUST/vllm-hust-benchmark/blob/{commit}/"
            "reports/b0-mtp-kv-prefix-repair-v1/README.md"
        )
    else:
        assert patch_detail.count() == 0
    comparison_detail = dialog.locator("[data-r10-patched-b0-ft]")
    overview = page.locator("[data-b0-ft-overview]")
    if ft_pair:
        pair, b1 = ft_pair
        assert comparison_detail.is_visible()
        interval = "–".join(
            f"{float(value):.3f}"
            for value in pair["B1_over_B0_effective_compute_interval"]
        )
        assert interval in overview.inner_text()
        assert overview.locator("a").get_attribute("href") == comparison_detail.locator(
            "a"
        ).get_attribute("href")
        formal = page.locator("[data-outline-scope] a").get_attribute("href")
        assert parse_qs(urlparse(formal).query)["revision"] == [b1["package_version"]]
        detail = comparison_detail.inner_text()
        for values in (
            b1["tflops_per_card_interval"],
            pair["B1_over_B0_effective_compute_interval"],
        ):
            assert "–".join(f"{float(value):.3f}" for value in values) in detail
        for arm in (pair["B0"], b1):
            assert f"{float(arm['T_seconds']):.3f} s" in detail
        assert comparison_detail.locator("a").get_attribute("href") == (
            f"https://github.com/vLLM-HUST/vllm-hust-benchmark/blob/{commit}/"
            "reports/r10-stable-patched-b0-ft-20261123-v1/README.md"
        )
    else:
        assert comparison_detail.count() == 0
        assert overview.count() == 0
    page.screenshot(
        path=str(args.output / f"{prefix}compute-{width}-{scheme}.png"), full_page=True
    )
    if width == 390:
        tokens = dialog.locator("tbody tr").last.locator("td").last
        tokens.scroll_into_view_if_needed()
        bounds, frame = tokens.bounding_box(), dialog.bounding_box()
        assert (
            frame["x"] <= bounds["x"]
            and bounds["x"] + bounds["width"] <= frame["x"] + frame["width"]
        )
        page.screenshot(
            path=str(args.output / f"{prefix}compute-right-{width}-{scheme}.png"),
            full_page=True,
        )
    dialog.locator(".dialog-close").click()
    assert not dialog.is_visible()


def verify_candidate_reports(page, entry, commit):
    expected_reports = {"native-rms": 21, "contiguous-restore": 28}
    v2_source = entry.get("candidate_submission_assessment")
    assessment = None
    if v2_source:
        response = page.request.get(args.base_url.rstrip("/") + "/" + v2_source["path"])
        raw = response.body()
        assert response.ok and len(raw) == v2_source["bytes"]
        assert hashlib.sha256(raw).hexdigest() == v2_source["sha256"]
        assessment = json.loads(raw)
    panels = page.locator("[data-candidate-report]")
    assert panels.count() == len(expected_reports)
    for kind, count in expected_reports.items():
        panel = page.locator(f"[data-candidate-report='{kind}']")
        source = next(
            item
            for item in entry["sources"]
            if f"-{kind}-fixed-five-" in item["url"]
            and item["url"].endswith("/summary.json")
        )
        assert panel.get_by_text("JSON", exact=False).get_attribute("href") == source[
            "url"
        ].replace("/blob/main/", f"/blob/{commit}/")
        filename = source["url"].split("/reports/", 1)[1]
        response = page.request.get(args.base_url.rstrip("/") + "/data/" + filename)
        raw = response.body()
        assert response.ok and len(raw) == source["bytes"]
        assert hashlib.sha256(raw).hexdigest() == source["sha256"]
        report = json.loads(raw)
        panel.locator(":scope > summary").click()
        panel.locator("[data-candidate-metrics][data-state=loaded]").wait_for(
            timeout=20000
        )
        assert "672" in panel.inner_text()
        tables = panel.locator("[data-candidate-metrics] table")
        assert tables.first.locator("tbody tr").count() == count
        assert tables.last.locator("tbody tr").count() == 4
        assert set(
            tables.first.locator("tbody tr td:last-child").all_text_contents()
        ) == {
            arm["source_seal_sha256"]
            for arms in report["measurements"].values()
            for arm in arms.values()
        }
        if assessment:
            verify_candidate_v2(panel, assessment["candidates"][kind], report)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        panel.locator(":scope > summary").click()
    history = page.locator("#rms-revision")
    history.locator("summary").click()
    history.locator(".rms-revision-metrics[data-state=loaded]").wait_for(timeout=20000)
    assert history.locator("tbody tr").count() == 12
    history.locator("summary").click()


def verify_candidate_v2(panel, record, report):
    v2 = panel.locator("[data-candidate-v2][data-state=loaded]")
    v2.wait_for(timeout=20000)
    targets = record["targets"]
    assert record["selection"]["release"] == report["release"]
    pass_text = ("达成", "未达成") if args.language == "zh" else ("Met", "Not met")
    rows = v2.locator("table").first.locator("tbody tr").all()
    assert len(rows) == 4
    for index, row in enumerate(rows, 1):
        assert row.locator("td").all_text_contents() == [
            pass_text[not targets[f"4.{index}"][gate]["met"]]
            for gate in ("milestone", "final")
        ]
    text = v2.inner_text()
    assert record["selection"]["release"] in text
    assert "MMLU-Pro 200 / out256" in text
    assert "Terminal-Bench 2.1" in text and "C24" in text
    assert f"{float(targets['4.1']['efficiency_lower_percent']['B1']):.2f}%" in text
    assert targets["4.1"]["native"]["native_seals"]["B1"] in text
    assert (
        f"{float(targets['4.4']['four_tenant']['unit_cost_reduction_percent']):.2f}%"
        in text
    )
    assert set(
        v2.locator("a").evaluate_all("(nodes) => nodes.map(node => node.href)")
    ) >= {source["url"] for source in record["sources"].values()}
    seal = v2.locator("details")
    seal.locator("summary").click()
    assert targets["4.3"]["paired"]["arm_seals"]["B1"] in seal.inner_text()
    for task in targets["4.3"]["baseline_context"]["workload"]["task_ids"]:
        assert task in seal.inner_text()


def verify_candidate_checksum(page, report_query):
    base = args.base_url.rstrip("/") + "/b0-b1.html"
    pattern = "**/data/r10-native-rms-fixed-five-*/summary.json"
    page.route(
        pattern,
        lambda route: route.fulfill(
            status=200, content_type="application/json", body="{}"
        ),
    )
    page.goto(base + report_query)
    panel = page.locator("[data-candidate-report='native-rms']")
    panel.locator(":scope > summary").click()
    panel.locator("[data-candidate-metrics][data-state=unavailable]").wait_for()
    assert panel.locator("tbody tr").count() == 0
    page.unroute(pattern)


def verify_candidate_v2_checksum(page, entry, report_query):
    source = entry.get("candidate_submission_assessment")
    if not source:
        return
    base = args.base_url.rstrip("/") + "/b0-b1.html"
    pattern = "**/" + source["path"]
    page.route(
        pattern,
        lambda route: route.fulfill(
            status=200, content_type="application/json", body="{}"
        ),
    )
    page.goto(base + report_query)
    if entry.get("stable_evidence"):
        page.locator("#submission-v2 [data-stable-assessment-unavailable]").wait_for()
        assert page.locator("#submission-v2 tbody tr").count() == 0
    panel = page.locator("[data-candidate-report='native-rms']")
    panel.locator(":scope > summary").click()
    panel.locator("[data-candidate-v2][data-state=unavailable]").wait_for()
    assert panel.locator("[data-candidate-v2] tbody tr").count() == 0
    panel.locator("[data-candidate-metrics][data-state=loaded]").wait_for()
    page.unroute(pattern)


def verify_archived_cards_checksum(page, archived_record):
    base = args.base_url.rstrip("/") + "/b0-b1.html"
    pattern = "**/data/b0-archived-card-provenance-v1.json"
    page.route(
        pattern,
        lambda route: route.fulfill(
            status=200, content_type="application/json", body="{}"
        ),
    )
    baseline = archived_record["baseline_id"]
    page.goto(base + "?" + urlencode({"release": "r10", "b0": baseline}))
    page.wait_for_selector("#comparison-export")
    result = read_export_blob(page)
    row = next(
        item for item in result["rows"] if item["id"] == archived_record["profile_id"]
    )
    assert (
        row["baselineObservation"]["source_seal_sha256"]
        == archived_record["source_seal_sha256"]
    )
    assert row["baselineObservation"]["physical_cards"] is None
    assert "baselineCardMapping" not in row
    page.unroute(pattern)


def verify_r11_supplement(page, payload, supplement, baseline, rental, patched, entry):
    """Compare the R11 single-arm display and native download with sealed sources."""
    history = supplement["historical"]
    cost_key = "estimated_cny_per_million_successful_output_tokens"
    assert payload["independent_b1_supplement"] == supplement
    assert payload["independent_b1_rental"]["workloads"] == history["cost"]
    assert payload["independent_b0_rental"]["workloads"] == rental["workloads"]
    assert payload["original_campaign_status"] == baseline["original_campaign_status"]
    assert payload["patched_b0_ft"] == patched
    assert payload["paired"] is supplement["paired"] is False
    assert supplement["release"] == entry["release"]
    assert history["source"]["sha256"] == entry["full_acceptance"]["evidence_sha256"]
    assert len(payload["rows"]) == 11
    rows = {row["id"]: row for row in payload["rows"]}
    assert all(
        row["observation"]["relative_cost_per_token"] is None for row in rows.values()
    )
    assert [row["id"] for row in payload["context"]] == [
        row["id"] for row in baseline["profiles"][5:]
    ]
    context = page.locator("#context-tenant-supplement")
    expect(context.locator("[data-independent-c8]")).to_be_visible()
    expect(page.locator("[data-original-ft-status]")).to_be_visible()
    cells = table_rows(context.locator(".supplement-plot table"))
    assert len(cells) == 6
    for phase, profile, actual in zip(
        C8_PHASES, supplement["profiles"], cells[-2:], strict=True
    ):
        assert profile["id"] == phase
        row = rows[phase]
        assert all(row["observation"][k] == v for k, v in profile["arm"].items())
        assert row["workloads"]["B1"]["kind"] == "continuous-synthetic"
        assert "C8" in actual[0] and "C8" in actual[1] and "C8" in actual[2]
        assert actual[3:] == [
            f"{arm[field]:.2f}"
            for field in ("output_tokens_per_second", "mean_ttft_ms", "mean_tpot_ms")
            for arm in (row["baselineObservation"], profile["arm"])
        ]

    cost_rows = table_rows(
        page.locator("[data-b0-rental-observations][data-b1-rental-observations]")
    )
    assert len(cost_rows) == 4
    arms = (("B0", rental["workloads"]), ("B1", history["cost"]))
    for i, key in enumerate(("mmlu", "real-context-multi-tenant-formal")):
        for j, (role, values) in enumerate(arms):
            measurement = values[key]
            actual = cost_rows[2 * i + j]
            assert actual[1:4] == [
                role,
                f"{measurement[cost_key]:.3f}",
                f"{measurement['utilization']['mean_percent']:.2f}%",
            ]
    expected_bars = [f"{values['mmlu'][cost_key]:.2f}" for _, values in arms]
    chart = page.locator('[data-metric="estimated_cny_per_million_output_tokens"]')
    assert (
        chart.locator('[data-profile="mmlu"] .bar-value').all_inner_texts()
        == expected_bars
    )
    assert not chart.locator(".metric-change").count()

    page.locator('[data-detail="quality"]').click()
    dialog = page.locator("#comparison-detail-dialog")
    actual_grades = table_rows(dialog.locator("table").nth(1))
    assert len(actual_grades) == 12
    assert set(history["quality"]) == {"hle", "frontier"}
    for key, quality in history["quality"].items():
        row = rows[key]
        assert row["candidateQuality"] == quality
        for is_b1, source in ((False, row["baselineQuality"]), (True, quality)):
            tracks = source["tracks"]
            assert len(tracks) == 2
            expected = {}
            for name, grade in tracks.items():
                expected[name] = [
                    grade["successes"],
                    grade["total"],
                    grade["graded"],
                    grade.get("unresolved", grade.get("judge_unresolved")),
                ]
            expected["total"] = [
                sum(column) for column in zip(*expected.values(), strict=True)
            ]
            seen = set()
            for arm, label, track, correct, graded, unresolved in actual_grades:
                if ("r11" in arm.lower()) != is_b1 or key not in label.lower():
                    continue
                name = track.lower()
                if name in ("合计", "总计", "overall"):
                    name = "total"
                assert [
                    *map(int, correct.split("/")),
                    int(graded),
                    int(unresolved),
                ] == expected[name]
                seen.add(name)
            assert seen == set(expected)
    page.keyboard.press("Escape")
    page.locator('[data-detail="evidence"]').click()
    links = dialog.locator("[data-b1-public-sources] a").evaluate_all(
        "nodes => nodes.map(a=>a.href)"
    )
    acceptance = entry["full_acceptance"]
    assert any(
        link.startswith("https://github.com/DeepLinkNext/DLEngine/")
        and acceptance["pypi_version"] in link
        for link in links
    )
    assert any(
        link.endswith(acceptance["report_url"].split("/blob/")[1]) for link in links
    )
    page.keyboard.press("Escape")


def verify_original_audit(page, evidence, patched):
    """Separate the original metadata finding from the patch's own timing."""
    panel = page.locator("[data-b0-original-ft-summary]")
    button = panel.locator("button")
    expect(panel.locator("[data-original-ft-status]")).to_contain_text("—")
    button.focus()
    page.keyboard.press("Enter")
    dialog = page.locator("dialog[open]")
    original = dialog.locator("[data-b0-030-audit]")
    patch = dialog.locator("[data-b0-030-patched]")
    expect(original).to_be_visible()
    expect(patch).to_be_visible()
    case = evidence["first_full_query_advance"]
    counts = evidence["row_counts"]
    total = sum(counts.values())
    wider = counts["full_query_advance"]
    affected = evidence["retained_output_reachability"]["widened_full_attention_calls"]
    text = original.inner_text()
    assert f"{wider:,} / {total:,}" in text and f"{100 * wider / total:.2f}%" in text
    assert f"{affected:,}" in text
    for key in (
        "selected_position",
        "source_derived_second_step_write_position",
        "expected_selected_prefix_kv_extent",
        "observed_step1_kv_extent",
    ):
        assert str(case[key]) in text
    rows = patched["ranks"]["0"]
    value = f"{float(patched['reference_normalized_lower_percent']):.2f}%"
    assert value not in text and value in patch.inner_text()
    assert f"0 / {rows['selected_prefix_rows']:,}" in patch.inner_text()
    assert dialog.locator(f'a[href="./{DRAFT_AUDIT}"]').count() == 1
    assert dialog.evaluate("d=>d.scrollWidth<=d.clientWidth+1")
    page.keyboard.press("Escape")
    expect(button).to_be_focused()


def verify_audit_checksum(page):
    url = args.base_url.rstrip("/") + "/" + DRAFT_AUDIT
    raw = page.request.get(url).body()
    changed = raw.replace(b"\n", b" ", 1)
    assert changed != raw and json.loads(changed) == json.loads(raw)
    page.route(
        url, lambda route: route.fulfill(content_type="application/json", body=changed)
    )
    try:
        with page.expect_response(url):
            page.goto(
                args.base_url.rstrip("/")
                + "/b0-b1.html?release=r11&b0="
                + OFFICIAL_030
                + "#method-1"
            )
        dialog = page.locator("dialog[open]")
        expect(dialog).to_be_visible()
        expect(dialog.locator("[data-b0-030-audit]")).to_have_count(0)
        expect(dialog.locator("[data-b0-kv-prefix-repair]")).to_be_visible()
        page.keyboard.press("Escape")
        export = read_export_blob(page)
        assert "original_ft_envelope_audit" not in export
        assert "original_ft_envelope_source" not in export
        assert export["original_efficiency_percent"] is None
        assert export["automatic_ft_audit"]["status"] == "ineligible"
    finally:
        page.unroute(url)


def verify_coverage(page, descriptor, catalog, indicators, negative):
    """Check R11 window boundaries, tails, judge failures and digest rejection."""
    base = args.base_url.rstrip("/") + "/"
    url = base + COVERAGE
    raw = page.request.get(url).body()
    assert hashlib.sha256(raw).hexdigest() == descriptor["sha256"]
    report = json.loads(raw)
    fixed = catalog["baseline"]["id"]
    assert report["paired_baseline"] == fixed
    dlg = page.locator("#comparison-detail-dialog")
    for baseline in [fixed, *(b["id"] for b in catalog["comparison_baselines"])]:
        page.goto(base + "b0-b1.html?" + urlencode({"release": "r11", "b0": baseline}))
        indicator = page.locator("[data-b0-four-indicators]")
        expect(indicator).to_have_attribute("data-b0-four-indicators", baseline)
        if baseline == fixed:
            expect(indicator.locator('[data-b0-indicator="4.4"]')).to_contain_text(
                "R10"
            )
            history_table = page.locator("[data-historical-c8]")
            expect(history_table).to_have_count(1)
            if "historical_tails" in report:
                rows = table_rows(history_table.locator("table"))
                for phase, cells in zip(C8_PHASES, rows, strict=True):
                    origin = report["observations"][fixed][phase]
                    assert origin["historical_only"] is True
                    assert cells[5:] == [
                        f"{origin[k + '_p95_ms']:.2f} / {origin[k + '_p99_ms']:.2f}"
                        for k in ("ttft", "tpot")
                    ]
                expect(history_table.locator(f'a[href="./{COVERAGE}"]')).to_have_count(
                    1
                )
            page.locator('[data-detail="compute"]').first.click()
            native = dlg.locator("[data-r11-native]")
            for ft in report["paired_native"].values():
                expect(native).to_contain_text(f"{float(ft['T_seconds']):.3f}")
            page.keyboard.press("Escape")
        else:
            result = read_export_blob(page)
            detail = result["independent_details"]
            assert detail["paired"] is result["paired"] is False
            assert detail["B0"] == report["observations"][baseline]
            assert detail["B1"] == report["observations"]["r11"]
            assert detail["source"] == descriptor
            assert result["original_efficiency_percent"] is None
            assert result["patched_b0_ft"] == indicators["baselines"][baseline]["4.1"]
            if baseline.startswith("candidate-"):
                page.locator('[data-detail="compute"]').first.click()
                expect(dlg.locator("[data-standalone-patch]")).to_be_visible()
                page.keyboard.press("Escape")
            for row in result["rows"]:
                if row["id"] not in ("mmlu", "hle", "frontier", "swe", "terminal"):
                    continue
                for role, field in (
                    ("B0", "baselineObservation"),
                    ("B1", "observation"),
                ):
                    cost = "estimated_cny_per_million_output_tokens"
                    assert abs(row[field][cost] - detail[role][row["id"]][cost]) < 1e-8
        page.locator('[data-detail="quality"]').first.click()
        grades = dlg.locator("[data-score-tracks]")
        expect(grades).to_be_visible()
        tracks = table_rows(grades.locator("table").first)
        assert len(tracks) == 12
        for key in ("hle", "frontier"):
            for role in ("B0", "B1"):
                source = (
                    report["paired_quality"][key][role]
                    if role == "B1" or baseline == fixed
                    else next(
                        r["baselineQuality"]["tracks"]
                        for r in result["rows"]
                        if r["id"] == key
                    )
                )
                for name, g in source.items():
                    assert any(
                        row[2:]
                        == [
                            name,
                            f"{g['successes']}/{g['total']}",
                            str(g["graded"]),
                            str(g.get("unresolved", g.get("judge_unresolved"))),
                        ]
                        for row in tracks
                    )
        grades.locator("summary").click()
        expect(grades.locator("table").last.locator("tbody tr")).to_have_count(8)
        page.keyboard.press("Escape")
        fixed_profiles = ["mmlu", "hle", "frontier", "swe", "terminal"]
        context = [
            "real-context-" + phase
            for phase in (
                "4096-formal",
                "16384-formal",
                "32768-formal",
                "multi-tenant-formal",
            )
        ]
        if baseline != fixed:
            context.extend(C8_PHASES)
        for key, profiles in [("metrics", fixed_profiles), ("supplement", context)]:
            page.locator(f'[data-detail="{key}"]').first.click()
            tails = dlg.locator("[data-latency-tails]")
            expect(tails).to_be_visible()
            actual = table_rows(tails.locator("table").first)
            expected = []
            for profile in profiles:
                for version, role in ((baseline, "B0"), ("r11", "B1 R11")):
                    row = report["observations"][version][profile]
                    pairs = []
                    for metric in ("ttft", "tpot"):
                        values = [
                            row.get(f"{metric}_{pct}_ms") for pct in ("p95", "p99")
                        ]
                        pairs.append(
                            " / ".join(
                                "—" if value is None else f"{value:.2f}"
                                for value in values
                            )
                        )
                    expected.append([role, str(row["requests"]), *pairs])
            assert [r[1:] for r in actual] == expected
            tails.locator("summary").click()
            expect(tails.locator("table").last).to_be_visible()
            page.keyboard.press("Escape")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    if not negative:
        return
    changed = raw.replace(b"\n", b" ", 1)
    assert changed != raw and json.loads(changed) == report
    manifest_url = base + "data/benchmark-source-manifest.json"
    original_manifest = page.request.get(manifest_url).json()

    def reject(data, update_digest):
        # A matching publication digest alone cannot attest to arm or phase identity.
        if update_digest:
            current = json.loads(json.dumps(original_manifest))
            f = next(d for d in current["files"] if d["website_path"] == COVERAGE)
            f.update(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
            page.route(manifest_url, lambda route: route.fulfill(json=current))
        page.route(
            url, lambda route: route.fulfill(content_type="application/json", body=data)
        )
        try:
            with page.expect_response(url):
                page.reload()
            page.locator("#comparison-export").wait_for()
            payload = read_export_blob(page)
            assert "independent_details" not in payload
            assert payload["independent_b1_supplement"]["paired"] is False
            assert payload["original_efficiency_percent"] is None
            assert len(payload["rows"]) == 11
        finally:
            page.unroute(url)
            if update_digest:
                page.unroute(manifest_url)

    reject(changed, False)
    if "historical_tails" in report:
        mutated = json.loads(raw)
        clocks = mutated["historical_tails"]["observations"][fixed]["4096-formal"][
            "clocks"
        ]
        clocks[0][1] = clocks[0][0]
        reject(json.dumps(mutated).encode(), True)
    for field in ("paired_native", "historical_c8"):
        mutated = json.loads(raw)
        if field == "paired_native":
            native = mutated[field]
            native["B0"], native["B1"] = native["B1"], native["B0"]
        else:
            c8 = mutated["observations"][fixed]
            c8["4096-formal"], c8["16384-formal"] = (
                c8["16384-formal"],
                c8["4096-formal"],
            )
        reject(json.dumps(mutated).encode(), True)


def verify_r11_supplement_isolation(page, source, baseline):
    """Switch versions, then keep valid B0 data when only the B1 digest fails."""
    base = args.base_url.rstrip("/") + "/b0-b1.html"
    page.goto(base + "?" + urlencode({"release": "r11", "b0": OFFICIAL_030}))
    panel = page.locator("#context-tenant-supplement [data-independent-c8]")
    expect(panel).to_be_visible()
    page.select_option("#comparison-release-select", "r9")
    expect(panel).to_have_count(0)
    expect(page.locator("[data-b1-rental-observations]")).to_have_count(0)
    other = read_export_blob(page)
    assert (other["candidate"], other["baseline"]) == ("r9", OFFICIAL_030)
    assert "independent_b1_supplement" not in other
    assert "independent_b1_rental" not in other
    page.select_option("#comparison-release-select", "r11")
    expect(panel).to_be_visible()
    reveal_options(page)
    page.select_option("#comparison-baseline-select", "original018-cann8.5.1")
    expect(page.locator("#submission-v2")).to_have_attribute(
        "data-full-acceptance", "r11"
    )
    expect(page.locator("[data-independent-c8]")).to_have_count(1)
    expect(page.locator("#submission-v2 tbody tr")).to_have_count(4)
    expect(page.locator("[data-b1-rental-observations]")).to_have_count(0)
    reveal_options(page)
    page.select_option("#comparison-baseline-select", OFFICIAL_030)
    expect(panel).to_be_visible()

    # Change just one whitespace byte: length, JSON and runtime identity still match.
    url = args.base_url.rstrip("/") + "/" + R11_SUPPLEMENT
    raw = page.request.get(url).body()
    changed = raw.replace(b"\n", b" ", 1)
    assert hashlib.sha256(raw).hexdigest() == source["sha256"]
    assert json.loads(changed) == json.loads(raw)
    assert len(changed) == source["bytes"]
    assert hashlib.sha256(changed).hexdigest() != source["sha256"]
    page.route(
        url, lambda route: route.fulfill(content_type="application/json", body=changed)
    )
    try:
        with page.expect_response(url):
            page.reload()
        page.locator("#comparison-export").wait_for()
        result = read_export_blob(page)
        assert (result["candidate"], result["baseline"]) == ("r11", OFFICIAL_030)
        assert result["paired"] is False
        assert "independent_b1_supplement" not in result
        assert "independent_b1_rental" not in result
        rows = {row["id"]: row for row in result["rows"]}
        assert rows["mmlu"]["observation"]["output_tokens_per_second"] > 0
        for phase in C8_PHASES:
            arm = next(row["arm"] for row in baseline["profiles"] if row["id"] == phase)
            assert (
                rows[phase]["baselineObservation"]["source_seal_sha256"]
                == arm["source_seal_sha256"]
            )
            assert rows[phase].get("observation") is None
        assert not any(row.get("candidateQuality") for row in rows.values())
        expect(page.locator("[data-b1-rental-observations]")).to_have_count(0)
        expect(panel).to_have_count(0)
    finally:
        page.unroute(url)


def verify_stable_default(page, catalog):
    entry = next(
        row for row in catalog["entries"] if row["id"] == catalog["default_release"]
    )
    base = args.base_url.rstrip("/") + "/b0-b1.html"
    page.goto(base)
    if entry.get("full_acceptance"):
        block = page.locator("#submission-v2")
        expect(block).to_have_attribute("data-full-acceptance", entry["id"])
        assert page.locator("#comparison-release-select").input_value() == entry["id"]
        assert (
            page.locator("#comparison-baseline-select").input_value()
            == catalog["baseline"]["id"]
        )
        return
    archive = catalog.get("archived_r10")
    if entry.get("r10_revision") and not entry.get("submission_assessment"):
        stable_version = archive["stable_evidence"]["pypi_version"]
        default = page.locator("#submission-v2").get_by_role(
            "link", name="PyPI " + stable_version, exact=False
        )
        default.wait_for()
        page.goto(base + "?release=r10#submission-v2")
        default.wait_for()
        page.goto(base + "?release=r10")
        revision = entry["r10_revision"]
        assessment = page.locator("[data-r10-revision]")
        assessment.wait_for()
        assert assessment.get_attribute("data-r10-revision") == revision["pypi_version"]
        assert page.locator("[data-r10-stability-windows] tbody tr").count() == 5
        assert page.locator("[data-candidate-report]").count() == 0
        version = revision["previous_version"]
        page.locator(f'a[href="./b0-b1.html?release=r10&revision={version}"]').click()
        entry = archive
    stable = entry.get("stable_evidence")
    if stable is None:
        return
    page.locator("#submission-v2").wait_for()
    assert page.locator("#comparison-release-select").input_value() == entry["id"]
    assert (
        page.locator("#comparison-baseline-select").input_value()
        == catalog["baseline"]["id"]
    )
    response = page.request.get(
        args.base_url.rstrip("/")
        + "/"
        + entry["candidate_submission_assessment"]["path"]
    )
    assert response.ok
    record = response.json()["candidates"][stable["kind"]]
    block = page.locator("#submission-v2")
    assert stable["measured_release"] in block.inner_text()
    assert (
        block.get_by_role(
            "link", name="PyPI " + stable["pypi_version"], exact=False
        ).get_attribute("href")
        == stable["pypi_url"]
    )
    words = ("达成", "未达成") if args.language == "zh" else ("Met", "Not met")
    for index, row in enumerate(
        block.locator("table").first.locator("tbody tr").all(), 1
    ):
        assert row.locator("td").all_text_contents() == [
            words[not record["targets"][f"4.{index}"][gate]["met"]]
            for gate in ("milestone", "final")
        ]
    assert "Terminal-Bench 2.1" in block.inner_text()
    expected = Decimal(record["targets"]["4.1"]["efficiency_lower_percent"]["B1"])
    lower = expected.quantize(Decimal("0.0001"), rounding=ROUND_DOWN)
    assert (
        page.locator(".goal-grid article").first.locator("strong").inner_text()
        == f"≥{lower}%"
    )
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")


def verify_r10_revision_routes(page, catalog, remaining):
    current = next(row for row in catalog["entries"] if row["id"] == "r10")
    version = current.get("r10_revision", {}).get("pypi_version")
    archive = catalog.get("archived_r10")
    if not (version and archive and current.get("submission_assessment")):
        return

    base = args.base_url.rstrip("/") + "/b0-b1.html"
    fixed = catalog["baseline"]["id"]
    alternate = "candidate-0.28.0rc1-source"
    controller = "request-throttling"
    archived_version = archive["stable_evidence"]["pypi_version"]
    root = page.locator("#five-dataset-comparison")
    live_report = root.locator(
        '#submission-v2 a[href="./' + current["submission_assessment"]["path"] + '"]'
    )

    def check(baseline, selected_version, *, control=None):
        page.wait_for_function(
            """([baseline, revision]) => {
                const root = document.getElementById('five-dataset-comparison');
                return root.getAttribute('aria-busy') === 'false' &&
                    root.dataset.baselineId === baseline &&
                    new URL(location.href).searchParams.get('revision') === revision;
            }""",
            arg=[baseline, selected_version],
            timeout=60000,
        )
        if control:
            assert (
                page.locator("#comparison-controlplane-select").input_value() == control
            )

    if remaining is not None:
        for revision in (version, archived_version):
            query = urlencode(
                {
                    "release": "r10",
                    "revision": revision,
                    "b0": fixed,
                    "controlplane": controller,
                }
            )
            selected_url = base + "?" + query
            page.goto(selected_url + "#hle-supplement")
            dialog = root.locator("#comparison-detail-dialog[open]")
            expect(dialog.locator('[data-remaining-run="r10"]')).to_be_visible()
            dialog.locator(".dialog-close").click()
            expect(page).to_have_url(selected_url)
            reveal_options(page)
            page.select_option("#comparison-baseline-select", alternate)
            check(alternate, revision, control=controller)
            expect(dialog).to_have_count(0)
        page.goto(base + "?release=r10&revision=unknown")
        expect(root.locator('.revision-fallback[role="status"]')).to_be_visible()
        check(fixed, version)

    query = urlencode({"release": "r10", "revision": version, "b0": fixed})
    page.goto(base + "?" + query + "#submission-v2")
    check(fixed, version)
    live_report.wait_for()
    verify_section_offset(page, "#submission-v2")
    page.reload()
    check(fixed, version)
    live_report.wait_for()

    reveal_options(page)
    page.select_option("#comparison-baseline-select", alternate)
    check(alternate, version)
    reveal_options(page)
    page.select_option("#comparison-controlplane-select", controller)
    root.locator("[data-r10-revision-link]").click()
    check(alternate, archived_version, control=controller)
    root.locator("[data-r10-revision-link]").click()
    check(alternate, version, control=controller)

    href = root.locator("[data-outline-scope] a").get_attribute("href")
    assert parse_qs(urlparse(href).query) == {
        "release": ["r10"],
        "b0": [fixed],
        "revision": [version],
    }
    root.locator("[data-outline-scope] a").click()
    check(fixed, version)
    live_report.wait_for()


def verify_legacy_links(page, catalog):
    base = args.base_url.rstrip("/") + "/b0-b1.html"
    page.goto(base + "?release=unknown&b0=unknown&controlplane=unknown")
    for choice in ("release", "baseline", "controller"):
        page.locator(f".{choice}-fallback").wait_for()
    assert parse_qs(urlparse(page.url).query) == {
        "release": [catalog["default_release"]],
        "b0": [catalog["baseline"]["id"]],
    }
    for alias, target in (
        ("submission-v2", "#submission-v2"),
        ("acceptance-stages", "#submission-v2"),
        ("method-4", "[data-rental-cost][open]"),
        ("metric-4", "[data-rental-cost][open]"),
    ):
        page.goto(base + "?release=" + catalog["default_release"] + "#" + alias)
        verify_section_offset(page, target)


def verify_section_offset(page, target):
    page.locator(target).wait_for()
    page.wait_for_function(
        """selector => {
            const element = document.querySelector(selector);
            const nav = document.querySelector('.site-nav');
            const top = element?.getBoundingClientRect().top;
            return top >= nav.getBoundingClientRect().bottom - 1 && top < innerHeight;
        }""",
        arg=target,
    )


checked_matrix = []
expected_matrix = set()
args.output.mkdir(parents=True, exist_ok=True)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True, executable_path=os.environ.get("VLLMHUST_BROWSER_EXECUTABLE")
    )
    for width, scheme in (
        (1366, "light"),
        (1366, "dark"),
        (390, "light"),
        (390, "dark"),
    ):
        page = browser.new_page(
            viewport={"width": width, "height": 900}, color_scheme=scheme
        )
        page.add_init_script(
            f"localStorage.setItem('vllm-hust_lang','{args.language}')"
        )
        observe_exports(page)
        page.goto(args.base_url.rstrip("/") + "/b0-b1.html?release=r8")
        page.wait_for_selector(".comparison-options", timeout=60000)
        reveal_options(page)
        page.wait_for_selector("#comparison-baseline-select", timeout=60000)

        def read_descriptor(descriptor):
            response = page.request.get(
                args.base_url.rstrip("/") + "/" + descriptor["path"]
            )
            raw = response.body()
            assert response.ok and len(raw) == descriptor["bytes"]
            assert hashlib.sha256(raw).hexdigest() == descriptor["sha256"]
            return json.loads(raw)

        catalog = page.request.get(
            args.base_url.rstrip("/") + "/data/engine-release-history-v1.json"
        ).json()
        fixed_model = read_descriptor(catalog["baseline"]["observations"])["model"]
        sr = page.request.get(
            args.base_url.rstrip("/") + "/data/sr-development-results-v1.json"
        ).json()
        controller_results = page.request.get(
            args.base_url.rstrip("/") + "/data/controller-product-results-v1.json"
        ).json()
        controller_releases = {entry["id"] for entry in controller_results["releases"]}
        publication = page.request.get(
            args.base_url.rstrip("/") + "/data/benchmark-source-manifest.json"
        ).json()
        commit = publication["commit"]
        audit_descriptor = next(
            row for row in publication["files"] if row["website_path"] == DRAFT_AUDIT
        )
        original_audit = read_descriptor({**audit_descriptor, "path": DRAFT_AUDIT})
        recheck_descriptor = next(
            (f for f in publication["files"] if f["website_path"] == HLE_RECHECK), None
        )
        recheck_report = (
            read_descriptor({**recheck_descriptor, "path": HLE_RECHECK})
            if recheck_descriptor
            else None
        )
        if recheck_report is not None:
            assert set(recheck_report["baselines"]) == set(HLE_BASELINES)
        recheck_verified = set()
        cap, blind = read_diagnostics(page.request, args.base_url, publication)
        hle_supplement = read_hle_supplement(
            page.request, args.base_url, publication, recheck_report, blind
        )
        remaining = read_hle_remaining(
            page.request, args.base_url, publication, hle_supplement
        )
        supplement_verified = set()
        if cap is not None:
            assert (
                recheck_report
                and cap["decisions_sha256"] == recheck_report["decisions_sha256"]
            )
            assert set(cap["runs"]) == {*HLE_BASELINES, "r4B0", "r4B1"}
        cap_verified = set()
        coverage_descriptor = next(
            (f for f in publication["files"] if f["website_path"] == COVERAGE), None
        )
        r11_descriptor = next(
            (
                row
                for row in publication["files"]
                if row["website_path"] == R11_SUPPLEMENT
            ),
            None,
        )
        r11_supplement = (
            read_descriptor({**r11_descriptor, "path": R11_SUPPLEMENT})
            if r11_descriptor
            else None
        )
        rental_path = "data/b0-independent-rental-observations-v1.json"
        rental_descriptor = next(
            (row for row in publication["files"] if row["website_path"] == rental_path),
            None,
        )
        rental = (
            read_descriptor({**rental_descriptor, "path": rental_path})
            if rental_descriptor
            else None
        )
        indicators_path = "data/b0-four-indicators-20261125-v1/report.json"
        indicators_descriptor = next(
            (
                row
                for row in publication["files"]
                if row["website_path"] == indicators_path
            ),
            None,
        )
        indicators = (
            read_descriptor({**indicators_descriptor, "path": indicators_path})
            if indicators_descriptor
            else None
        )
        repair_source = next(
            (
                file
                for file in publication["files"]
                if file["website_path"] == "data/b0-mtp-kv-prefix-repair-v1/report.json"
            ),
            None,
        )
        repair_versions = {}
        if repair_source:
            repair_report = read_descriptor(
                {**repair_source, "path": repair_source["website_path"]}
            )
            assert repair_report["scope"] == "patched-variants-only"
            repair_versions = repair_report["versions"]
            assert set(repair_versions) == {"0.23.0", "0.30.0"}
        ft_source = next(
            (
                file
                for file in publication["files"]
                if file["website_path"]
                == "data/r10-stable-patched-b0-ft-20261123-v1/report.json"
            ),
            None,
        )
        formal_ft = (
            read_descriptor({**ft_source, "path": ft_source["website_path"]})
            if ft_source
            else None
        )
        if formal_ft:
            assert set(formal_ft["pairs"]) == {"0.23.0", "0.30.0"}
            assert all(
                pair["B1_native_seal_sha256"] == formal_ft["B1"]["native_seal_sha256"]
                for pair in formal_ft["pairs"].values()
            )
        source = next(
            file
            for file in publication["files"]
            if file["website_path"] == "data/b0-archived-card-provenance-v1.json"
        )
        archived_card_mappings = {
            (record["baseline_id"], record["profile_id"]): record
            for record in read_descriptor({**source, "path": source["website_path"]})[
                "records"
            ]
        }
        release_entries = {entry["id"]: entry for entry in catalog["entries"]}
        r10_archive = catalog.get("archived_r10")
        report_entry = r10_archive or release_entries["r10"]
        report_query = "?release=r10"
        if r10_archive:
            report_query += (
                "&revision=" + r10_archive["stable_evidence"]["pypi_version"]
            )
        expected_baselines = {catalog["baseline"]["id"]} | {
            item["id"] for item in catalog.get("comparison_baselines", [])
        }
        expected_releases = set(catalog["order"] + catalog["attempt_order"]) | {
            item["id"] for item in sr["entries"]
        }
        controller_selector = "#comparison-controlplane-select"
        controller_options = page.locator(controller_selector + " option").evaluate_all(
            "(rows)=>rows.map(row=>row.value)"
        )
        assert set(controller_options) == {"", "request-throttling"}
        expected_matrix.update(
            (width, scheme, baseline, release, control)
            for baseline in expected_baselines
            for release in expected_releases
            for control in controller_options
        )

        def record_matrix(baseline, release):
            has_cap = cap is not None and baseline in HLE_BASELINES
            assert page.locator('[data-detail="hle-cap"]').count() == int(has_cap)
            if remaining is not None and release in remaining["pairs"]:
                expect(page.locator('[data-detail="hle-supplement"]')).to_be_visible()
            if release == "r11":
                verify_hle_supplement_dialog(page, hle_supplement, commit, remaining)
                if hle_supplement is not None:
                    supplement_verified.add(baseline)
            controller = page.locator("#controller-comparison")
            for control in controller_options:
                reveal_options(page)
                page.select_option(controller_selector, control)
                query = parse_qs(urlparse(page.url).query)
                assert query.get("controlplane", []) == ([control] if control else [])
                assert controller.count() == int(bool(control))
                assert (
                    page.locator("#comparison-release-select").input_value() == release
                )
                assert (
                    page.locator("#comparison-baseline-select").input_value()
                    == baseline
                )
                if control and release in controller_releases:
                    assert controller.get_attribute("data-engine-release") == release
                elif control:
                    assert controller.get_attribute("data-engine-release") is None
                checked_matrix.append([width, scheme, baseline, release, control])
            reveal_options(page)
            page.select_option(controller_selector, "")

        independent_baselines = {
            item["id"]: read_descriptor(item["observations"])
            for item in catalog.get("comparison_baselines", [])
            if item.get("observations")
        }
        context_workloads = catalog.get("context_workloads", {})
        context_inputs = {
            item["id"]: item["context_input_sha256"]
            for item in catalog.get("comparison_baselines", [])
            if "context_input_sha256" in item
        }
        release_context_inputs = {
            item["id"]: item["context_tenant_supplement"]["protocol"]["input_sha256"]
            for item in catalog["entries"]
            if item.get("context_tenant_supplement")
        }
        if r11_descriptor:
            release_context_inputs["r11"] = release_entries["r11"]["full_acceptance"][
                "context_input_sha256"
            ]
        expected_models = {}
        for entry in catalog["entries"]:
            integration = entry.get("model_integration")
            expected_models[entry["id"]] = (
                read_descriptor(integration["summary"])["candidate"]["model"]
                if integration and not entry["measurements"]
                else entry.get("model") or fixed_model
            )
        baselines = page.locator("#comparison-baseline-select option").evaluate_all(
            "(rows)=>rows.map(row=>row.value)"
        )
        releases = page.locator("#comparison-release-select option").evaluate_all(
            "(rows)=>rows.map(row=>row.value)"
        )
        assert set(baselines) == expected_baselines and len(baselines) == len(
            expected_baselines
        )
        assert set(releases) == expected_releases and len(releases) == len(
            expected_releases
        )
        for baseline in baselines:
            reveal_options(page)
            page.select_option("#comparison-baseline-select", baseline)
            if indicators:
                indicator = page.locator(f'[data-b0-four-indicators="{baseline}"]')
                indicator.wait_for(state="visible")
                if baseline == OFFICIAL_030:
                    verify_original_audit(
                        page, original_audit, repair_versions["0.30.0"]
                    )
                else:
                    expect(page.locator("[data-b0-original-ft-summary]")).to_have_count(
                        0
                    )
                ids = indicator.locator("[data-b0-indicator]").evaluate_all(
                    "(cards)=>cards.map(card=>card.dataset.b0Indicator)"
                )
                assert ids == ["4.1", "4.2", "4.3", "4.4"]
                assert "—" not in "".join(
                    indicator.locator("strong").all_text_contents()
                )
                record = indicators["baselines"][baseline]
                efficiency = indicator.locator(
                    '[data-b0-indicator="4.1"] strong'
                ).inner_text()
                assert (
                    abs(
                        float(efficiency.rstrip("%"))
                        - float(record["4.1"]["efficiency_lower_percent"])
                    )
                    <= 0.011
                )
                for metric in ids:
                    source_url = indicator.locator(
                        f'[data-b0-indicator="{metric}"] a'
                    ).get_attribute("href")
                    assert source_url == "./" + record[metric]["source"]["path"]
                indicator.locator("summary").click()
                assert [
                    table.locator("tbody tr").count()
                    for table in indicator.locator("table").all()
                ] == [5, 4, 5, 2]
                indicator.locator("summary").click()
                if baseline != catalog["baseline"]["id"]:
                    assert not page.locator(
                        '[data-comparison="selected-b0"] .goal-grid'
                    ).is_visible()
            if baseline == "original018-cann8.5.1":
                for release in (item for item in releases if item.startswith("sr")):
                    page.select_option("#comparison-release-select", release)
                    page.wait_for_function(
                        '(id)=>document.querySelector("#five-dataset-comparison").dataset.release===id',
                        arg=release,
                    )
                    assert page.locator('[data-comparison="selected-b0"]').count() == 1
                    assert page.locator(".metric-change").count() == 0
                    assert page.locator("[data-baseline-observation]").count() > 0
                    record_matrix(baseline, release)
                for release in (item for item in releases if not item.startswith("sr")):
                    page.select_option("#comparison-release-select", release)
                    page.wait_for_function(
                        '(id)=>document.querySelector("#five-dataset-comparison").dataset.release===id',
                        arg=release,
                    )
                    assert (
                        page.locator("#comparison-baseline-select").input_value()
                        == baseline
                    )
                    assert (
                        page.locator("#comparison-release-select").input_value()
                        == release
                    )
                    source = context_workloads.get(release_context_inputs.get(release))
                    if source:
                        supplement = page.locator("#context-tenant-supplement")
                        assert all(
                            name in supplement.inner_text()
                            for name in source["datasets"]
                        )
                    if release == "r10":
                        if r10_archive:
                            assert page.locator("[data-candidate-report]").count() == 0
                        else:
                            verify_candidate_reports(page, report_entry, commit)
                    if release == "r7":
                        supplement = page.locator("#context-tenant-supplement")
                        for source in release_entries[release]["measurements"]:
                            assert (
                                supplement.get_by_text(
                                    source["label"], exact=True
                                ).count()
                                > 0
                            )
                    record_matrix(baseline, release)
                continue
            for release in releases:
                page.select_option("#comparison-release-select", release)
                page.wait_for_function(
                    '(id)=>document.querySelector("#five-dataset-comparison").dataset.release===id',
                    arg=release,
                )
                assert (
                    page.locator("#comparison-baseline-select").input_value()
                    == baseline
                )
                assert page.locator(".metric-chart").count() == 4
                assert page.locator("#context-tenant-supplement").count() == 1
                scope = page.locator("[data-outline-scope]")
                assert "0.18" in scope.inner_text()
                if release in release_entries:
                    formal = parse_qs(
                        urlparse(scope.locator("a").get_attribute("href")).query
                    )
                    expected = {
                        "release": [release],
                        "b0": [catalog["baseline"]["id"]],
                    }
                    revision = release_entries[release].get("r10_revision", {})
                    if release == "r10" and revision.get("pypi_version"):
                        expected["revision"] = [revision["pypi_version"]]
                    assert formal == expected
                assert (
                    page.locator(
                        '[data-comparison="selected-b0"] .goal-grid .result-card strong'
                    ).all_text_contents()
                    == ["—"] * 4
                )
                if release == "r9" and baseline in independent_baselines:
                    rental_record = (
                        rental["baselines"].get(baseline) if rental else None
                    )
                    rental_table = page.locator("[data-b0-rental-observations]")
                    assert rental_table.count() == bool(rental_record)
                    if rental_record:
                        values = list(rental_record["workloads"].values())
                        rows = rental_table.locator("tbody tr")
                        assert rows.count() == len(values)
                        for row, measurement in zip(rows.all(), values, strict=True):
                            cells = row.locator("th, td").all_inner_texts()
                            cost = measurement[
                                "estimated_cny_per_million_successful_output_tokens"
                            ]
                            utilization = measurement["utilization"]
                            assert cells[1:3] == [
                                f"{cost:.2f}",
                                f"{utilization['mean_percent']:.2f}%",
                            ]
                        assert page.locator("#submission-v2").count() == 0
                        assert read_export_blob(page)["independent_b0_rental"] == {
                            "source": rental_path,
                            "quote": rental["rental_quote"],
                            "workloads": rental_record["workloads"],
                        }
                    run = next(
                        (
                            r["arm"]
                            for r in independent_baselines[baseline]["profiles"]
                            if r["id"] == "mmlu"
                        ),
                        None,
                    )
                    missing = [
                        name
                        for name, field in (
                            ("TTFT", "mean_ttft_ms"),
                            ("TPOT", "mean_tpot_ms"),
                        )
                        if run and run[field] is None
                    ]
                    mmlu = page.locator('.dataset-coverage [data-dataset="mmlu"]')
                    if missing:
                        assert " / ".join(missing) in mmlu.inner_text()
                    else:
                        assert mmlu.locator("small").count() == 0
                    for field, divisor in (("mean_ttft_ms", 1000), ("mean_tpot_ms", 1)):
                        value = run[field]
                        chart_value = page.locator(
                            f'[data-metric="{field}"] [data-profile="mmlu"] .bar-line'
                        ).first.locator(".bar-value")
                        assert chart_value.inner_text() == (
                            "—" if value is None else f"{value / divisor:.2f}"
                        )
                    tenant_profile = next(
                        r
                        for r in independent_baselines[baseline]["profiles"]
                        if r["id"] == "real-context-multi-tenant-formal"
                    )
                    utilization = tenant_profile.get("utilization")
                    panel = page.locator("[data-b0-c24-utilization]")
                    if utilization:
                        assert panel.count() == 1
                        actual = [
                            row.locator("th, td").all_inner_texts()
                            for row in panel.locator("tbody tr").all()
                        ]
                        expected = [
                            [
                                f"{'卡' if args.language == 'zh' else 'Card'} {card}",
                                f"{value:.2f}%",
                            ]
                            for card, value in sorted(
                                utilization["per_card_percent"].items(),
                                key=lambda entry: int(entry[0]),
                            )
                        ]
                        expected.append(
                            [
                                "双卡均值"
                                if args.language == "zh"
                                else "Two-card mean",
                                f"{utilization['mean_percent']:.2f}%",
                            ]
                        )
                        assert actual == expected, (actual, expected)
                        assert (
                            page.locator(".goal-grid .result-card")
                            .nth(3)
                            .locator("a[href='#selected-c24-utilization']")
                            .count()
                            == 1
                        )
                    else:
                        assert panel.count() == 0
                if (
                    release == "r10"
                    and r10_archive
                    and formal_ft
                    and baseline.removeprefix("official-") in formal_ft["pairs"]
                ):
                    archive = page.locator("[data-b0-ft-archive] a")
                    assert parse_qs(urlparse(archive.get_attribute("href")).query) == {
                        "release": ["r10"],
                        "revision": [r10_archive["stable_evidence"]["pypi_version"]],
                        "b0": [baseline],
                    }
                expected_context_workloads = {}
                for arm, digest in (
                    ("B0", context_inputs.get(baseline)),
                    ("B1", release_context_inputs.get(release)),
                ):
                    if digest in context_workloads:
                        expected_context_workloads[arm] = {
                            "input_sha256": digest,
                            **context_workloads[digest],
                        }
                if expected_context_workloads:
                    label = page.locator(
                        "#context-tenant-supplement [data-context-workloads]"
                    )
                    assert label.count() == 1
                    for role, source in expected_context_workloads.items():
                        assert role + ":" in label.inner_text()
                        assert all(
                            name in label.inner_text() for name in source["datasets"]
                        )
                assert all(
                    value
                    not in (
                        "Measured value",
                        "原值",
                        "分别实测",
                        "Separate measurements",
                    )
                    for value in page.locator(
                        '[data-metric="relative_cost_per_token"] .chart-row-heading>span'
                    ).all_text_contents()
                )
                check_candidate = release in ("r6", "r7", "r9", "r10")
                check_r11 = (
                    r11_descriptor is not None
                    and release == "r11"
                    and baseline == OFFICIAL_030
                )
                check_baseline = (
                    release in ("r8", "r10") and baseline in independent_baselines
                ) or check_r11
                payload = None
                if check_candidate or check_baseline:
                    if (
                        check_baseline
                        and baseline
                        in (
                            "official-0.23.0",
                            "official-0.30.0",
                            "candidate-0.28.0rc1-source",
                        )
                        and release in ("r10", "r11")
                    ):
                        payload = download_selection(page)
                    else:
                        payload = read_export_blob(page)
                    assert (payload["baseline"], payload["candidate"]) == (
                        baseline,
                        release,
                    )
                    if baseline == OFFICIAL_030:
                        assert payload["original_ft_envelope_audit"] == original_audit
                        assert (
                            payload["original_ft_envelope_source"] == audit_descriptor
                        )
                        assert payload["original_efficiency_percent"] is None
                        assert payload["original_necessary_work_certified"] is False
                        assert (
                            payload["patched_b0_ft"]
                            == indicators["baselines"][baseline]["4.1"]
                        )
                    else:
                        assert "original_ft_envelope_audit" not in payload
                        assert "original_ft_envelope_source" not in payload
                    published_pair = (
                        formal_ft["pairs"].get(baseline.removeprefix("official-"))
                        if formal_ft
                        and release_entries.get(release, {}).get("release")
                        == formal_ft["B1"]["release"]
                        else None
                    )
                    if published_pair:
                        assert payload["native_fixed200_ft"] == {
                            **published_pair,
                            "B1": formal_ft["B1"],
                            "protocol": formal_ft["protocol"],
                            "report": f"https://github.com/vLLM-HUST/vllm-hust-benchmark/blob/{commit}/"
                            "reports/r10-stable-patched-b0-ft-20261123-v1/README.md",
                        }
                    else:
                        assert "native_fixed200_ft" not in payload
                if payload and expected_context_workloads:
                    assert {
                        role: source
                        for role, source in payload["context_workloads"].items()
                        if source
                    } == expected_context_workloads
                if check_r11:
                    verify_r11_supplement(
                        page,
                        payload,
                        r11_supplement,
                        independent_baselines[baseline],
                        rental["baselines"][baseline],
                        indicators["baselines"][baseline]["4.1"],
                        release_entries[release],
                    )
                if check_candidate:
                    assert (
                        expected_models[release]
                        in page.locator("#comparison-lead").inner_text()
                    )
                    assert (
                        payload["baseline"] == baseline
                        and payload["candidate"] == release
                    )
                    assert all(
                        row["model"] == expected_models[release]
                        for row in payload["rows"]
                    )
                    if release == "r7":
                        by_id = {row["id"]: row for row in payload["context"]}
                        for profile in ("4096", "16384"):
                            assert (
                                by_id[profile]["workloads"]["B1"]["kind"]
                                == "continuous-synthetic"
                            )
                    if release == "r9":
                        supplement = release_entries[release][
                            "context_tenant_supplement"
                        ]
                        by_id = {row["id"]: row for row in payload["context"]}
                        for phase in supplement["comparisons"]:
                            row = by_id["real-context-" + phase["phase"]]
                            assert (
                                row["observation"]["source_seal_sha256"]
                                == supplement["arm_seals"]["B1"]
                            )
                            assert (
                                row["observation"]["physical_cards"]
                                == phase["B1"]["physical_cards"]
                            )
                            assert row["workloads"]["B1"] == {
                                "kind": "fixed-data-context",
                                "source": expected_context_workloads["B1"],
                            }
                        assert (
                            by_id["4096-formal"]["workloads"]["B1"]["kind"]
                            == "continuous-synthetic"
                        )
                    if release == "r10":
                        assert (
                            payload["configuration"]["B1"]["release"]
                            == release_entries[release]["release"]
                        )
                        assert (
                            payload["configuration"]["B1"]["settings"]
                            == release_entries[release]["settings"]
                        )
                        if r10_archive:
                            assert "candidate_reports" not in payload
                        else:
                            assert {
                                item["kind"] for item in payload["candidate_reports"]
                            } == {"native-rms", "contiguous-restore"}
                    if release == "r6":
                        report = page.request.get(
                            args.base_url.rstrip("/")
                            + "/data/five-datasets-r6-20261114/summary-public-v3.json"
                        ).json()
                        by_id = {row["id"]: row for row in payload["rows"]}
                        for source in report["datasets"]:
                            arm = by_id[source["id"]]["observation"]
                            assert arm["requests"] == source["arms"]["B1"]["planned"]
                            assert (
                                arm["output_tokens_per_second"]
                                == source["arms"]["B1"]["output_tokens_per_second"]
                            )
                    assert all(
                        row.get("observation", {}).get("relative_cost_per_token")
                        is None
                        for row in payload["rows"]
                    )
                record_matrix(baseline, release)
                if check_baseline:
                    assert payload["native_timing"] == independent_baselines[
                        baseline
                    ].get("native_timing")
                    assert payload["automatic_ft_audit"] == independent_baselines[
                        baseline
                    ].get("automatic_ft_audit")
                    assert payload["paired"] is False
                    contrasts = context_contrasts(page)
                    if contrasts:
                        assert min(contrasts) >= 4.5
                    for original in independent_baselines[baseline]["profiles"]:
                        matches = [
                            row
                            for row in payload["rows"]
                            if row["id"] == original["id"]
                        ]
                        assert len(matches) == 1
                        assert all(
                            matches[0]["baselineObservation"][key] == value
                            for key, value in original["arm"].items()
                        )
                        if original.get("source_metric"):
                            assert matches[0]["baselineObservation"][
                                "physical_cards"
                            ] == (
                                original["arm"].get("physical_cards")
                                or independent_baselines[baseline]["hardware"][
                                    "physical_devices"
                                ]
                            )
                        archive = archived_card_mappings.get((baseline, original["id"]))
                        if archive:
                            assert (
                                matches[0]["baselineCardMapping"] == archive["source"]
                            )
                            assert (
                                matches[0]["baselineObservation"]["physical_cards"]
                                == archive["physical_cards"]
                            )
                            assert (
                                matches[0]["baselineObservation"]["source_seal_sha256"]
                                == archive["source_seal_sha256"]
                            )
                        assert matches[0]["baselineQuality"] == original.get("quality")
                        assert matches[0]["baselineExecutionScope"] == original.get(
                            "execution_scope"
                        )
                        if original.get("workload_kind") == "continuous-synthetic":
                            assert original["id"] in ("4096-formal", "16384-formal")
                            assert (
                                len(
                                    [
                                        row
                                        for row in payload["context"]
                                        if row["id"] == original["id"]
                                    ]
                                )
                                == 1
                            )
                            assert "C8" in matches[0]["label"]
                            assert (
                                matches[0]["workloads"]["B0"]["kind"]
                                == "continuous-synthetic"
                            )
                if (
                    baseline
                    in (
                        "official-0.23.0",
                        "official-0.30.0",
                        "candidate-0.28.0rc1-source",
                    )
                    and release == "r10"
                ):
                    descriptor = next(
                        item
                        for item in catalog["comparison_baselines"]
                        if item["id"] == baseline
                    )
                    verify_hle_recheck(
                        page, recheck_report, recheck_descriptor, payload, commit
                    )
                    if recheck_report is not None:
                        recheck_verified.add(baseline)
                    if cap is not None:
                        verify_cap_dialog(page, cap, baseline, commit, blind=blind)
                        cap_verified.add(baseline)
                    titles = []
                    for detail in ("configuration", "methods", "evidence"):
                        page.locator(f'[data-detail="{detail}"]').click()
                        dialog = page.locator("dialog[open]")
                        titles.append(dialog.locator("h2").inner_text())
                        if detail == "evidence" and recheck_report:
                            expect(
                                dialog.locator(
                                    f'[data-hle-recheck-sources] a[href="./{HLE_RECHECK}"]'
                                )
                            ).to_be_visible()
                        if detail in ("configuration", "evidence"):
                            assert dialog.locator("table").count() >= 1
                        page.keyboard.press("Escape")
                    assert len(set(titles)) == len(titles)
                    ft_version = baseline.removeprefix("official-")
                    ft_pair = (
                        (formal_ft["pairs"][ft_version], formal_ft["B1"])
                        if published_pair is not None
                        else None
                    )
                    verify_full_baseline_details(
                        page,
                        independent_baselines[baseline],
                        descriptor.get("label_en", descriptor["label"])
                        if args.language == "en"
                        else descriptor["label"],
                        width,
                        scheme,
                        prefix=(
                            "official030-"
                            if baseline == "official-0.30.0"
                            else "candidate028-"
                            if baseline == "candidate-0.28.0rc1-source"
                            else ""
                        ),
                        repair=repair_versions.get(baseline.removeprefix("official-")),
                        commit=commit,
                        ft_pair=ft_pair,
                        recheck=recheck_report["baselines"][baseline]
                        if recheck_report
                        else None,
                    )
                if baseline != "original018-cann8.5.1":
                    assert (
                        page.locator(
                            ".metric-change,[data-fixed-b0-compute],[data-fixed-b0-context]"
                        ).count()
                        == 0
                    )
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
        if recheck_report is not None:
            assert recheck_verified == set(HLE_BASELINES)
        if cap is not None:
            assert cap_verified == set(HLE_BASELINES)
        if hle_supplement is not None:
            assert supplement_verified == expected_baselines
        page.close()
        # Exercise deep links in a fresh download context after the version matrix.
        page = browser.new_page(
            viewport={"width": width, "height": 900}, color_scheme=scheme
        )
        page.add_init_script(
            f"localStorage.setItem('vllm-hust_lang','{args.language}')"
        )
        observe_exports(page)
        verify_development_priority(page, releases, baselines)
        verify_legacy_links(page, catalog)
        if cap is not None:
            page.goto(
                args.base_url.rstrip("/")
                + f"/b0-b1.html?release=r10&b0={OFFICIAL_030}#hle-cap"
            )
            verify_cap_dialog(page, cap, OFFICIAL_030, commit, linked=True, blind=blind)
        if hle_supplement is not None:
            page.goto(
                args.base_url.rstrip("/") + "/b0-b1.html?release=r11#hle-supplement"
            )
            verify_hle_supplement_dialog(
                page, hle_supplement, commit, remaining, linked=True
            )
        verify_stable_default(page, catalog)
        if coverage_descriptor:
            verify_coverage(
                page,
                coverage_descriptor,
                catalog,
                indicators,
                width == 1366 and scheme == "light",
            )
        verify_r10_revision_routes(
            page, catalog, remaining if scheme == "light" else None
        )
        if width == 1366 and scheme == "light":
            if r10_archive:
                base = args.base_url.rstrip("/") + "/b0-b1.html"
                page.goto(base + report_query)
                page.locator("[data-candidate-report]").first.wait_for()
                verify_candidate_reports(page, report_entry, commit)
                if formal_ft:
                    version = next(iter(formal_ft["pairs"]))
                    page.goto(base + report_query + "&b0=official-" + version)
                    page.locator("#comparison-export").wait_for()
                    assert (
                        read_export_blob(page)["native_fixed200_ft"]["B1"]
                        == formal_ft["B1"]
                    )
            verify_candidate_checksum(page, report_query)
            verify_candidate_v2_checksum(page, report_entry, report_query)
            verify_archived_cards_checksum(
                page, next(iter(archived_card_mappings.values()))
            )
            verify_audit_checksum(page)
            if recheck_report is not None:
                verify_hle_rejections(
                    page, publication, recheck_report, independent_baselines
                )
            if cap is not None:
                verify_cap_rejections(
                    page,
                    publication,
                    cap,
                    blind,
                    recheck_report,
                    recheck_descriptor,
                    independent_baselines,
                    hle_supplement,
                    remaining,
                )
            if r11_descriptor:
                verify_r11_supplement_isolation(
                    page, r11_descriptor, independent_baselines[OFFICIAL_030]
                )
        print(
            "PASS",
            width,
            scheme,
            len(baselines),
            "B0 choices,",
            len(releases),
            "B1 choices",
        )
        page.close()
    browser.close()

assert set(map(tuple, checked_matrix)) == expected_matrix
assert len(checked_matrix) == len(expected_matrix)
(args.output / "matrix-verification.json").write_text(
    json.dumps(
        dict(
            status="passed",
            checked_combinations=checked_matrix,
            combinations=len(checked_matrix),
            controllers=controller_options,
            language=args.language,
            themes=["light", "dark"],
            widths=[1366, 390],
            real_downloads_preserved=True,
            hle_recheck_verified=recheck_report is not None,
            hle_recheck_baselines=sorted(recheck_verified),
            hle_cap_baselines=sorted(cap_verified),
            hle_cap_invalid_sources_rejected=CAP_FAULTS if cap is not None else [],
            hle_blind_baselines=sorted(cap_verified) if blind is not None else [],
            hle_blind_invalid_sources_rejected=B0_BLIND_FAULTS
            if blind is not None
            else [],
            hle_remaining_pairs=sorted(remaining["pairs"])
            if remaining is not None
            else [],
            hle_remaining_invalid_sources_rejected=REMAINING_FAULTS
            if remaining is not None
            else [],
            hle_supplement_baselines=sorted(supplement_verified),
            hle_supplement_invalid_sources_rejected=SUPPLEMENT_FAULTS
            if hle_supplement is not None
            else [],
            r11_coverage_verified=coverage_descriptor is not None,
            independent_r11_supplement_verified=r11_descriptor is not None,
            baseline_quality_and_scope_export_verified=True,
            native_and_automatic_audit_export_verified=True,
            original_ft_and_patch_isolation_verified=True,
            quality_and_compute_dialogs_verified=True,
            model_requests=0,
        ),
        indent=2,
    )
    + "\n",
    encoding="utf-8",
)
