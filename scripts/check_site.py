"""Audit a public build or the deployed site. Never browse third-party URLs here."""

import argparse
import asyncio
import hashlib
import json
import os
import threading
from collections import defaultdict
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urldefrag, urlsplit

import site_rules as policy
from check_external_links import PRIVATE
from build_r10_view import render as render_r10

BASE = Path(__file__).resolve().parents[1]
VIEWS = [(390, "dark", "zh"), (1440, "light", policy.DESKTOP)]
CAPTURE = r"""privateRepos => ({
  missingAccess: [...document.querySelectorAll('a[href]')].filter(link => {
    const url = new URL(link.href, document.baseURI);
    const parts = url.pathname.split('/').filter(Boolean);
    const slug = parts.slice(0, 2).join('/').toLowerCase().replace(/\.git$/, '');
    const restricted = url.hostname === 'github.com' && (privateRepos.includes(slug)
      || (parts[2] === 'issues' && parts[3] === 'new'))
      || ['coder-9443.sage.org.ai','coder-9450.sage.org.ai'].includes(url.hostname);
    const note = link.dataset.signInNote;
    return restricted ? !note || link.getAttribute('aria-description') !== note
      || !getComputedStyle(link, '::after').content.includes(note) : !!note;
  }).length,
  evidence: [...document.querySelectorAll('a[href]')].filter(link => {
    const url = new URL(link.href, document.baseURI);
    const slug = url.pathname.split('/').filter(Boolean).slice(0, 2).join('/').toLowerCase();
    return url.hostname === 'github.com' && privateRepos.includes(slug.replace(/\.git$/, ''));
  }).map(link => [link.href.split('#')[0], link.nextElementSibling?.matches('a.public-evidence-link')
    ? link.nextElementSibling.href : null]),
  title: document.title, language: document.documentElement.lang,
  text: document.body.innerText.trim().length,
  overflow: document.documentElement.scrollWidth - innerWidth,
  anchors: [...document.querySelectorAll('[id],a[name]')].map(n => n.id || n.name),
  urls: [...new Set([...document.querySelectorAll(
    'a[href],area[href],script[src],img[src],iframe[src],source[src],video[src],audio[src],link[rel=stylesheet][href],link[rel=icon][href]'
  )].map(n => new URL(n.getAttribute('href') ?? n.getAttribute('src'), document.baseURI).href))],
  placeholder: document.documentElement.innerHTML.includes('G-'+'XXXXXXXXXX')
})"""


class PreviewServer(ThreadingHTTPServer):
    # Four browser tabs can open more concurrent sockets than the default
    # listen queue on Windows. Refusing these looks like broken static assets.
    request_queue_size = 128


