"""Probe a rendered public site's external links without downloading large assets."""

import argparse
import hashlib
import http.client
import ipaddress
import json
import os
import re
import socket
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REDIRECTS = {301, 302, 303, 307, 308}
PINNED = re.compile(
    r"https://github\.com/([\w.-]+/[\w.-]+)/(blob|tree)/([0-9a-f]{40})/(.+)", re.ASCII
)
DOWNLOADS = (".pdf", ".zip", ".whl", ".tar.gz", ".json", ".py", ".txt", ".sha256")
NETWORK = (OSError, http.client.HTTPException)


def restricted_repos():
    # Only repositories explicitly marked in the web UI may return a private 404.
    site = ROOT / "assets/site.js"
    if not site.is_file():
        return set()
    table = re.search(
        r"const SIGN_IN_REQUIRED = new Set\(\[(.*?)\]\)",
        site.read_text(encoding="utf-8"),
        re.DOTALL,
    )
    return set(re.findall(r"'([\w.-]+/[\w.-]+)'", table[1])) if table else set()


PRIVATE = restricted_repos()


def parse(url):
    if any(c.isspace() or ord(c) < 32 or c == "\\" for c in url):
        raise ValueError("invalid characters")
    u = urlsplit(url)
    if (
        u.scheme not in ("https", "http")
        or not u.hostname
        or "@" in u.netloc
        or "%" in u.netloc
        or u.port not in (None, 443 if u.scheme == "https" else 80)
    ):
        raise ValueError("invalid URL or nonstandard port")
    return u


def display(url):
    # Never log a signed redirect, credentials, query string, or fragment.
    try:
        u = parse(url)
        return u._replace(query="", fragment="").geturl()
    except ValueError:
        return "[invalid URL]"


def public_socket(address, timeout, source_address):
    # Resolve once per hop and connect to a validated numeric IP, retaining TLS/SNI.
    hosts = socket.getaddrinfo(*address, type=socket.SOCK_STREAM)
    if not hosts:
        raise socket.gaierror("no addresses")
    for *_, addr in hosts:
        ip = ipaddress.ip_address(addr[0])
        if not ip.is_global or ip.is_multicast or ip.is_loopback or ip.is_link_local:
            raise ValueError("non-public destination")
    dest = next((v for v in hosts if v[0] == socket.AF_INET), hosts[0])
    return socket.create_connection(dest[-1][:2], timeout, source_address)


def request(url, method="GET", *, api=None):
    u = parse(url)
    cls = (
        http.client.HTTPSConnection
        if u.scheme == "https"
        else http.client.HTTPConnection
    )
    conn = cls(u.hostname, timeout=12)
    conn._create_connection = public_socket
    headers = {"User-Agent": "Public-site-link-audit/1.0"}
    if api:
        if u.scheme != "https" or u.hostname != "api.github.com":
            raise ValueError("unexpected API host")
        if token := os.environ.get(
            "EXTERNAL_GITHUB_TOKEN" if api == "private" else "GITHUB_TOKEN"
        ):
            headers["Authorization"] = "Bearer " + token
    elif (
        u.hostname == "api.github.com"
        and "/contents/" in u.path
        and u.path.endswith(".py")
    ):
        headers["Accept"] = "application/vnd.github.raw+json"
    path = quote(u.path or "/", safe="/:@!$&'()*+,;=-._~%")
    if u.query:
        path += "?" + quote(u.query, safe="!$&'()*+,;=:/?@-._~%")
    try:
        conn.request(method, path, headers=headers)
        response = conn.getresponse()
        body = b""
        if method == "GET" and response.status in (200, 206):
            body = response.read(16_000_000 if api else 512)
        return (
            response.status,
            response.getheader("Location"),
            response.getheader("Content-Type", "").lower(),
            body,
        )
    finally:
        conn.close()


def canonical(url):
    return re.sub(
        r"^https://github\.com/vllm-hust/vllm-hust-benchmark(?=/|$)",
        "https://github.com/vLLM-HUST/llm-workloads-and-benchmarks",
        url,
        flags=re.IGNORECASE,
    )


