"""Verify the exact small, public artifacts used by our installation instructions."""

import argparse
import hashlib
import http.client
import json
import os
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

FILES = [
    (
        "https://github.com/DeepLinkNext/DLEngine/releases/download/r8-runtime-dependencies-20261119-v1/tools-r4.tar.gz",
        850304,
        "060461e6deb35733d13e5024f3e06e5938f6f9cf7c37192a100f8cabb850cf28",  # pragma: allowlist secret - public SHA-256
    ),
    (
        "https://vllm-hust.sage.org.ai/downloads/swe-bench-pro/33efa2a4ce065bcd6d25ab387ddffd85b3826a3f/bootstrap_swe_bench_pro.py",  # pragma: allowlist secret - pinned public URL
        28233,
        "f4700673883af8447442c89193881efa314649cb949b2fdca00bf8ea88fecea9",  # pragma: allowlist secret - public SHA-256
    ),
    (
        "https://vllm-hust.sage.org.ai/downloads/swe-bench-pro/33efa2a4ce065bcd6d25ab387ddffd85b3826a3f/runtime.tar.gz",  # pragma: allowlist secret - pinned public URL
        150028,
        "fcf21b81bc91e569ab57ebb43791a0a4b7b1b8678dd5dc3487ad931c57e5e7b8",  # pragma: allowlist secret - public SHA-256
    ),
    (
        "https://vllm-hust.sage.org.ai/downloads/swe-bench-pro/crane-v0.20.3-linux-arm64.tar.gz",  # pragma: allowlist secret - pinned public URL
        14012994,
        "d2235f7779cd39c6e40f43701d2512c997409f629fb53e621ede0d57d3f995e2",  # pragma: allowlist secret - public SHA-256
    ),
    (
        "https://api.github.com/repos/vLLM-HUST/llm-workloads-and-benchmarks/contents/scripts/bootstrap_terminal_arm64.py?ref=980f89884a7036526adca2c5811fd69189c8187d",  # pragma: allowlist secret - pinned public URL
        24334,
        "5b468a8a20750148c59f0a112f4bded579bd28abcd0908bea5356c2da6a21871",  # pragma: allowlist secret - public SHA-256
    ),
]


class ReleaseRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parts = urlsplit(newurl)
        if parts.scheme != "https" or parts.hostname not in {
            "github.com",
            "release-assets.githubusercontent.com",
        }:
            raise ValueError("unexpected download redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download_request(url, token=None):
    parts = urlsplit(url)
    use_api = (
        parts.scheme == "https"
        and parts.netloc == "api.github.com"
        and any(url == pinned for pinned, _, _ in FILES)
    )
    req = Request(
        url,
        headers={
            "Accept": "application/vnd.github.raw+json" if use_api else "*/*",
            "User-Agent": "Site-release-verifier",
        },
    )
    # This is the ephemeral read-only workflow credential, never a cross-repository secret.
    if use_api and token:
        req.add_unredirected_header("Authorization", "Bearer " + token)
    return req


def verify(url, size, digest):
    req = download_request(url, os.getenv("GITHUB_TOKEN"))
    with build_opener(ReleaseRedirect()).open(req, timeout=45) as resp:
        if resp.status != 200:
            return "retry", f"HTTP {resp.status}"
        actual = hashlib.sha256(resp.read(size + 1)).hexdigest()
        if actual != digest:
            return "broken", "SHA-256 mismatch: " + actual
        return "ok", actual


def check(url, size, digest):
    for attempt in range(3):
        try:
            status, reason = verify(url, size, digest)
        except HTTPError as e:
            status, reason = (
                ("broken" if e.code in {404, 410} else "retry"),
                f"HTTP {e.code}",
            )
        except (OSError, http.client.HTTPException) as e:
            status, reason = "retry", type(e).__name__
        except ValueError as e:
            status, reason = "broken", str(e)
        if status == "ok" or attempt == 2:
            return {"url": url, "status": status, "result": reason}
        time.sleep(2 + attempt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    results = [check(*f) for f in FILES]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2), encoding="utf8")
    for item in results:
        if item["status"] != "ok":
            print(
                "::warning::Download check "
                + item["status"]
                + " "
                + item["url"]
                + " "
                + item["result"]
            )
    summary = f"Verified SHA-256 for {sum(x['status'] == 'ok' for x in results)}/{len(results)} downloads."
    print(summary)
    if dest := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(dest, "a", encoding="utf8") as f:
            f.write("### Downloads\n\n" + summary + "\n")
    raise SystemExit(
        int(
            any(x["status"] == "broken" for x in results)
            or not any(x["status"] == "ok" for x in results)
        )
    )
