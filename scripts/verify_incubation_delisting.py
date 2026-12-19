"""Verify retired projects and reactivated MODs are classified honestly."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def verify(url: str, output: Path, executable: str | None = None) -> None:
    output.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, executable_path=executable)
        try:
            for width in (1440, 390):
                page = browser.new_page(viewport={"width": width, "height": 1000})
                page.goto(f"{url.rstrip('/')}/plugins.html", wait_until="networkidle")
                page.locator("#betterscale").wait_for(state="attached")
                for language in ("en", "zh"):
                    if (
                        not page.locator("html")
                        .get_attribute("lang")
                        .startswith(language)
                    ):
                        page.locator("#langToggle").click()
                    page.wait_for_function(
                        "lang => document.documentElement.lang.startsWith(lang)",
                        arg=language,
                    )
                    for retired_id in (
                        "activation-sparsity-migration",
                        "layered-prefill-migration",
                        "qos-scheduler-migration",
                    ):
                        retired = page.locator(f"#{retired_id}")
                        assert retired.count() == 1
                        assert (
                            retired.locator(
                                "xpath=ancestor::*[contains(@class, "
                                "'plugin-category-retired')]"
                            ).count()
                            == 1
                        )
                    assert (
                        page.locator(
                            ".plugin-category-runtime_mod #simllm-migration"
                        ).count()
                        == 1
                    )
                    assert page.locator("#ascend-compact-greedy").count() == 0
                    assert (
                        page.locator(
                            "a[href*='vllm-ascend-compact-greedy-hust']"
                        ).count()
                        == 0
                    )
                    assert page.locator("#betterscale").count() == 1
                    assert page.locator("#bidkv .plugin-advisors").count() == 1
                    search = page.locator("[data-plugin-search]")
                    search.fill("Unified Communication")
                    unified = page.locator("#unified-communication-migration")
                    unified.wait_for(state="visible")
                    details = unified.locator(".plugin-technical-details")
                    if not details.evaluate("e => e.open"):
                        details.locator(":scope > summary").click()
                    assert unified.count() == 1
                    assert (
                        unified.locator(
                            "xpath=ancestor::*[contains(@class, "
                            "'plugin-category-runtime_mod')]"
                        ).count()
                        == 1
                    )
                    effect = unified.locator(".plugin-public-effect")
                    report = effect.locator(".effect-report")
                    if report.count() and not report.evaluate("e => e.open"):
                        report.locator(":scope > summary").click()
                    assert effect.locator("p").is_visible()
                    unified_text = unified.inner_text()
                    assert "#74" in unified_text
                    assert "#71" in unified_text
                    expected_status = (
                        "已实现 · 条件受限"
                        if language == "zh"
                        else "implemented · restricted"
                    )
                    assert expected_status in unified_text.lower()
                    assert page.evaluate(
                        "document.documentElement.scrollWidth <= window.innerWidth + 1"
                    )
                    page.screenshot(
                        path=str(
                            output / f"unified-communication-{width}-{language}.png"
                        )
                    )
                    search.fill("")
                    assert page.evaluate(
                        "document.documentElement.scrollWidth <= window.innerWidth + 1"
                    )
                    page.screenshot(
                        path=str(
                            output / f"incubation-delisting-{width}-{language}.png"
                        )
                    )
                    results.append(
                        {"width": width, "language": language, "passed": True}
                    )
                page.close()
        finally:
            browser.close()
    (output / "result.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--executable")
    parser.add_argument(
        "--output", type=Path, default=Path("output/playwright/incubation-delisting")
    )
    args = parser.parse_args()
    verify(args.url, args.output, args.executable)