def tree_checks(urls, send=request):
    """One Git tree per heavily reused revision. Fall back to HTTP on partial trees."""
    grouped = defaultdict(list)
    for url in urls:
        if match := PINNED.fullmatch(canonical(url)):
            repo, kind, sha, path = match.groups()
            if repo.lower() not in PRIVATE and "?" not in path and ".." not in repo:
                grouped[repo, sha].append((url, kind, unquote(path).rstrip("/")))
    results = {}
    for (repo, sha), links in grouped.items():
        if len(links) < 8:
            continue
        try:
            code, _, _, raw = send(
                f"https://api.github.com/repos/{repo}/git/trees/{sha}?recursive=1",
                api="tree",
            )
            if code != 200:
                continue
            data = json.loads(raw)
            entries = {e["path"]: e["type"] for e in data["tree"]}
            for url, kind, path in links:
                if entries.get(path) == kind:
                    results[url] = ("ok", "Git tree at pinned revision")
                elif not data.get("truncated", True):
                    results[url] = (
                        "broken",
                        "path missing or wrong type in pinned Git tree",
                    )
        except NETWORK + (KeyError, ValueError):
            continue
    return results


def private_target(url, repo, send):
    """Use only fixed GitHub API routes, never send secrets to HTML or redirects."""
    base = f"https://api.github.com/repos/{repo}"
    parts = url.path.strip("/").split("/")[2:]
    if not all(
        re.fullmatch(r"[\w.+-]+", p, re.ASCII) and p not in (".", "..") for p in parts
    ):
        return "restricted", "unsupported private URL"
    asset = None
    if not parts:
        endpoint = ""
    elif len(parts) >= 3 and parts[0] in ("blob", "tree"):
        endpoint = "/contents/" + "/".join(parts[2:]) + "?ref=" + quote(parts[1])
    elif len(parts) == 2 and parts[0] in ("issues", "pull") and parts[1].isdigit():
        endpoint = "/issues/" + parts[1]
    elif len(parts) == 3 and parts[:2] == ["releases", "tag"]:
        endpoint = "/releases/tags/" + parts[2]
    elif len(parts) == 4 and parts[:2] == ["releases", "download"]:
        endpoint = "/releases/tags/" + parts[2]
        asset = parts[3]
    else:
        return "restricted", "unsupported private route"
    code, _, _, data = send(base + endpoint, api="private")
    # A private repository without access also returns a 404.
    if code == 404 and endpoint and send(base, api="private")[0] == 200:
        return "broken", "missing target in accessible private repository"
    if code != 200:
        status = "restricted" if code in (401, 403, 404) else "retry"
        return status, f"GitHub API {code}"
    if asset:
        try:
            items = json.loads(data)["assets"]
        except (ValueError, KeyError, TypeError):
            return "retry", "incomplete release response"
        if not any(
            item["name"] == asset and item["state"] == "uploaded" for item in items
        ):
            return "broken", "missing private release asset"
    return "ok", "private GitHub API metadata (authorization required)"


def probe(url, send=request):
    url = canonical(url)
    start = parse(url)
    repo = "/".join(start.path.strip("/").lower().split("/")[:2])
    private = start.hostname == "github.com" and repo in PRIVATE
    if private and os.environ.get("EXTERNAL_GITHUB_TOKEN"):
        return private_target(start, repo, send)
    path = start.path.lower()
    asset = (path.endswith(DOWNLOADS) or "/releases/download/" in path) and not (
        start.hostname == "github.com" and "/blob/" in path
    )
    method = "GET" if asset else "HEAD"
    for _ in range(7):
        code, location, mime, body = send(url, method)
        if method == "HEAD" and code >= 400:
            code, location, mime, body = send(url, "GET")
        if code in REDIRECTS:
            if not location:
                return "broken", "redirect without Location"
            nxt = urljoin(url, location)
            if parse(url).scheme == "https" and parse(nxt).scheme != "https":
                return "broken", "HTTPS downgrade"
            url = nxt
            continue
        if code in (404, 410):
            if code == 404 and private:
                return "restricted", "known private repository, path not verified"
            return "broken", f"HTTP {code}"
        if code in (401, 403, 451):
            return "restricted" if private else "blocked", f"HTTP {code}"
        if code not in (200, 206):
            return "retry", f"HTTP {code}"
        if asset:
            if not body:
                return "retry", "empty download"
            if "html" in mime or body.lstrip().lower().startswith(
                (b"<html", b"<!doctype html")
            ):
                return "broken", "download returned HTML"
            if (
                path.endswith(".py")
                and "/bootstrap_" in path
                and not body.startswith(b"#!")
            ):
                return "broken", "unexpected bootstrap source"
            if path.endswith(".pdf") and b"%PDF-" not in body:
                return "broken", "missing PDF signature"
            if path.endswith((".whl", ".zip")) and not body.startswith(b"PK"):
                return "broken", "missing ZIP signature"
        if parse(url).path.rstrip("/").endswith(("/login", "/signin")):
            return "restricted", "login page, access not verified"
        return "ok", f"HTTP {code}"
    return "broken", "too many redirects"


