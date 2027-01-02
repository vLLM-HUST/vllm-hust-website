"""Whole-site readability and navigation checks, plus calculator state preservation."""

import argparse
import asyncio
import json
import re
from pathlib import Path

from playwright.async_api import async_playwright, expect

from snapshot_expectation import snapshot_expectation


async def verify_version_snapshot(page, lang):
    metadata = await page.evaluate(
        "async () => {const response = await fetch('./data/version_meta.json', {cache: 'no-store'});"
        "if (!response.ok) throw new Error('Cannot read version snapshot'); return response.json();}"
    )
    manifest = await page.evaluate(
        "async () => (await fetch('./data/benchmark-source-manifest.json')).json()"
    )
    source = page.locator("#versions-source a")
    if manifest["status"] == "published-source":
        await expect(source).to_have_count(2)
        await expect(source.first).to_have_attribute(
            "href",
            f"https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/tree/{manifest['commit']}/website-publication",
        )
        await expect(source.first).to_contain_text(manifest["commit"][:8])
        await expect(source.last).to_have_attribute(
            "href", "./data/benchmark-source-manifest.json"
        )
    await expect(page.locator(".package-item")).to_have_count(len(metadata["packages"]))
    now_ms = await page.evaluate("Date.now()")
    text, stale = snapshot_expectation(metadata.get("updated_at"), now_ms, lang)
    status = page.locator("#versions-verified")
    await expect(status).to_contain_text(text)
    await expect(status).to_have_attribute("data-stale", str(stale).lower())
    if stale:
        await expect(status).to_contain_text(
            "已过期" if lang == "zh" else "out of date"
        )
    else:
        await expect(status).to_contain_text("不是实时" if lang == "zh" else "not live")


async def verify_mobile_navigation(browser, url):
    for locale, blocked in (("en-US", True), ("zh-CN", False)):
        page = await browser.new_page(
            viewport={"width": 390, "height": 844}, locale=locale
        )
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        try:
            await page.add_init_script(
                """Object.defineProperty(window, "localStorage", {
                    get() { throw new DOMException("Storage denied", "SecurityError"); }
                })"""
                if blocked
                else """Storage.prototype.setItem = function () {
                    throw new DOMException("Storage full", "QuotaExceededError");
                }"""
            )
            await page.goto(f"{url}/dataset-introductions.html")
            button = page.locator("#navToggle")
            language = page.locator("#langToggle")
            title = page.locator("#entry-title")
            await expect(title).to_have_text(
                "Test datasets" if blocked else "测试数据集"
            )
            await expect(page.locator("#entry-load-status")).to_contain_text(
                "guides loaded" if blocked else "已加载"
            )
            await expect(button).to_have_accessible_name(
                "Open navigation" if blocked else "打开导航"
            )
            await button.click()
            await language.click()
            await expect(title).to_have_text(
                "测试数据集" if blocked else "Test datasets"
            )
            await expect(button).to_have_accessible_name(
                "关闭导航" if blocked else "Close navigation"
            )
            await language.press("Tab")
            await expect(button).to_have_attribute("aria-expanded", "false")
            await expect(page.locator("#site-navigation")).to_be_hidden()
            assert await page.evaluate("!document.activeElement.closest('.site-nav')")
            await button.click()
            await expect(page.locator(".nav-group[open]")).to_have_count(1)
            await page.set_viewport_size({"width": 1024, "height": 768})
            await expect(button).to_have_attribute("aria-expanded", "false")
            await expect(page.locator(".nav-group[open]")).to_have_count(0)
            await page.set_viewport_size({"width": 390, "height": 844})
            await expect(page.locator("#site-navigation")).to_be_hidden()
            await expect(page.locator("body.nav-menu-open")).to_have_count(0)
            assert not errors, errors
        finally:
            await page.close()


async def verify_bonus_history(page, base):
    url = f"{base.rstrip('/')}/bonus.html?from=engine"
    dialogs = page.locator("#bonus-content dialog[open]")

    async def current(example):
        await expect(page).to_have_url(f"{url}#{example}-examples")
        await expect(dialogs).to_have_count(1)
        await expect(dialogs).to_have_id(f"{example}-examples")

    await page.goto(f"{url}#internlumina-u2-examples")
    await current("internlumina-u2")
    await page.evaluate("location.hash = 'bio-compose-examples'")
    await current("scientist-vllm")
    await page.go_back()
    await current("internlumina-u2")
    # Reproduce the delayed close of the prior dialog after the URL changes
    # but before the browser dispatches the hashchange that opens it again.
    await page.evaluate(
        """() => window.addEventListener("popstate", () => {
          document.getElementById("scientist-vllm-examples").dispatchEvent(new Event("close"));
        }, {once: true})"""
    )
    await page.go_forward()
    await current("scientist-vllm")
    await page.evaluate("location.hash = 'internlumina-u2'")
    await expect(dialogs).to_have_count(0)
    await expect(page).to_have_url(f"{url}#internlumina-u2")
    await page.go_back()
    await current("scientist-vllm")
    await page.keyboard.press("Escape")
    await expect(page).to_have_url(url)
    await expect(dialogs).to_have_count(0)
    await page.reload()
    await expect(page.locator("#bonus-content")).to_have_attribute("aria-busy", "false")
    await expect(dialogs).to_have_count(0)
    await page.evaluate("location.hash = 'swarmevolve-examples'")
    await current("swarmevolve")
    await dialogs.locator("header button").click()
    await expect(page).to_have_url(url)
    await expect(dialogs).to_have_count(0)


