"""vLLM-HUST route contracts, including generated links without a DOM id."""

import hashlib
import re
import subprocess
from urllib.parse import parse_qs, quote, urlsplit

ORIGIN = "https://vllm-hust.sage.org.ai"
DESKTOP = "en"
MIN_PAGES = 33
RETIRED = {"/betterscale.html", "/traceloom.html"}
ALIASES = {
    "/conferences.html": "/archive.html#conferences",
    "/issues.html": "/archive.html#issues",
    "/news.html": "/archive.html#news",
    "/mod-results.html": "/plugins.html#plugin-catalog",
    "/demos/player-template.html": "/engine.html#install-runtime",
}


# Byte-identical historical evidence. Linux Chromium renders the second table
# 14 px past the viewport. This is a warning only for the published original.
R10_PATH = "/data/r10-35b-paired-full-20261125/report.html"
R10_HASH = "bf1d5a821e6cbdbf15191ac0e5b2d6d0c51ec9326858234e39e70a4ba47464a9"  # pragma: allowlist secret - frozen HTML


# The edge appends one analytics tag after the final byte of this document.
# Accept only that exact shape in production. Never strip anything inside HTML.
R10_BYTES = 91_229
EDGE_SUFFIX = re.compile(
    rb'<script type="module" src="https://static\.cloudflareinsights\.com/beacon\.min\.js/v[a-f0-9]{32,64}" '
    rb'integrity="sha512-[a-zA-Z0-9+/]{86}==" '
    rb"data-cf-beacon='"
    rb'\{"version":"\d{4}\.\d{1,2}\.\d{1,3}","token":"[a-f0-9]{32}","r":1,"spa":2\}'
    rb"""' crossorigin="anonymous"></script>\n?"""
)


def report_digest(body, *, live):
    if live and EDGE_SUFFIX.fullmatch(body, R10_BYTES):
        return hashlib.sha256(body[:R10_BYTES]).hexdigest()
    return hashlib.sha256(body).hexdigest()


def historical_overflow(name, width, pixels, digest):
    return name == R10_PATH and width == 390 and 1 < pixels <= 14 and digest == R10_HASH


def entries(root):
    names = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "-z", "*.html"]
    ).decode()
    return {"/" + name for name in names.split("\0") if name} - RETIRED


def route(name):
    return name


async def live_pages(client):
    res = await client.get("/data/benchmark-source-manifest.json")
    if res.status != 200:
        raise ValueError("cannot read public source manifest")
    return {
        "/" + v["website_path"]
        for v in (await res.json())["files"]
        if v["website_path"].startswith("data/") and v["website_path"].endswith(".html")
    }


def language_ok(name, actual, expected):
    return name.startswith("/data/") or actual.startswith(
        "en" if name == "/wheels/r8.html" else expected
    )


async def ready(page, name, lang):
    if name in ALIASES:
        await page.wait_for_url("**" + ALIASES[name], timeout=12000)
        await page.wait_for_load_state("networkidle")
    path = urlsplit(page.url).path
    selector = {
        "/plugins.html": "#superload .plugin-launch-icon",
        "/dataset-introductions.html": "#TERMINAL_BENCH_2_1",
        "/dataset-validation.html": "a.matrix-dataset",
        "/controlplane/index.html": "#control-results[data-loaded]",
        "/b0-b1.html": "#submission-v2",
        "/dataset-standard.html": "#standard-content:not([hidden])",
        "/leaderboard-runs.html": "#frontier-panel",
    }.get(path)
    if selector:
        await page.locator(selector).first.wait_for(state="attached", timeout=45000)
    if path == "/leaderboard-runs.html":
        await page.wait_for_function(
            "window.Chart && document.querySelector('#frontier-panel').innerText.length>50"
        )


def dynamic(path, anchor, query):
    return (
        path == "/dataset-validation.html"
        or (path == "/plugins.html" and bool(query))
        or (
            path == "/leaderboard-runs.html"
            and anchor == "settings"
            and "setting" in parse_qs(query)
        )
    )


async def routes(ctx, base, links, external):
    from playwright.async_api import expect

    page = await ctx.new_page()
    failures = []
    page.on("pageerror", lambda e: failures.append(str(e)))
    try:
        for path, anchor, query in sorted(links):
            url = base + path + ("?" + query if query else "") + "#" + quote(anchor)
            await page.goto(url, wait_until="networkidle", timeout=50000)
            if path == "/dataset-validation.html":
                await expect(
                    page.locator('#matrix-breadcrumb a[href="#overview"]')
                ).to_be_visible()
            elif path == "/plugins.html":
                await page.wait_for_function(
                    "id=>!!document.getElementById(id)", arg=anchor
                )
            else:
                await ready(page, path, "en")
                if (
                    parse_qs(urlsplit(page.url).query).get("setting")
                    != parse_qs(query)["setting"]
                ):
                    raise ValueError("Unrecognized leaderboard setting")
        await page.goto(
            base + "/controlplane/?release=r11#results", wait_until="domcontentloaded"
        )
        await expect(page.locator("#control-results")).to_have_attribute(
            "data-loaded", "r11", timeout=45000
        )
        await expect(
            page.locator('table[data-controller-table="length-stops"] tbody tr')
        ).to_have_count(5)
        await page.goto(
            base + "/dataset-introductions.html", wait_until="domcontentloaded"
        )
        await ready(page, "/dataset-introductions.html", "en")
        text = await page.locator("#TERMINAL_BENCH_2_1").text_content()
        pin = re.search(r"REF=([a-f0-9]{40})\b", text)
        if not pin:
            raise ValueError("Missing Terminal bootstrap revision")
        api = "https://api.github.com/repos/vLLM-HUST/llm-workloads-and-benchmarks/contents/scripts/"
        external[api + "bootstrap_terminal_arm64.py?ref=" + pin[1]].add(
            "/dataset-introductions.html"
        )
        if failures:
            raise ValueError(failures[0])
    finally:
        await page.close()
