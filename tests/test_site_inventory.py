"""Link inventory and failure-mode tests (Chromium is only needed for the sweep)."""

import hashlib
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path


def load():
    scripts = Path(__file__).resolve().parents[1] / "scripts"
    spec = importlib.util.spec_from_file_location(
        "public_audit", scripts / "check_site.py"
    )
    audit = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(scripts))
    try:
        spec.loader.exec_module(audit)
    finally:
        sys.path.pop(0)
    return audit


site = load()
BASE = "http://127.0.0.1:8888"


class InventoryTests(unittest.TestCase):
    def test_resolve_canonical_absolute_and_built_links(self):
        for origin in (BASE, site.policy.ORIGIN):
            self.assertEqual(
                site.classify(origin + "/guide/?v=5#part", BASE),
                ("local", "/guide/index.html"),
            )
            self.assertEqual(
                site.classify(origin + "/a%20b.md", BASE), ("local", "/a b.md")
            )
        self.assertEqual(
            site.classify("https://example.org/p?id=2#anchor", BASE),
            ("external", "https://example.org/p?id=2"),
        )

    def test_origin_boundaries_and_downgrades(self):
        for url in [
            "http://example.org/",
            "javascript:void(0)",
            "https://a@b.example/",
        ]:
            with self.assertRaises(ValueError):
                site.classify(url, BASE)
        self.assertEqual(
            site.classify(site.policy.ORIGIN + ".example/a", BASE)[0], "external"
        )
        self.assertEqual(site.classify("mailto:contact@example.org", BASE)[0], "skip")

    def test_missing_source_page_fails_and_new_nested_page_is_discovered(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with self.assertRaisesRegex(ValueError, "omitted"):
                site.entries(root)
            for path in site.policy.entries(site.BASE) | {"/new/nested/index.html"}:
                p = root / path.lstrip("/")
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("test page", encoding="utf8")
            self.assertIn("/new/nested/index.html", site.entries(root))
            for page in site.policy.RETIRED:
                (root / page[1:]).touch()
                with self.assertRaisesRegex(ValueError, "Retired"):
                    site.entries(root)

    def test_unknown_fragments_do_not_become_dynamic(self):
        self.assertFalse(site.policy.dynamic("/index.html", "ghost", ""))
        self.assertFalse(site.policy.dynamic("/plugins.html", "gone", ""))
        self.assertFalse(
            site.policy.dynamic("/leaderboard-runs.html", "missing", "setting=a")
        )

    def test_only_one_production_beacon_after_the_whole_original(self):
        original = b"x" * site.policy.R10_BYTES
        expected = hashlib.sha256(original).hexdigest()
        beacon = (
            b'<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js/v'
            + b"a" * 45
            + b'" integrity="sha512-'
            + b"A" * 86
            + b'==" '
            + b"data-cf-beacon='"
            + b'{"version":"2024.11.0","token":"'
            + b"b" * 32
            + b'","r":1,"spa":2}'
            + b'\' crossorigin="anonymous"></script>\n'
        )
        digest = site.policy.report_digest
        self.assertEqual(digest(original, live=False), expected)
        self.assertEqual(digest(original, live=True), expected)
        self.assertEqual(digest(original + beacon, live=True), expected)
        self.assertNotEqual(digest(original + beacon, live=False), expected)
        for changed in (
            b"!" + original[1:] + beacon,
            original[:-1] + beacon + original[-1:],
            original + beacon * 2,
            original + beacon + b"<script>bad()</script>",
            original + beacon.replace(b".com/", b".com.example.org/"),
            original + beacon.replace(b"crossorigin", b"onload"),
        ):
            self.assertNotEqual(digest(changed, live=True), expected)

    def test_reader_uses_frozen_input_and_preserves_relative_evidence(self):
        root = Path(os.environ.get("BENCHMARK_ROOT", site.BASE))
        path = root / site.policy.R10_PATH.lstrip("/")
        if not path.is_file():
            self.skipTest("run with the pinned benchmark projection")
        original = path.read_bytes()
        result = site.render_r10(original)
        with self.assertRaisesRegex(ValueError, "digest"):
            site.render_r10(original + b"!")
        directory = (".." + site.policy.R10_PATH.rsplit("/", 1)[0]).encode()
        self.assertIn(directory + b"/fixed-five.svg", result)
        self.assertIn(directory + b"/summary.json", result)
        self.assertIn(b'download="report.html"', result)
        self.assertEqual(original.count(b"<table"), result.count(b"<table"))
        record, view = site.verify_archive_bytes(original, original, False)
        self.assertEqual(record["source_sha256"], record["download_sha256"])
        self.assertEqual(view, result)

    def test_original_and_download_are_both_required(self):
        root = Path(os.environ.get("BENCHMARK_ROOT", site.BASE))
        path = root / site.policy.R10_PATH.lstrip("/")
        original = path.read_bytes() if path.is_file() else b"<style></style>"
        for left, right in [(original + b"!", original), (original, original + b"!")]:
            with self.assertRaisesRegex(ValueError, "digest"):
                site.verify_archive_bytes(left, right, False)