async def verify_ascend_checks(page, lang):
    await page.locator("#checks-jump").click()
    panel = page.locator("#ascend-checks")
    await expect(panel).to_have_attribute("aria-busy", "false")
    await expect(panel.locator("article")).to_have_count(3)
    await expect(panel.locator("h2")).to_have_text(
        "On-device checks on Ascend" if lang == "zh" else "昇腾实机验证"
    )
    source = panel.locator(':scope > a[href*="/tree/"]')
    await expect(source).to_have_attribute(
        "href",
        re.compile(
            r"^https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/tree/[a-f0-9]{40}/reports/ascend-pr-checks-\d{8}$"
        ),
    )
    for number in (15543, 15544, 12316):
        review = page.locator(f"#followup-{number}")
        card = panel.locator(f"#device-{number}")
        await expect(card.locator(".device-pair strong")).to_have_count(2)
        await expect(card.locator(".device-scope")).not_to_be_empty()
        await expect(
            card.locator(
                f'a[href="https://github.com/vllm-project/vllm-ascend/pull/{number}"]'
            )
        ).to_have_count(1)
        await card.locator(f'a[href="#followup-{number}"]').click()
        await expect(review).to_have_attribute("open", "")
        await review.locator(f'a[href="#device-{number}"]').click()
        await expect(card.locator("h3")).to_be_in_viewport()
    await page.locator("#langToggle").click()
    await expect(panel.locator("h2")).to_have_text(
        "昇腾实机验证" if lang == "zh" else "On-device checks on Ascend"
    )
    await expect(card.locator("h3")).to_be_in_viewport()
    await page.locator("#langToggle").click()
    await page.reload()
    await expect(card.locator("h3")).to_be_in_viewport()

    section = card.locator("#op-registration-12316")
    await expect(section.locator("h4")).to_contain_text("EZ1009")
    await expect(section.locator("dd").first).not_to_be_empty()
    await expect(section.locator(".registration-scope")).not_to_be_empty()
    report = section.locator('a[href*="/tree/"]')
    revision = (await source.get_attribute("href")).split("/tree/")[1].split("/")[0]
    await expect(report).to_have_attribute(
        "href",
        re.compile(rf".*/tree/{revision}/reports/ascend-op-registration-\d{{8}}$"),
    )
    await section.locator('a[href="#op-registration-12316"]').click()
    await page.reload()
    await expect(section.locator("h4")).to_be_in_viewport()
    before = await section.locator(".registration-finding").text_content()
    await page.locator("#langToggle").click()
    await expect(section.locator(".registration-finding")).not_to_have_text(before)
    await expect(section.locator("h4")).to_be_in_viewport()

    startup = card.locator("#op-startup-12316")
    await expect(startup.locator("h4")).to_contain_text(re.compile("Startup|启动"))
    await expect(startup.locator("dd").first).not_to_be_empty()
    await expect(startup.locator(".startup-scope")).not_to_be_empty()
    await expect(startup.locator('a[href*="/tree/"]')).to_have_attribute(
        "href",
        re.compile(rf".*/tree/{revision}/reports/ascend-op-startup-\d{{8}}$"),
    )
    await card.locator('a[href="#followup-12316"]').click()
    opbase = page.locator("#followup-cann-opbase")
    await review.locator('a[href="#followup-cann-opbase"]').click()
    await expect(opbase.locator("h3")).to_be_in_viewport()
    await page.reload()
    await expect(opbase.locator("h3")).to_be_in_viewport()
    await expect(opbase.locator("strong")).not_to_be_empty()
    for path, number in (("issues", "872"), ("pull", "1539")):
        entry = opbase.locator(f'a[href^="https://gitcode.com/cann/opbase/{path}/"]')
        await expect(entry).to_have_count(1)
        await expect(entry).to_have_attribute(
            "href", f"https://gitcode.com/cann/opbase/{path}/{number}"
        )
        await expect(entry).to_have_attribute("rel", "noreferrer")
        await expect(entry).to_contain_text(f"#{number}")
    await expect(opbase.locator("strong")).to_contain_text(
        re.compile("PR 已提交|PR submitted")
    )
    await expect(opbase.locator("strong")).to_contain_text(
        re.compile("CI 通过|CI passed")
    )
    for label in ("cann-cla/yes", "api-check-pass", "ci-pipeline-passed"):
        await expect(opbase).to_contain_text(label)
    await expect(opbase).to_contain_text(
        re.compile("自动评审未发现问题|Automated review found no issues")
    )
    await expect(opbase).to_contain_text(
        re.compile("等待上游人工评审|awaiting human review upstream")
    )
    await expect(opbase).to_contain_text(
        re.compile("独立完成的验证|independent checks below")
    )
    await expect(
        opbase.locator('a[href*="/reports/cann-opbase-index-"]')
    ).to_have_attribute(
        "href", re.compile(r"/tree/[a-f0-9]{40}/reports/cann-opbase-index-\d{8}$")
    )
    await expect(opbase.locator("dl dd")).to_have_count(3)
    await expect(opbase.locator("dl dd").first).to_contain_text("JSON")
    await expect(opbase.locator("dl dd").nth(1)).to_contain_text("acl_rt.h")
    await expect(opbase.locator(".followup-ci")).to_contain_text("CANN 9.1.0")
    await expect(opbase.locator(".followup-ci")).to_contain_text("simplifiedKeyMode")
    await expect(
        opbase.locator('a[href^="https://gitcode.com/cann/opbase/blob/"]')
    ).to_have_count(1)
    for name in ("README.md", "evidence.json", "probes/once.patch.source"):
        await expect(
            opbase.locator(f'a[href*="/reports/ascend-op-startup-"][href$="/{name}"]')
        ).to_have_attribute(
            "href", re.compile(r"/blob/[0-9a-f]{40}/reports/ascend-op-startup-\d{8}/")
        )
    state = await opbase.locator("strong").text_content()
    await page.locator("#langToggle").click()
    await expect(opbase.locator("strong")).not_to_have_text(state)
    await expect(opbase.locator("h3")).to_be_in_viewport()
    await page.locator("#langToggle").click()
    await opbase.locator('a[href="#followup-12316"]').click()
    await expect(review).to_have_attribute("open", "")
    await review.locator('a[href="#op-startup-12316"]').click()
    await expect(startup.locator(".startup-context")).to_contain_text(
        "simplifiedKeyMode"
    )
    await expect(startup.locator("h4")).to_be_in_viewport()
    await page.reload()
    await expect(startup.locator("h4")).to_be_in_viewport()
    metrics = startup.locator("select")
    await expect(metrics).to_have_value("ready")
    await expect(startup.locator("tbody tr")).to_have_count(4)
    for key in ("extension", "first", "extension_plus_first", "repeat_mean"):
        await metrics.select_option(key)
        await expect(startup.locator("tbody tr td").first).not_to_be_empty()
    await expect(startup.locator("caption")).to_contain_text("µs")
    before = await startup.locator(".startup-finding").text_content()
    await page.locator("#langToggle").click()
    await expect(startup.locator(".startup-finding")).not_to_have_text(before)
    await expect(metrics).to_have_value("repeat_mean")
    await expect(startup.locator("caption")).to_contain_text("µs")
    await metrics.select_option("ready")
    await expect(startup.locator("caption")).to_contain_text("ms")
    await expect(startup.locator("h4")).to_be_in_viewport()
    await page.locator("#langToggle").click()
    await expect(startup.locator(".startup-finding")).to_have_text(before)
    await expect(startup.locator('a[href="#op-startup-12316"]')).to_have_count(1)
    await startup.locator('a[href="#followup-cann-opbase"]').click()
    await expect(opbase.locator("h3")).to_be_in_viewport()
    await opbase.locator('a[href="#op-startup-12316"]').click()
    await expect(startup.locator("h4")).to_be_in_viewport()

    async def altered(route):
        response = await route.fetch()
        raw = await response.body()
        # Keep a valid JSON document of identical length, but break its digest.
        assert raw.endswith(b"\n")
        await route.fulfill(response=response, body=raw[:-1] + b" ")

    await page.route("**/data/ascend-op-startup-v1.json", altered)
    await page.reload()
    await expect(startup).to_contain_text(
        "Could not verify the follow-up source"
        if lang == "en"
        else "暂时无法核对补充验证的来源"
    )
    await expect(startup.locator("dd")).to_have_count(0)
    await expect(section.locator("dd").first).not_to_be_empty()
    await expect(card.locator(".device-pair strong")).to_have_count(2)
    await page.unroute_all()

    await page.route("**/data/ascend-op-registration-v1.json", altered)
    await page.reload()
    await expect(section).to_contain_text(
        "Could not verify the follow-up source"
        if lang == "en"
        else "暂时无法核对补充验证的来源"
    )
    await expect(section.locator("dd")).to_have_count(0)
    await expect(startup.locator("dd")).to_have_count(0)
    await expect(panel.locator("article")).to_have_count(3)
    await expect(card.locator(".device-pair strong")).to_have_count(2)
    await page.unroute_all()

    await page.route("**/data/ascend-pr-checks-v1.json", altered)
    await page.reload()
    await expect(panel).to_contain_text(
        "Could not verify the source" if lang == "en" else "暂时无法核对实测来源"
    )
    await expect(panel.locator("article")).to_have_count(0)
    await expect(page.locator("#followup-list details")).to_have_count(7)
    await expect(opbase.locator("h3")).to_contain_text("CANN opbase")
    await page.unroute_all()