class Quiet(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def list_directory(self, path):
        self.send_error(404)


@contextmanager
def server(root):
    if root is None:
        yield policy.ORIGIN
        return
    handler = partial(Quiet, directory=str(root))
    with PreviewServer(("127.0.0.1", 0), handler) as httpd:
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{httpd.server_port}"
        finally:
            httpd.shutdown()
            thread.join()


def key(path):
    return unquote(path + ("index.html" if path.endswith("/") else ""))


def classify(url, base):
    parsed = urlsplit(url)
    if parsed.scheme in {"mailto", "tel", "blob", "data"}:
        return "skip", ""
    if (
        not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
    ):
        raise ValueError("invalid URL or embedded credentials")
    if (parsed.scheme, parsed.netloc) in {
        (urlsplit(base).scheme, urlsplit(base).netloc),
        ("https", urlsplit(policy.ORIGIN).netloc),
    }:
        return "local", key(parsed.path)
    if parsed.scheme != "https":
        raise ValueError("non-HTTPS link")
    if any(
        k.lower()
        in {
            "token",
            "access_token",
            "signature",
            "sig",
            "key",
            "api_key",
            "x-amz-signature",
            "x-goog-signature",
            "authorization",
        }
        for k, _ in parse_qsl(parsed.query)
    ):
        raise ValueError("signed or credential-bearing external URL")
    return "external", urldefrag(url).url


def entries(root):
    declared = policy.entries(BASE)
    if len(declared) < policy.MIN_PAGES:
        raise ValueError(f"only {len(declared)} source pages; review deletions")
    if root:
        built = {"/" + p.relative_to(root).as_posix() for p in root.rglob("*.html")}
        if missing := declared - built:
            raise ValueError(f"Build omitted {sorted(missing)}")
        if hidden := built & policy.RETIRED:
            raise ValueError(f"Retired pages in build: {sorted(hidden)}")
        declared |= built - {"/404.html"}
    return declared


async def verify_r10(client, live):
    """Independently check the immutable source and the exact downloadable copy."""
    source = await client.get(policy.R10_PATH, max_redirects=0)
    download = await client.get(policy.R10_DOWNLOAD, max_redirects=0)
    if source.status != 200 or download.status != 200:
        raise ValueError("R10 source or download missing")
    body, original = await source.body(), await download.body()
    return verify_archive_bytes(body, original, live)


def verify_archive_bytes(body, original, live):
    source_hash = policy.report_digest(body, live=live)
    download_hash = hashlib.sha256(original).hexdigest()
    if source_hash != policy.R10_HASH or download_hash != policy.R10_HASH:
        raise ValueError("frozen R10 report digest mismatch")
    return {
        "source": policy.R10_PATH,
        "response_sha256": hashlib.sha256(body).hexdigest(),
        "source_sha256": source_hash,
        "download": policy.R10_DOWNLOAD,
        "download_sha256": download_hash,
        "original_bytes": len(original),
        "reader": policy.R10_VIEW,
    }, render_r10(original)


async def audit(args, base):
    from playwright.async_api import Error as BrowserError
    from playwright.async_api import async_playwright

    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    pages = entries(args.root)
    errors = []
    reports = []
    internal = defaultdict(set)
    external = defaultdict(set)
    identifiers = {}
    assets = defaultdict(set)
    dynamic = set()
    semaphore = asyncio.Semaphore(4)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            executable_path=args.browser, args=["--no-proxy-server"]
        )
        client = await pw.request.new_context(base_url=base, timeout=18000)
        if not args.root:
            pages.update(await policy.live_pages(client))
            pages.add(policy.R10_VIEW)
        if not {policy.R10_PATH, policy.R10_VIEW} <= pages:
            errors.append("Missing R10 archive or reading view in inventory")
        # Check source and download as evidence. Only the generated view is a UI.
        pages.discard(policy.R10_PATH)
        archive, expected_reader = {}, b""
        try:
            archive, expected_reader = await verify_r10(client, not args.root)
        except (BrowserError, OSError, ValueError) as e:
            errors.append(f"R10 archive: {str(e)[:200]}")

        async def isolate(route):
            url = urlsplit(route.request.url)
            if (url.scheme, url.netloc) == (
                urlsplit(base).scheme,
                urlsplit(base).netloc,
            ):
                await route.continue_()
            else:
                # External network health belongs to the scheduled, bounded probe.
                await route.fulfill(status=204)

        async def visit(name, context, width, lang):
            async with semaphore:
                page = await context.new_page()
                failures = []
                record = {
                    "path": name,
                    "width": width,
                    "lang": lang,
                    "errors": failures,
                }
                reports.append(record)
                page.on("pageerror", lambda e: failures.append(str(e)[:220]))

                def failed(req):
                    if req.failure != "net::ERR_ABORTED" and req.url.startswith(
                        base + "/"
                    ):
                        failures.append(f"{req.failure}: {urlsplit(req.url).path}")

                def response(res):
                    if res.status >= 400 and res.url.startswith(base + "/"):
                        failures.append(f"{res.status}: {urlsplit(res.url).path}")

                page.on("requestfailed", failed)
                page.on("response", response)
                try:
                    route = policy.route(name)
                    res = await page.goto(
                        base + route, wait_until="domcontentloaded", timeout=50000
                    )
                    if not res or res.status != 200:
                        raise ValueError(f"HTTP {res.status if res else 'no response'}")
                    record["status"] = res.status
                    await page.wait_for_load_state("networkidle", timeout=55000)
                    await policy.ready(page, name, lang)
                    await page.evaluate("document.fonts.ready.then(()=>true)")
                    if name == "/reproduce.html":
                        download = page.locator("#kit-download")
                        await download.wait_for(state="visible", timeout=12000)
                        target = await download.get_attribute("href")
                        if not target or target != await page.locator(
                            "#kit-alt"
                        ).get_attribute("href"):
                            failures.append("inconsistent offline package links")
                        elif lang == "zh":
                            async with page.expect_download(timeout=60000) as result:
                                await download.click()
                            archive = await result.value
                            path = await archive.path()
                            digest = hashlib.sha256(path.read_bytes()).hexdigest()
                            if (
                                not target.endswith("?sha256=" + digest)
                                or digest
                                not in await page.locator("#kit-hash").inner_text()
                            ):
                                failures.append(
                                    "downloaded ZIP does not match its digest"
                                )
                            await archive.delete()
                    state = await page.evaluate(CAPTURE, sorted(PRIVATE))
                    for source, alternate in state["evidence"]:
                        key = hashlib.sha256(source.encode()).hexdigest()
                        if alternate != f"{base}/reproduce.html?ref={key}":
                            failures.append(
                                "missing or mismatched public evidence link"
                            )
                    if state["missingAccess"]:
                        failures.append(
                            f"missing or stale access labels on {state['missingAccess']} links"
                        )
                    record.update(
                        title=state["title"],
                        landed=urlsplit(page.url).path,
                        overflow=state["overflow"],
                        targets=len(state["urls"]),
                    )
                    if (
                        not state["title"].strip()
                        or not state["text"]
                        or state["placeholder"]
                    ):
                        failures.append(
                            "missing title, empty page or placeholder analytics"
                        )
                    if name == policy.R10_VIEW:
                        body = await res.body()
                        record["response_sha256"] = hashlib.sha256(body).hexdigest()
                        record["reader_sha256"] = policy.report_digest(
                            body, live=not args.root, size=len(expected_reader)
                        )
                        if (
                            not expected_reader
                            or record["reader_sha256"]
                            != hashlib.sha256(expected_reader).hexdigest()
                        ):
                            failures.append(
                                "R10 reading copy does not match the frozen source"
                            )
                    if state["overflow"] > 1:
                        failures.append(f"horizontal overflow {state['overflow']}px")
                    if not policy.language_ok(name, state["language"], lang):
                        failures.append(f"unexpected language {state['language']}")
                    if not page.url.startswith(base + "/"):
                        failures.append("page navigated off site")
                    identifiers[name, width] = set(state["anchors"])
                    for url in state["urls"]:
                        try:
                            kind, target = classify(url, base)
                            if kind == "external":
                                external[target].add(name)
                            elif kind == "local":
                                part = urlsplit(url)
                                if target in pages:
                                    if part.fragment:
                                        internal[
                                            target,
                                            unquote(part.fragment),
                                            part.query,
                                            width,
                                        ].add(name)
                                else:
                                    assets[target].add(name)
                        except ValueError as e:
                            failures.append(str(e))
                except (BrowserError, ValueError, AssertionError, OSError) as e:
                    failures.append(str(e)[:350])
                finally:
                    await page.close()
                errors.extend(f"{name} ({width}): {m}" for m in failures)

        contexts = []
        work = []
        for width, theme, lang in VIEWS:
            ctx = await browser.new_context(
                viewport={"width": width, "height": 915},
                locale="zh-CN" if lang == "zh" else "en-US",
                color_scheme=theme,
                service_workers="block",
            )
            await ctx.route("**/*", isolate)
            await ctx.add_init_script(
                "localStorage.setItem('vllm-hust_lang', '" + lang + "')"
            )
            contexts.append(ctx)
            work.extend(visit(name, ctx, width, lang) for name in sorted(pages))
        narrow = await browser.new_context(
            viewport={"width": 320, "height": 760},
            locale="zh-CN",
            service_workers="block",
        )
        await narrow.route("**/*", isolate)
        work.append(visit(policy.R10_VIEW, narrow, 320, "zh"))
        await asyncio.gather(*work)
        for (target, anchor, query, width), sources in internal.items():
            if anchor in identifiers.get((target, width), set()):
                continue
            if policy.dynamic(target, anchor, query):
                dynamic.add((target, anchor, query))
            else:
                errors.append(
                    f"Missing fragment {target}#{anchor} ({width}) from {sorted(sources)}"
                )
        try:
            await policy.routes(contexts[-1], base, dynamic, external)
        except (BrowserError, ValueError, AssertionError, OSError) as e:
            errors.append(f"Deep link: {str(e)[:420]}")

        async def check_asset(path):
            async with semaphore:
                try:
                    if path.startswith("//") or "\\" in path or ".." in path.split("/"):
                        raise ValueError("invalid path")
                    if args.root:
                        dest = (args.root / path.lstrip("/")).resolve()
                        if (
                            dest.is_relative_to(args.root)
                            and dest.is_file()
                            and dest.stat().st_size
                        ):
                            return
                        raise ValueError("file missing or empty")
                    resp = await client.head(base + path, max_redirects=0)
                    if resp.status == 200 and resp.headers.get("content-length") != "0":
                        return
                    raise ValueError(f"HTTP {resp.status}")
                except (BrowserError, ValueError, AssertionError, OSError) as e:
                    errors.append(
                        f"Asset {path} from {sorted(assets[path])}: {str(e)[:160]}"
                    )

        await asyncio.gather(*(check_asset(path) for path in assets))
        if not args.root:
            for path in sorted(policy.RETIRED):
                try:
                    if (await client.head(base + path, max_redirects=0)).status not in (
                        404,
                        410,
                    ):
                        errors.append(f"Expected retired URL {path} to remain offline")
                except (BrowserError, ValueError, AssertionError, OSError) as e:
                    errors.append(f"{path}: {str(e)[:160]}")
        await client.dispose()
        await browser.close()
    if not external or len(reports) != len(pages) * len(VIEWS) + 1:
        errors.append("Incomplete page or link inventory")

    def index(items):
        return {k: sorted(v) for k, v in sorted(items.items())}

    reports.sort(key=lambda r: (r["path"], r["width"]))
    counts = f"{len(pages)} pages, {len(reports)} views, {len(assets)} assets, {len(external)} external URLs, {len(errors)} errors"
    print(counts)
    report = {
        "summary": counts,
        "archive": archive,
        "pages": reports,
        "assets": index(assets),
        "routes": sorted(dynamic),
        "errors": errors,
    }
    for filename, data in (
        ("pages.json", report),
        ("links.json", {"links": index(external)}),
    ):
        (out / filename).write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8"
        )
    await asyncio.to_thread(write_summary, counts)
    for error in errors[:25]:
        print("FAIL: " + error.replace("\n", " ")[:450])
    return int(bool(errors))


def write_summary(counts):
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as f:
            f.write("### Rendered pages\n\n" + counts + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--root", type=Path, help="built public directory")
    source.add_argument("--live", action="store_true", help="check production")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--browser", help="optional local Chromium executable")
    args = parser.parse_args()
    if args.root:
        args.root = args.root.resolve(strict=True)
    with server(args.root) as origin:
        raise SystemExit(asyncio.run(audit(args, origin)))
