"""Verify the focused workflow, stage thresholds and evidence on real data."""

import argparse
import json
import math
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from verify_five_dataset_comparison_browser import latest_official_release

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output/playwright/performance-navigation"
PAGES = ("index.html", "dataset-introductions.html", "b0-b1.html", "serving-plan.html")
LINKS = [
    "./dataset-introductions.html",
    "./b0-b1.html",
    "./serving-plan.html",
    "./bonus.html",
]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url")
    args = parser.parse_args()
    server = None
    if not args.url:
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT))
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
    base = args.url or f"http://127.0.0.1:{server.server_port}"
    OUTPUT.mkdir(parents=True, exist_ok=True)
    receipts = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                args=["--no-sandbox"],
                executable_path=os.environ.get("VLLMHUST_BROWSER_EXECUTABLE"),
            )
            catalog = (
                browser.new_context()
                .request.get(base + "/data/engine-release-history-v1.json")
                .json()
            )
            latest = latest_official_release(catalog)
            for width in (390, 1440):
                for language in ("zh", "en"):
                    for theme in ("light", "dark"):
                        context = browser.new_context(
                            viewport={"width": width, "height": 1000},
                            color_scheme=theme,
                        )
                        context.add_init_script(
                            f"localStorage.setItem('vllm-hust_lang','{language}')"
                        )
                        page = context.new_page()
                        errors = []
                        page.on("pageerror", lambda error: errors.append(str(error)))
                        for name in PAGES:
                            response = page.goto(
                                f"{base}/{name}", wait_until="networkidle"
                            )
                            assert response.status == 200
                            links = page.locator('[data-nav-group="performance"] a')
                            assert (
                                links.evaluate_all(
                                    "ee=>ee.map(e=>e.getAttribute('href'))"
                                )
                                == LINKS
                            ), (
                                name,
                                width,
                                language,
                                theme,
                                links.evaluate_all(
                                    "ee=>ee.map(e=>e.getAttribute('href'))"
                                ),
                            )
                            assert page.locator(".site-nav .nav-group").count() == 4
                            expect(
                                page.locator('.site-nav [data-nav-group="engine"]')
                            ).to_have_count(0)
                            expect(
                                page.locator('.nav-links > a[href="./engine.html"]')
                            ).to_have_count(0)
                            expect(
                                page.locator(
                                    '[data-nav-group="products"] a[href="./engine.html"]'
                                )
                            ).to_have_count(1)
                            expect(
                                page.locator(".site-nav .brand-link")
                            ).to_have_attribute("href", "./index.html")
                            if name != "index.html":
                                current = page.locator(
                                    '.benchmark-tabs [aria-current="page"]'
                                )
                                expect(current).to_have_count(1)
                                expect(current).to_have_attribute("href", "./" + name)
                                expect(current).to_have_class("active")
                                assert (
                                    current.evaluate(
                                        "e=>getComputedStyle(e).backgroundColor"
                                    )
                                    == "rgb(125, 211, 252)"
                                )
                                assert (
                                    current.evaluate("e=>getComputedStyle(e).color")
                                    == "rgb(4, 17, 29)"
                                )
                                expect(
                                    page.locator(".benchmark-tabs a").nth(2)
                                ).to_contain_text("3.")
                            assert (
                                page.locator(
                                    '.site-nav a[href="./plugins.html"]'
                                ).count()
                                == 1
                            )
                            top = page.locator(
                                ".nav-links > a, .nav-links > details > summary"
                            )
                            assert top.all_text_contents() == (
                                [
                                    "产品",
                                    "MOD 目录",
                                    "性能数据",
                                    "社区",
                                    "资源",
                                ]
                                if language == "zh"
                                else [
                                    "Products",
                                    "MOD catalog",
                                    "Performance data",
                                    "Community",
                                    "Resources",
                                ]
                            )
                            menu = page.locator(".site-nav .nav-links a")
                            footer = page.locator(".site-directory-links a")
                            urls = menu.evaluate_all("links => links.map(a => a.href)")
                            assert len(urls) == len(set(urls))
                            assert sorted(urls) == sorted(
                                footer.evaluate_all("links => links.map(a => a.href)")
                            )
                            expect(
                                page.locator('.nav-links a[href="./archive.html"]')
                            ).to_have_count(1)
                            if width == 390:
                                page.locator("#navToggle").click()
                                direct = page.locator(".nav-links > a")
                                expect(direct).to_have_count(1)
                                expect(direct).to_have_attribute(
                                    "href", "./plugins.html"
                                )
                            for group in page.locator(".site-nav .nav-group").all():
                                if group.get_attribute("open") is not None:
                                    group.locator("summary").click()
                                group.locator("summary").click()
                                assert group.locator("a").first.is_visible()
                                expect(
                                    page.locator(".site-nav .nav-group[open]")
                                ).to_have_count(1)
                            page.keyboard.press("Escape")
                            if width == 390:
                                expect(page.locator("#navToggle")).to_have_attribute(
                                    "aria-expanded", "false"
                                )
                            else:
                                expect(
                                    page.locator(".site-nav .nav-group[open]")
                                ).to_have_count(0)
                            if name == "index.html":
                                expect(page.locator("#home-title")).to_have_text(
                                    "vLLM-HUST"
                                )
                                expect(page.locator("#focus-title")).to_have_count(0)
                                expect(page.locator("#products")).to_have_count(1)
                                expect(
                                    page.locator("#home-data-cta")
                                ).to_have_attribute(
                                    "href", "./dataset-introductions.html"
                                )
                                assert page.evaluate("scrollY") == 0
                            elif name == "dataset-introductions.html":
                                expect(page.locator("#standard-rows tr")).to_have_count(
                                    5, timeout=30000
                                )
                                assert page.locator("#ordinary").is_hidden()
                                assert page.locator("#all-sources").is_hidden()
                            elif name == "b0-b1.html":
                                expect(
                                    page.locator("#five-dataset-comparison")
                                ).to_have_attribute(
                                    "data-release",
                                    latest,
                                    timeout=30000,
                                )
                                expect(page.locator("#comparison")).to_have_count(0)
                                expect(
                                    page.locator(
                                        '#release-history-link[href="./report-history.html"]'
                                    )
                                ).to_be_visible()
                                page.goto(
                                    f"{base}/b0-b1-legacy.html",
                                    wait_until="networkidle",
                                )
                                page.wait_for_selector(
                                    '#comparison[data-loaded="V1.03"]'
                                )
                                overview = page.locator(".comparison-overview")
                                assert page.locator(".comparison-group").count() == 4
                                assert page.locator(".comparison-row").count() == 10
                                assert (
                                    page.locator(".comparison-method[open]").count()
                                    == 0
                                )
                                assert (
                                    overview.bounding_box()["y"]
                                    < page.locator(
                                        ".comparison-methods"
                                    ).bounding_box()["y"]
                                )
                                current = overview.inner_text()
                                for threshold in ("50%", "90%"):
                                    assert (
                                        threshold
                                        in page.locator(
                                            "#acceptance-stages"
                                        ).text_content()
                                    )
                                assert not page.locator(
                                    "#current-qualified-compute"
                                ).first.is_visible()
                                joint = page.evaluate(
                                    "async () => (await (await fetch('./data/midterm-v103.json')).json()).full_answer_joint"
                                )
                                paired = page.evaluate(
                                    "async () => (await (await fetch('./data/m01-qualified-pair-20261103.json')).json())"
                                )
                                assert (
                                    paired["evidence_qualified"]
                                    and paired["current_milestone_met"]
                                )
                                compute_values = [
                                    f"{(math.ceil if i else math.floor)(float(value) * 10000) / 10000:.4f}"
                                    for arm in paired["arms"]
                                    for i, value in enumerate(
                                        arm["aggregate"]["C_interval"]
                                    )
                                ] + [
                                    f"{math.floor(float(arm['aggregate']['eta_percent_lower']) * 10000) / 10000:.4f}%"
                                    for arm in paired["arms"]
                                ]
                                for value in (
                                    *compute_values,
                                    "153 / 73",
                                    "408 / 183",
                                    "8192",
                                    *[f"{arm['correct']}/200" for arm in joint["arms"]],
                                    *[
                                        f"{arm['output_tokens_per_second']:.4f}"
                                        for arm in joint["arms"]
                                    ],
                                    *[
                                        f"{arm['cost']['cny_per_million_output_tokens']:.4f}"
                                        for arm in joint["arms"]
                                    ],
                                ):
                                    assert value in current, value
                                for withdrawn in ("54.0301%", "99.9397%", "7.1085"):
                                    assert withdrawn not in current
                                assert (
                                    "修订中" if language == "zh" else "under revision"
                                ) not in current
                                for label in (
                                    (
                                        "验收未通过",
                                        "吞吐与时延达标",
                                        "租赁成本估算与利用率达标",
                                    )
                                    if language == "zh"
                                    else (
                                        "acceptance failed",
                                        "Throughput and latency targets met",
                                        "Rental-cost estimate and utilization targets met",
                                    )
                                ):
                                    assert label in current
                                assert (
                                    "公开月租" if language == "zh" else "public CTYun"
                                ) in page.locator("#metric-4").inner_text()
                                assert (
                                    "4GiB/rank" if language == "zh" else "4 GiB/rank"
                                ) in current
                                assert (
                                    "五任务" if language == "zh" else "Five-task"
                                ) in current
                                # Every metric exposes both measurements, verdict and gaps
                                # without opening details or horizontal scrolling on mobile.
                                for row in page.locator(".comparison-row").all():
                                    assert row.locator("dt").all_text_contents()[
                                        :2
                                    ] == ["B0", "B1"]
                                    assert row.locator("dd").count() == 4
                                    for value in row.locator("dd").all():
                                        assert (
                                            value.is_visible()
                                            and value.inner_text().strip()
                                        )
                                        box = value.bounding_box()
                                        assert (
                                            box["x"] >= 0
                                            and box["x"] + box["width"] <= width + 1
                                        )
                                evidence = page.locator(".focus-source a").evaluate_all(
                                    "ee=>ee.map(e=>e.href)"
                                )
                                assert all(
                                    "/blob/" in href or "/tree/" in href
                                    for href in evidence
                                )
                                # In-page evidence links open the matching native disclosure.
                                page.locator(
                                    "#metric-1 .comparison-detail-link"
                                ).click()
                                assert (
                                    page.locator("#method-1").get_attribute("open")
                                    is not None
                                )
                                method = page.locator("#method-1 > summary")
                                method.focus()
                                page.keyboard.press("Enter")
                                expect(page.locator("#method-1")).not_to_have_attribute(
                                    "open", ""
                                )
                                page.keyboard.press("Enter")
                                expect(page.locator("#method-1")).to_have_attribute(
                                    "open", ""
                                )
                                assert (
                                    "recompute_m01_qualified_pair.py --check"
                                    in page.locator("#method-1").inner_text()
                                )
                                for arm in paired["arms"]:
                                    for repetition in arm["repetitions"]:
                                        assert (
                                            repetition["T_seconds"]
                                            in page.locator("#method-1").inner_text()
                                        )
                                        assert (
                                            repetition["Tref_lower_seconds"]
                                            in page.locator("#method-1").inner_text()
                                        )
                                assert (
                                    "finish(v)"
                                    in page.locator("#method-1").inner_text()
                                )
                                page.locator(
                                    "#metric-2 .comparison-detail-link"
                                ).click()
                                c16 = page.locator("#method-2").inner_text()
                                for value in (
                                    "247.2656",
                                    "885.9611",
                                    "258.3035%",
                                    "1685.4442",
                                    "365.0111",
                                    "78.3433%",
                                    "71.2462",
                                    "17.9418",
                                    "74.8172%",
                                ):
                                    assert value in c16, value
                                page.locator(
                                    "#metric-3 .comparison-detail-link"
                                ).click()
                                task_quality = page.locator("#method-3 details summary")
                                task_quality.focus()
                                page.keyboard.press("Enter")
                                stability = page.locator("#method-3").inner_text()
                                assert (
                                    "66 / 100" in stability and "62 / 100" in stability
                                )
                                assert (
                                    "157 / 668" in stability
                                    and "316 / 1143" in stability
                                )
                                # Screenshot the default result-first view after interaction.
                                page.goto(f"{base}/{name}", wait_until="networkidle")
                                expect(
                                    page.locator("#five-dataset-comparison")
                                ).to_have_attribute(
                                    "data-release",
                                    latest,
                                    timeout=30000,
                                )
                            else:
                                page.locator("#plan-options input").first.wait_for()
                                page.locator("#cost").fill("5000")
                                before = page.locator("#cost").input_value()
                                page.locator("#langToggle").click()
                                assert page.locator("#cost").input_value() == before
                                page.locator("#langToggle").click()
                            assert page.evaluate(
                                "document.documentElement.scrollWidth <= innerWidth + 1"
                            ), (name, width)
                            if name not in ("index.html", "serving-plan.html"):
                                assert page.locator("h1").evaluate(
                                    "e=>getComputedStyle(e).color"
                                ) == page.locator("body").evaluate(
                                    "e=>getComputedStyle(e).color"
                                )
                            assert not errors, (name, errors)
                            page.screenshot(
                                path=OUTPUT / f"{name}-{width}-{language}-{theme}.png"
                            )
                            receipts.append([name, width, language, theme, "PASS"])
                        page.goto(f"{base}/index.html#stack", wait_until="networkidle")
                        assert page.locator("#stack").is_visible()
                        expect(page.locator("#stack-title")).to_have_text(
                            "引擎适配与实测"
                            if language == "zh"
                            else "Engine integration & benchmarks"
                        )
                        expect(page.locator("#stack-summary")).to_contain_text(
                            "vLLM 与昇腾分支为 MOD 优化提供引擎适配。"
                            if language == "zh"
                            else "The vLLM and Ascend forks support MOD optimizations."
                        )
                        expect(
                            page.locator('#stack a[href="./bonus.html"]')
                        ).to_be_visible()
                        expect(page.locator("#stack-results-link")).to_have_attribute(
                            "href", "./plugins.html#plugin-catalog"
                        )
                        for repo in ("vllm-hust", "vllm-ascend-hust"):
                            expect(
                                page.locator(
                                    f'#stack a[href="https://github.com/vLLM-HUST/{repo}"]'
                                )
                            ).to_be_visible()
                        assert (
                            "gennova" not in page.locator("body").inner_text().lower()
                        )
                        page.locator("#stack").screenshot(
                            path=OUTPUT / f"engine-{width}-{language}-{theme}.png"
                        )
                        expect(page.locator("#projects")).to_have_count(0)
                        expect(
                            page.locator('.nav-links a[href="./index.html#projects"]')
                        ).to_have_count(0)
                        page.evaluate("location.hash = 'projects'")
                        expect(page).to_have_url(
                            f"{base}/ecosystem-archive.html#projects"
                        )
                        expect(page.locator("#projects #runtime-list")).to_have_count(1)
                        if width == 390:
                            page.locator("#navToggle").click()
                        products = page.locator('[data-nav-group="products"]')
                        if products.get_attribute("open") is None:
                            products.locator("summary").click()
                        expect(
                            products.locator('a[href="./index.html"]')
                        ).to_have_count(0)
                        page.keyboard.press("Escape")
                        page.locator(".brand-link").click()
                        expect(page).to_have_url(f"{base}/index.html")
                        assert page.evaluate("scrollY") == 0
                        page.locator(".brand-link").click()
                        expect(page).to_have_url(f"{base}/index.html")
                        context.close()
            # A missing publication cannot become an empty "passed" dashboard.
            page = browser.new_page()
            page.route("**/data/midterm-v103.json", lambda route: route.abort())
            page.goto(f"{base}/b0-b1-legacy.html")
            page.wait_for_function(
                "document.querySelector('#comparison').textContent.includes('retry') || document.querySelector('#comparison').textContent.includes('重试')"
            )
            assert page.locator("#comparison").get_attribute("data-loaded") is None
            browser.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
    (OUTPUT / "receipt.json").write_text(
        json.dumps({"url": base, "checks": receipts}, indent=2) + "\n"
    )
    print(
        f"PASS: {len(receipts)} page/viewport/language/theme checks; missing-data failure verified"
    )


if __name__ == "__main__":
    main()