async def verify_public_records(browser, base):
    """Cover published links, archived reviews and failed requests across language switches."""
    for lang, width in (("zh", 390), ("en", 1366)):
        page = await browser.new_page(
            viewport={"width": width, "height": 900}, locale=lang
        )
        await page.add_init_script(f"localStorage.setItem('vllm-hust_lang', '{lang}')")
        try:
            await page.goto(f"{base}/achievements.html#upstream-repository-vllm-ascend")
            section = page.locator("#upstream-pr-details")
            await expect(section).to_be_visible()
            await expect(section.locator(".upstream-pr-row")).to_have_count(5)
            row = section.locator(
                'a[href="https://github.com/vllm-project/vllm-ascend/pull/29416"]'
            )
            await expect(row.locator("strong")).to_have_attribute("data-status", "open")
            await expect(section.locator('[data-status="draft"]')).to_have_count(1)
            await expect(
                page.locator("#achievement-timeline a[href$='/29416']")
            ).to_have_count(0)
            await page.locator("#langToggle").click()
            await expect(row.locator("strong")).to_have_text(
                "Open" if lang == "zh" else "开放"
            )
            followup = page.locator("#upstream-followup")
            await expect(followup.locator("#followup-list details")).to_have_count(7)
            await expect(
                followup.locator("#followup-29416 .followup-ci")
            ).to_contain_text("action_required")
            await expect(followup.locator('a[href$="/pull/47793"]')).to_have_count(1)
            await expect(followup.locator(".followup-history div")).to_have_count(3)
            await expect(followup.locator('[data-filter="conflict"]')).to_have_count(0)
            await followup.locator('[data-filter="draft"]').click()
            await expect(followup.locator("#followup-list details")).to_have_count(1)
            await expect(followup.locator("#followup-cann-opbase")).to_have_count(1)
            await followup.locator(':scope > p a[href="#followup-cann-opbase"]').click()
            await expect(
                followup.locator("#followup-cann-opbase h3")
            ).to_be_in_viewport()
            await expect(
                followup.locator("#followup-list #followup-cann-opbase")
            ).to_have_count(0)
            await page.evaluate("location.hash = 'followup-29416'")
            await expect(followup.locator("#followup-29416[open]")).to_be_visible()
            for repo, count in (("qwen-code", 2), ("vllm", 2)):
                await page.locator(f"#upstream-repository-{repo}").click()
                await expect(section.locator(".upstream-pr-row")).to_have_count(count)
            await verify_ascend_checks(page, lang)
            await page.goto(f"{base}/issues.html?from=archive#issues-135")
            await expect(page).to_have_url(
                f"{base}/archive.html?from=archive#issues-135"
            )
            await expect(page.locator("#issues-135")).to_be_in_viewport()
            await page.evaluate("location.hash='issues-127'")
            await expect(page.locator("#issues-127")).to_be_in_viewport()
            await expect(page.locator("#issue-archive")).to_have_attribute("open", "")
            await expect(page.locator("#issue-archive .issue-card")).to_have_count(3)
            await page.route(
                "**/data/benchmark-source-manifest.json",
                lambda route: route.fulfill(
                    json={"status": "unpublished", "commit": "0" * 40}
                ),
            )
            await page.goto(f"{base}/versions.html")
            await expect(page.locator("#versions-source")).to_contain_text(
                "暂时无法核对" if lang == "zh" else "revision unavailable"
            )
            await expect(page.locator("#versions-source a")).to_have_count(0)
            await expect(page.locator(".package-item").first).to_be_visible()
            await page.unroute_all()
            for path, source, status, message in (
                ("archive", "news", "[data-news-status]", "新闻数据暂时无法加载。"),
                (
                    "members",
                    "members",
                    "[data-member-status]",
                    "成员数据暂时无法加载。",
                ),
            ):
                await page.route(
                    f"**/data/{source}.json*", lambda route: route.fulfill(status=503)
                )
                await page.goto(f"{base}/{path}.html")
                node = page.locator(status)
                await expect(node).to_contain_text(
                    message if lang == "zh" else "temporarily unavailable"
                )
                await page.locator("#langToggle").click()
                if path == "members":
                    await page.locator("[data-member-search]").fill("test")
                await expect(node).to_contain_text(
                    "temporarily unavailable" if lang == "zh" else message
                )
                await page.unroute_all()
        finally:
            await page.close()


