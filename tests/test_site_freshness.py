"""Exercise production source plus single-fault variants without network access."""

import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
guard = runpy.run_path(str(ROOT / "scripts/check_site_freshness.py"))
check = guard["check"]


class SiteFreshnessTests(unittest.TestCase):
    def test_current_sources(self):
        for path in guard["REQUIRED"]:
            with self.subTest(path=path):
                self.assertEqual(
                    check(path, (ROOT / path).read_text(encoding="utf-8")), []
                )

    def test_history_and_plans_are_allowed(self):
        text = "R9 2026.11.19.9.post1 · R11.1 离线工具 · R12 尚未发布 · R12 will compare two replicas"
        self.assertEqual(check("history", text), [])

    def test_no_premature_promotion(self):
        for claim in (
            "R12 已正式发布",
            "R12 has been released",
            "R11.1 推理引擎",
            "推理稳定版为 R11.1",
            "R10 is stable for inference",
        ):
            with self.subTest(claim=claim):
                self.assertTrue(check("current", claim))

    def test_rejects_placeholders_without_echoing_lines(self):
        issues = check("current", "Heading\nG-XXXXXXXXXX do-not-echo")
        self.assertEqual(issues, ["current:2: placeholder analytics ID"])

    def reject_edits(self, path, edits):
        source = (ROOT / path).read_text(encoding="utf-8")
        for before, after in edits:
            with self.subTest(path=path, before=before):
                changed = source.replace(before, after)
                self.assertNotEqual(source, changed)
                self.assertTrue(check(path, changed))

    def test_rejects_retired_hosts(self):
        for host in (
            "https://coder.sage.org.ai:9450/login",
            "https://coder-9443.sage.org.ai/swe-bench-pro-artifacts",
            "https://shuhaozhangtony.github.io/publications.html",
        ):
            with self.subTest(host=host):
                self.assertTrue(check("current", host))

    def test_download_identity_and_failure_handling(self):
        self.reject_edits(
            "assets/dataset-entrypoints.js",
            [
                (guard["TERMINAL_REF"], "main"),
                (guard["TERMINAL_SHA"], "0" * 64),
                ("application/vnd.github.raw+json", "application/json"),
                ("sha256sum --check &&", "sha256sum --check"),
                ("$BASE/$REV/runtime.tar.gz", "$BASE/latest/runtime.tar.gz"),
            ],
        )

    def test_plugin_docs_and_installation_share_one_commit(self):
        self.reject_edits(
            "assets/plugins-page.js",
            [
                (guard["PLUGIN_REF"], "main"),
                (guard["GUIDE"], guard["SUPERLOAD"] + "/blob/main/"),
                (".git@${superLoadCommit}", ".git"),
            ],
        )

    def test_inference_and_offline_toolkit(self):
        self.reject_edits(
            "engine.html",
            [
                ("--engine-version " + guard["ENGINE"], "--engine-version latest"),
                (
                    guard["TOOLKIT"],
                    "https://github.com/DeepLinkNext/DLEngine/releases/latest",
                ),
            ],
        )