def check(url, send=request, pause=time.sleep):
    for attempt in range(2):
        try:
            status, reason = probe(url, send)
        except NETWORK as e:
            status, reason = "retry", type(e).__name__
        except ValueError:
            return "broken", "invalid or non-public URL"
        if status in ("ok", "restricted") or attempt:
            return status, reason
        pause(2 if status == "retry" else 0.5)


def download_results(receipts, files):
    """Only use exact, pinned URLs checked by this run's download step."""
    pins = {url: digest for url, _, digest in files}
    verified = {}
    for row in receipts:
        url = row["url"]
        if url not in pins:
            continue
        if url in verified:
            raise ValueError("duplicate download receipt")
        if row["status"] == "ok" and row["result"] == pins[url]:
            verified[url] = ("ok", "SHA-256 matched pinned download")
        elif row["status"] == "retry":
            verified[url] = ("retry", "download verification pending")
        else:
            verified[url] = ("broken", "pinned download verification failed")
    return verified


def audit(links, downloads=None):
    normalized = defaultdict(set)
    if not isinstance(links, dict):
        raise TypeError("missing inventory")
    for url, sources in links.items():
        if (
            not isinstance(sources, list)
            or not sources
            or not all(isinstance(s, str) for s in sources)
        ):
            raise ValueError("invalid sources")
        normalized[url.split("#", 1)[0]].update(
            display(s) if "://" in s else s.split("?", 1)[0].split("#", 1)[0]
            for s in sources
        )
    checked = {
        url: result for url, result in (downloads or {}).items() if url in normalized
    }
    checked.update(tree_checks(normalized.keys() - checked.keys()))
    remaining = sorted(normalized.keys() - checked.keys())
    with ThreadPoolExecutor(max_workers=5) as pool:
        checked.update(zip(remaining, pool.map(check, remaining)))
    results = []
    for url, sources in sorted(normalized.items()):
        status, reason = checked[url]
        results.append(
            {
                "url": display(url),
                "url_id": hashlib.sha256(url.encode()).hexdigest()[:12],
                "sources": sorted(sources),
                "status": status,
                "reason": reason,
            }
        )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument(
        "--downloads", type=Path, help="Fresh download report from this job"
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    results = []
    error = None
    try:
        links = json.loads(args.input.read_text(encoding="utf-8"))["links"]
        downloads = {}
        if args.downloads:
            from check_downloads import FILES

            downloads = download_results(
                json.loads(args.downloads.read_text(encoding="utf-8")), FILES
            )
        results = audit(links, downloads)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        error = type(exc).__name__
    counts = Counter(r["status"] for r in results)
    summary = {s: counts[s] for s in ("ok", "broken", "restricted", "blocked", "retry")}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(
            {"summary": summary, "results": results, "error": error},
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    report = "External links — " + ", ".join(f"{k}: {v}" for k, v in summary.items())
    print(report)
    if dest := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(dest, "a", encoding="utf-8") as f:
            f.write(
                f"### {report}\n\nOnly OK means verified. See the external link artifact for source pages and reasons.\n"
            )
    if error or not counts["ok"]:
        print(
            "::error::No external links verified. Check inventory, network and report."
        )
        return 1
    if counts["restricted"] + counts["blocked"] + counts["retry"]:
        print("::warning::Some destinations could not be verified. " + report)
    if counts["broken"]:
        print(
            "::error::Confirmed broken or unsafe links. See the external link artifact."
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