async def run(args):
    root = Path(__file__).resolve().parents[1]
    pages = sorted(p.name for p in root.glob("*.html"))
    args.output.mkdir(parents=True, exist_ok=True)
    receipts = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        await verify_mobile_navigation(browser, args.url)
        await verify_public_records(browser, args.url)
        semaphore = asyncio.Semaphore(3)

        async def inspect(filename, width, lang, theme):
            async with semaphore:
                context = await browser.new_context(
                    viewport={"width": width, "height": 1000}, color_scheme=theme
                )
                await context.add_init_script(
                    f"localStorage.setItem('vllm-hust_lang','{lang}')"
                )
                page = await context.new_page()
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                record = {
                    "page": filename,
                    "width": width,
                    "language": lang,
                    "theme": theme,
                }
                try:
                    response = await page.goto(
                        f"{args.url}/{filename}",
                        wait_until="networkidle",
                        timeout=60000,
                    )
                    assert response.status == 200
                    visible_text = await page.locator("body").inner_text()
                    assert "stateaxis" not in visible_text.lower(), filename
                    if filename == "reproduce.html":
                        choices = page.locator("#record-list [data-item]")
                        await expect(choices).to_have_count(50)
                        await expect(page.locator("#record-title")).to_contain_text(
                            "R11"
                        )
                        ink = (
                            "rgb(16, 36, 66)"
                            if theme == "light"
                            else "rgb(238, 245, 255)"
                        )
                        for selector in (".repro h1", "#record-title", "#offline h2"):
                            await expect(page.locator(selector)).to_have_css(
                                "color", ink
                            )
                        await expect(page.locator("#record-download")).to_be_enabled()
                        await expect(page.locator("#run-command")).to_contain_text(
                            "recompute.py records.json --sha256"
                        )
                        await page.locator("#records-search").fill("R11")
                        await page.locator('#record-list [data-item="14"]').click()
                        await expect(
                            page.locator("#record-permalink")
                        ).to_have_attribute("href", "./reproduce.html?item=14")
                        await page.locator("#records-search").fill("")
                        await expect(choices).to_have_count(50)
                    # Every public shell has translated metadata and a shared footer.
                    title = await page.title()
                    assert title.strip(), filename
                    if lang == "en":
                        assert not re.search(r"[\u4e00-\u9fff]", title), title
                    await expect(page.locator(".site-directory")).to_have_count(1)
                    await expect(
                        page.locator(".site-directory-links")
                    ).to_have_attribute(
                        "aria-label",
                        "页脚导航" if lang == "zh" else "Footer navigation",
                    )
                    for key, zh_label, en_label in (
                        ("navPlugins", "MOD 目录", "MOD catalog"),
                        ("navContributors", "贡献者", "Contributors"),
                        ("navMembers", "组织成员", "Organization members"),
                    ):
                        for link in await page.locator(
                            f'[data-i18n-common="{key}"]'
                        ).all():
                            await expect(link).to_have_text(
                                zh_label if lang == "zh" else en_label
                            )
                    record["title"] = title
                    # Titles and footer copy also follow a live language switch.
                    await page.locator("#langToggle").click()
                    await expect(page.locator("html")).to_have_attribute(
                        "lang", "en" if lang == "zh" else "zh"
                    )
                    if lang == "zh":
                        assert not re.search(r"[\u4e00-\u9fff]", await page.title())
                        assert not re.search(
                            r"[\u4e00-\u9fff]",
                            await page.locator(
                                ".site-directory-brand > span"
                            ).inner_text(),
                        )
                    await page.locator("#langToggle").click()
                    await expect(page.locator("html")).to_have_attribute("lang", lang)
                    await expect(page).to_have_title(title)
                    assert await page.locator("main").is_visible()
                    await expect(
                        page.locator(".site-nav .brand-link")
                    ).to_have_attribute("href", "./index.html")
                    current_step = page.locator('.benchmark-tabs [aria-current="page"]')
                    if filename in (
                        "dataset-introductions.html",
                        "b0-b1.html",
                        "serving-plan.html",
                    ):
                        await expect(current_step).to_have_count(1)
                        await expect(current_step).to_have_attribute(
                            "href", "./" + filename
                        )
                    else:
                        await expect(current_step).to_have_count(0)
                    assert await page.locator(".brand-mark").inner_text() == "V", (
                        filename
                    )
                    assert await page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth + 1"
                    ), filename
                    if filename in (
                        "archive.html",
                        "courses.html",
                        "contributors.html",
                        "issues.html",
                        "members.html",
                        "news.html",
                        "resources.html",
                        "versions.html",
                    ):
                        labels = page.locator(".content-panel .eyebrow").filter(
                            visible=True
                        )
                        record["surface_labels"] = await labels.evaluate_all(
                            "ee=>ee.map(e=>({text:e.textContent.trim(),color:getComputedStyle(e).color,hero:!!e.closest('.page-hero')}))"
                        )
                        assert all(
                            r["color"]
                            == ("rgb(244, 196, 99)" if r["hero"] else "rgb(121, 83, 0)")
                            for r in record["surface_labels"]
                        ), record["surface_labels"]
                    assert (
                        await page.locator(".site-nav").evaluate(
                            "e=>getComputedStyle(e).backgroundColor"
                        )
                        == "rgb(12, 17, 18)"
                    )
                    assert (
                        await page.locator(".brand-mark").evaluate(
                            "e=>getComputedStyle(e).backgroundColor"
                        )
                        == "rgb(240, 179, 65)"
                    )
                    if filename == "ecosystem-archive.html" and width == 390:
                        await expect(page.locator(".inference-fabric")).to_be_hidden()
                    if filename == "bonus.html":
                        await expect(
                            page.locator('[data-nav-page="bonus"]')
                        ).to_have_attribute("aria-current", "page")
                        headings = page.locator(".bonus h1, .bonus h2, .bonus h3")
                        expected_ink = (
                            "rgb(21, 42, 46)"
                            if theme == "light"
                            else "rgb(242, 247, 246)"
                        )
                        await expect(
                            page.locator("#internlumina-u2 h2")
                        ).to_be_visible()
                        assert await headings.evaluate_all(
                            "(nodes, ink) => nodes.every(n => getComputedStyle(n).color === ink)",
                            expected_ink,
                        )
                        await expect(page.locator("#bonus-title")).to_have_text(
                            "扩展任务 MOD" if lang == "zh" else "Additional task MODs"
                        )
                        cards = page.locator("#bonus-content > article")
                        registry = await (
                            await context.request.get(f"{args.url}/data/ecosystem.json")
                        ).json()
                        expected = sorted(
                            item["id"]
                            for item in registry["components"]
                            if item.get("public_surface") and item.get("bonus_url")
                        )
                        assert {
                            "internlumina-u2",
                            "swarmevolve",
                            "scientist-vllm",
                        } <= set(expected)
                        assert "bio-compose" not in expected
                        assert (
                            await cards.evaluate_all(
                                "nodes => nodes.map(n => n.id).sort()"
                            )
                            == expected
                        )
                        for mod_id in expected:
                            card = page.locator(f"#{mod_id}")
                            await expect(
                                card.locator(f'a[href="./plugins.html#{mod_id}"]')
                            ).to_be_visible()
                            if mod_id == "scientist-vllm":
                                await expect(card.locator(".preview dt")).to_have_count(
                                    3
                                )
                                await card.locator("button[aria-haspopup]").click()
                                await expect(card.locator("dialog")).to_be_visible()
                                await expect(card.locator("dialog")).to_contain_text(
                                    "ProtBERT"
                                )
                                await expect(
                                    card.locator("dialog details")
                                ).to_contain_text("vllm.general_plugins")
                                await expect(
                                    card.locator(
                                        'dialog a[href="./engine.html#bio-vllm"]'
                                    )
                                ).to_be_visible()
                                await page.keyboard.press("Escape")
                                continue
                            if mod_id in {"internlumina-u2", "swarmevolve"}:
                                await expect(
                                    card.locator(".preview img")
                                ).to_have_count(2)
                            for image in await card.locator(".preview img").all():
                                await image.evaluate("el => el.decode()")
                        await expect(
                            page.locator('#bonus-mods[href="./plugins.html"]')
                        ).to_be_visible()
                        await expect(
                            page.locator("#bonus-search, #bonus-index, .support-group")
                        ).to_have_count(0)
                        await page.goto(f"{args.url}/bonus.html#swarmevolve-examples")
                        swarm = page.locator("#swarmevolve dialog")
                        await expect(swarm).to_be_visible()
                        await expect(
                            swarm.locator('a[href*="/reports/"]')
                        ).to_have_attribute(
                            "href",
                            re.compile(r"/blob/[0-9a-f]{40}/reports/.+/README[.]md$"),
                        )
                        await page.keyboard.press("Escape")
                        await expect(swarm).to_be_hidden()
                        article = page.locator("#internlumina-u2")
                        dialog = article.locator("dialog")
                        await expect(dialog).to_be_hidden()
                        opener = article.locator('[aria-haspopup="dialog"]')
                        await opener.press("Enter")
                        await expect(dialog).to_be_visible()
                        await expect(
                            dialog.locator('a[href="./engine.html#lumina"]')
                        ).to_be_visible()
                        catalog = await page.evaluate(
                            "async () => (await fetch('./data/bonus/catalog.json')).json()"
                        )
                        u2 = next(
                            item
                            for item in catalog["entries"]
                            if item["id"] == "internlumina-u2"
                        )
                        if "resident_t2i" in u2:
                            rows = u2["resident_t2i"]["rows"]
                            cells = dialog.locator(".resident-t2i dl > div")
                            await expect(cells).to_have_count(len(rows))
                            for index, row in enumerate(rows):
                                await expect(cells.nth(index)).to_contain_text(
                                    f"{row['off_s']:.3f} → {row['on_s']:.3f}"
                                )
                                await expect(cells.nth(index)).to_contain_text(
                                    f"{row['reduction_pct']:.2f}%"
                                )
                        await expect(dialog.locator("img")).to_have_count(2)
                        await expect(article.locator("blockquote")).to_have_count(2)
                        for image in await dialog.locator("img").all():
                            await image.evaluate("el => el.decode()")
                            assert await image.evaluate("el => el.naturalWidth > 0")
                        details = article.locator(".timing summary")
                        await details.focus()
                        await details.press("Enter")
                        await expect(article.locator("tbody tr")).to_have_count(7)
                        await expect(article.locator("table")).to_be_visible()
                        assert await dialog.evaluate(
                            "d => d.scrollWidth <= d.clientWidth + 1"
                        )
                        await page.keyboard.press("Escape")
                        await expect(dialog).to_be_hidden()
                        await expect(opener).to_be_focused()
                        assert await page.evaluate(
                            "document.documentElement.scrollWidth <= innerWidth + 1"
                        )
                        if theme == "light":
                            await verify_bonus_history(page, args.url)
                    if filename == "versions.html":
                        await verify_version_snapshot(page, lang)
                        await expect(
                            page.locator("#versions-engine-link")
                        ).to_have_attribute("href", "./engine.html#install-runtime")
                        await expect(page.locator("#versions-registry")).to_have_count(
                            0
                        )
                        assert await page.locator("#versions-verified").evaluate(
                            "e=>e.getBoundingClientRect().bottom < innerHeight"
                        )
                    if filename in ("news.html", "issues.html", "conferences.html"):
                        await expect(page).to_have_url(
                            f"{args.url}/archive.html#{Path(filename).stem}"
                        )
                    if filename == "archive.html":
                        await expect(
                            page.locator("#news .news-card").first
                        ).to_be_visible()
                        await expect(
                            page.locator("#statesys-open-link")
                        ).to_be_visible()
                        await expect(page.locator(".archive-grid a")).to_have_count(4)
                    if filename in ("issues.html", "archive.html"):
                        await expect(
                            page.locator("#issues-snapshot-summary")
                        ).to_contain_text("3")
                        await expect(page.locator("#issue-stat-total")).to_be_hidden()
                        await expect(
                            page.locator("#issues-source-link")
                        ).to_be_visible()
                    if filename == "contributors.html":
                        await expect(
                            page.locator(".research-members-menu")
                        ).to_have_attribute("open", "")
                        await expect(
                            page.locator("#contributors-core-member-list > li").first
                        ).to_be_visible()
                        await expect(
                            page.locator(".research-members-menu")
                        ).not_to_contain_text(
                            re.compile(
                                r"待补充|邀请待接受|To be provided|Project direction pending",
                                re.IGNORECASE,
                            )
                        )
                    # Preserve page-specific translation IDs through shared footer rendering.
                    footer = page.locator(".site-directory-brand > span")
                    await expect(footer).to_have_count(1)
                    await footer.scroll_into_view_if_needed()
                    assert await footer.is_visible()
                    record["footer"] = await footer.inner_text()
                    assert record["footer"].strip()
                    if lang == "en":
                        assert not re.search(r"[\u4e00-\u9fff]", record["footer"]), (
                            record["footer"]
                        )
                    await page.locator(".site-directory").screenshot(
                        path=str(
                            args.output
                            / f"footer-{filename}-{width}-{lang}-{theme}.png"
                        )
                    )
                    await page.evaluate("window.scrollTo(0,0)")
                    if filename in ("conferences.html", "courses.html", "issues.html"):
                        expected = {
                            "conferences.html": ("社区", "community"),
                            "courses.html": ("课程", "Course"),
                            "issues.html": ("社区", "community"),
                        }[filename][0 if lang == "zh" else 1]
                        await expect(footer).to_contain_text(expected)
                    if filename == "serving-plan.html":
                        if lang == "en":
                            price_copy = await page.locator("#price-note").inner_text()
                            assert "peak-period prices are twice as high" in price_copy
                            assert (
                                "V4-0731 plan uses V4.1 Flash off-peak pricing as an adjustable estimate"
                                in price_copy
                            )
                            assert not any(
                                "\u4e00" <= char <= "\u9fff" for char in price_copy
                            )
                        assert await page.locator(".focus-hero > p").last.evaluate(
                            "e=>getComputedStyle(e).color"
                        ) == (
                            "rgb(32, 49, 55)"
                            if theme == "light"
                            else "rgb(237, 243, 243)"
                        )
                        await expect(
                            page.locator("#columns .value-column")
                        ).not_to_have_count(0)
                        await expect(page.locator("main h1")).to_have_text(
                            "产能与成本" if lang == "zh" else "Capacity & cost"
                        )
                        await page.locator("#cost").fill("1234")
                        await page.locator("#utilization").fill("60")
                        await page.locator("#unit").select_option("24")
                        await page.locator("#plan-options input").first.uncheck()
                        await page.locator(".controls > details").evaluate(
                            "e=>e.open=true"
                        )
                        price = page.locator("#price-controls input").first
                        await price.fill("2.75")
                        values = await page.locator(
                            "#columns > .column > strong"
                        ).all_text_contents()
                        await page.locator("#langToggle").click()
                        await expect(page.locator("main h1")).to_have_text(
                            "Capacity & cost" if lang == "zh" else "产能与成本"
                        )
                        await expect(page.locator("#cost")).to_have_value("1234")
                        await expect(page.locator("#utilization")).to_have_value("60")
                        await expect(page.locator("#unit")).to_have_value("24")
                        await expect(price).to_have_value("2.75")
                        await expect(
                            page.locator("#plan-options input").first
                        ).not_to_be_checked()
                        assert (
                            await page.locator(
                                "#columns > .column > strong"
                            ).all_text_contents()
                            == values
                        )
                        assert await page.locator("#price-note a").count() > 0
                        await page.locator("#langToggle").click()
                        await page.locator("#days").fill("0")
                        await expect(page.locator("#error")).to_contain_text(
                            "月份天数" if lang == "zh" else "days per month"
                        )
                        await page.locator("#reset").click()
                        await expect(page.locator("#cost")).to_have_value("")
                        await page.locator(".controls > details").evaluate(
                            "e=>e.open=false"
                        )
                        await page.evaluate("window.scrollTo(0,0)")
                    if filename == "members.html":
                        search = page.locator("[data-member-search]")
                        await search.fill("no-such-member-clarity-test")
                        await expect(
                            page.locator("[data-member-empty]")
                        ).to_be_visible()
                        await search.fill("")
                        await expect(page.locator(".member-card").first).to_be_visible()
                        await page.evaluate("window.scrollTo(0,0)")
                    if width == 390:
                        button = page.locator("#navToggle")
                        await button.click()
                        await expect(button).to_have_attribute("aria-expanded", "true")
                        await page.keyboard.press("Escape")
                        await expect(button).to_have_attribute("aria-expanded", "false")
                    if filename == "achievements.html":
                        checks = page.locator("#ascend-checks")
                        await checks.scroll_into_view_if_needed()
                        await expect(checks).to_have_attribute("aria-busy", "false")
                        await expect(checks.locator("article")).to_have_count(3)
                    # Check current-page anchors without forcing closed evidence sections open.
                    record["missing_anchors"] = await page.locator(
                        "a[href]"
                    ).evaluate_all(
                        """aa => [...new Set(aa.filter(a => !a.matches('.matrix-dataset') &&
                        a.origin===location.origin && a.pathname===location.pathname &&
                        !(a.matches('[data-bio-stage="candidate"]') && a.search==='?product=engine&engine=bio' && a.search!==location.search) &&
                        a.hash.length>1).map(a=>decodeURIComponent(a.hash.slice(1))).filter(id=>!document.getElementById(id))) ]"""
                    )
                    # Bio candidate targets render only under the Bio filter.
                    # verify_plugin_effects_browser checks every target under that query.
                    # Dataset links are hash-router routes, not missing DOM IDs;
                    # their detailed interactions have a dedicated matrix test.
                    record["dataset_routes"] = await page.locator(
                        ".matrix-dataset"
                    ).evaluate_all("aa=>aa.map(a=>a.hash)")
                    assert not record["missing_anchors"], record["missing_anchors"]
                    assert not errors, errors
                    await page.screenshot(
                        path=str(args.output / f"{filename}-{width}-{lang}-{theme}.png")
                    )
                    if width == 1440 and lang == "zh" and theme == "light":
                        await page.screenshot(
                            path=str(args.output / f"{filename}-full.png"),
                            full_page=True,
                        )
                    record["status"] = "passed"
                except Exception as error:
                    record["status"] = "failed"
                    record["error"] = str(error)
                receipts.append(record)
                print(
                    filename,
                    width,
                    lang,
                    theme,
                    record["status"],
                    record.get("error", ""),
                    flush=True,
                )
                await context.close()

        await asyncio.gather(
            *(
                inspect(name, width, lang, theme)
                for name in pages
                for width in (390, 1440)
                for lang in ("zh", "en")
                for theme in ("light", "dark")
            )
        )
        await browser.close()
    (args.output / "receipt.json").write_text(
        json.dumps(receipts, ensure_ascii=False, indent=2) + "\n"
    )
    assert all(r["status"] == "passed" for r in receipts), (
        "See receipt.json for failures"
    )
    print(f"PASS: {len(receipts)} cases across {len(pages)} public entries")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument(
        "--output", type=Path, default=Path("output/playwright/public-pages")
    )
    asyncio.run(run(parser.parse_args()))
