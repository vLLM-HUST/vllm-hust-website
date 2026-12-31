"""Deterministic regression cases for the scheduled external URL checker."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from urllib.parse import urlencode

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_external_links.py"
spec = importlib.util.spec_from_file_location("external", SCRIPT)
audit = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(SCRIPT.parent))
try:
    spec.loader.exec_module(audit)
finally:
    sys.path.pop(0)

PAGE = "https://example.org/guide"
OK = (200, None, "text/html", b"<html>")
MISSING = (404, None, "", b"")


def reply(response):
    return lambda *_args, **_kwargs: response


class TestExternalLinks(unittest.TestCase):
    def test_authentication_gate_must_match_the_intended_destination(self):
        for source in audit.ISSUE_FORMS:

            def github(url, method, form=source):
                if url == form:
                    return (
                        302,
                        "https://github.com/login?" + urlencode({"return_to": form}),
                        "",
                        b"",
                    )
                return OK

            self.assertEqual(audit.probe(source, github)[0], "ok")
            for page in (
                "https://github.com/login",
                "https://example.org/login",
                "https://github.com/login?return_to=/other",
            ):
                self.assertEqual(
                    audit.login_entry(source, page, "text/html", b"")[0], "broken"
                )
        for url in audit.CODER_LOGINS:
            self.assertEqual(
                audit.probe(
                    url, reply((200, None, "text/html", b"<title>Coder</title>"))
                )[0],
                "ok",
            )
            self.assertEqual(audit.probe(url, reply(OK))[0], "broken")
        self.assertEqual(audit.probe(PAGE + "/login", reply(OK))[0], "restricted")

    def test_retries_and_get_fallback(self):
        methods = []
        responses = iter([(405, None, "", b""), MISSING, OK])

        def send(_url, method):
            methods.append(method)
            return next(responses)

        pauses = []
        self.assertEqual(audit.check(PAGE, send, pauses.append)[0], "ok")
        self.assertEqual(methods, ["HEAD", "GET", "HEAD"])
        self.assertEqual(len(pauses), 1)

    def test_statuses_are_distinct(self):
        for code, expected in [
            (401, "blocked"),
            (403, "blocked"),
            (404, "broken"),
            (410, "broken"),
            (429, "retry"),
            (503, "retry"),
            (202, "retry"),
        ]:
            with self.subTest(code=code):
                result = audit.check(PAGE, reply((code, None, "", b"")), lambda _: None)
                self.assertEqual(result[0], expected)

    def test_network_error_does_not_reveal_secrets(self):
        def fail(*_args):
            raise TimeoutError("not-for-output")

        result = audit.check(PAGE, fail, lambda _: None)
        self.assertEqual(result, ("retry", "TimeoutError"))
        self.assertEqual(audit.display(PAGE + "?sig=not-for-output#section"), PAGE)
        self.assertNotIn("user", audit.display("https://user@example.org/"))

    def test_unsafe_redirects_and_internal_networks(self):
        for location in (
            "http://example.net/",
            "file:///etc/hosts",
            "https://user@example.net/",
        ):
            with self.subTest(location=location):
                result = audit.check(
                    PAGE, reply((302, location, "", b"")), lambda _: None
                )
                self.assertEqual(result[0], "broken")
        for host in ("127.0.0.1", "::1", "169.254.169.254", "10.0.1.1"):
            with self.assertRaises(ValueError):
                audit.public_socket((host, 443), 0.1, None)

    def test_downloads_reject_login_html_and_bad_signatures(self):
        for path in [
            "/a.pdf",
            "/a.whl",
            "/a.zip",
            "/releases/download/v1/asset",
            "/bootstrap_terminal_arm64.py",
        ]:
            with self.subTest(path=path):
                self.assertEqual(audit.probe(PAGE + path, reply(OK))[0], "broken")
        raw = (206, None, "application/octet-stream", b"%PDF-1.7")
        self.assertEqual(audit.probe(PAGE + "/x.pdf", reply(raw))[0], "ok")
        self.assertEqual(audit.probe(PAGE + "/x.zip", reply(raw))[0], "broken")
        self.assertEqual(
            audit.probe("https://github.com/example/repo/blob/main/a.pdf", reply(OK))[
                0
            ],
            "ok",
        )

    def test_coverage_needs_public_replacements_and_each_private_repository(self):
        self.assertNotIn("vllm-hust/superload", audit.SCOPE)
        self.assertEqual(len(audit.PUBLIC_COPIES), 5)
        private = [
            {"url": "https://github.com/" + repo, "status": "ok"}
            for repo in sorted(audit.SCOPE)
        ]
        public = audit.PUBLIC_COPIES
        self.assertFalse(audit.coverage_complete(private, public))
        private += [
            {"url": private[0]["url"] + "/issues/" + str(i), "status": "ok"}
            for i in range(20)
        ]
        self.assertTrue(audit.coverage_complete(private, public))
        self.assertFalse(audit.coverage_complete(private[:1] + private[2:], public))
        for target in public:
            self.assertFalse(audit.coverage_complete(private, public - {target}))
        private[-1]["status"] = "restricted"
        self.assertFalse(audit.coverage_complete(private, public))

    def test_minimal_permissions_match_sign_in_inventory(self):
        self.assertEqual(set(audit.SCOPE), audit.PRIVATE)
        self.assertEqual(len(audit.SCOPE), sum(map(len, audit.GROUPS.values())))
        self.assertEqual(len(audit.SCOPE), 14)
        for repo, name in audit.SCOPE.items():
            self.assertEqual(
                audit.credential_group(
                    audit.parse("https://api.github.com/repos/" + repo)
                ),
                name,
            )
        for url in (
            "https://api.github.com/repos/ride-lab/sage/contents/private",
            "https://api.github.com/repos/vllm-hust/pegaflow-hust/issues/3",
            "https://api.github.com/repos/vllm-hust/pegaflow-hust/contents/../admin",
            "https://api.github.com/repos/vllm-hust/other",
            "https://untrusted.local/repos/ride-lab/sage",
        ):
            with self.assertRaises(ValueError):
                audit.credential_group(audit.parse(url))

    def test_blob_and_directory_cannot_replace_each_other(self):
        repo = "example/project"
        for kind, expected in (("tree", "ok"), ("blob", "broken")):
            url = audit.parse(f"https://github.com/{repo}/{kind}/main/folder")
            self.assertEqual(
                audit.private_target(url, repo, reply((200, None, "", b"[]")))[0],
                expected,
            )

    def test_repo_access_and_missing_file_are_separate(self):
        repo = "example/project"
        target = audit.parse(f"https://github.com/{repo}/blob/main/docs/guide.md")
        self.assertEqual(
            audit.private_target(target, repo, reply(MISSING))[0], "restricted"
        )

        def send(url, api):
            self.assertEqual(api, "private")
            self.assertTrue(
                url.startswith("https://api.github.com/repos/example/project")
            )
            return MISSING if "/contents/" in url else OK

        self.assertEqual(audit.private_target(target, repo, send)[0], "broken")
        self.assertEqual(
            audit.probe("https://github.com/example/unknown", reply(MISSING))[0],
            "broken",
        )

    def test_release_tag_without_the_requested_attachment_is_not_enough(self):
        repo = "example/project"
        target = audit.parse(
            f"https://github.com/{repo}/releases/download/v1/engine.zip"
        )
        for name, status in [("engine.zip", "ok"), ("other.zip", "broken")]:
            data = json.dumps(
                {"assets": [{"name": name, "state": "uploaded"}]}
            ).encode()
            self.assertEqual(
                audit.private_target(target, repo, reply((200, None, "", data)))[0],
                status,
            )

    def test_single_tree_query_for_pinned_blobs_and_partial_fallback(self):
        urls = [
            f"https://github.com/vLLM-HUST/vllm-hust-benchmark/blob/{'a' * 40}/{i}.md"
            for i in range(9)
        ]
        for partial in [False, True]:
            calls = []

            def send(url, api, calls=calls, partial=partial):
                calls.append(url)
                self.assertEqual(api, "tree")
                payload = {
                    "truncated": partial,
                    "tree": [{"path": "0.md", "type": "blob"}],
                }
                return 200, None, "application/json", json.dumps(payload).encode()

            results = audit.tree_checks(urls, send)
            self.assertEqual(len(calls), 1)
            self.assertIn("/llm-workloads-and-benchmarks/git/trees/", calls[0])
            self.assertEqual(results[urls[0]][0], "ok")
            if partial:
                self.assertNotIn(urls[1], results)
            else:
                self.assertEqual(results[urls[1]][0], "broken")

    def test_no_credentials_sent_to_untrusted_hosts(self):
        for url in ("https://example.org/", "http://api.github.com/"):
            with self.assertRaises(ValueError):
                audit.request(url, api="private")

    def test_public_download_credential_never_follows_a_redirect(self):
        module = importlib.util.spec_from_file_location(
            "pinned_files", SCRIPT.with_name("check_downloads.py")
        )
        pinned = importlib.util.module_from_spec(module)
        module.loader.exec_module(pinned)
        url = next(
            u for u, _, _ in pinned.FILES if u.startswith("https://api.github.com/")
        )
        req = pinned.download_request(url, "example")
        self.assertEqual(req.get_header("Authorization"), "Bearer example")
        for other in [
            url + "0",
            url.replace("https:", "http:"),
            url.replace("api.github.com", "example.org"),
            pinned.FILES[0][0],
        ]:
            self.assertFalse(
                pinned.download_request(other, "example").has_header("Authorization")
            )
        redirect = pinned.ReleaseRedirect().redirect_request(
            req,
            None,
            302,
            "Found",
            {},
            "https://release-assets.githubusercontent.com/archive",
        )
        self.assertFalse(redirect.has_header("Authorization"))
        self.assertFalse(pinned.download_request(url).has_header("Authorization"))

    def test_exact_download_receipt_supersedes_redundant_request(self):
        url = PAGE + "/report.zip?ref=fixed"
        pins = [(url, 12, "a" * 64)]
        valid = {"url": url, "status": "ok", "result": "a" * 64}
        checked = audit.download_results([valid], pins)
        result = audit.audit({url + "#readme": ["/index.html"]}, checked)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["status"], "ok")
        self.assertIn("SHA-256", result[0]["reason"])
        self.assertEqual(audit.audit({}, checked), [])
        self.assertEqual(audit.download_results([dict(valid, url=url + "2")], pins), {})
        self.assertNotIn(url + "2", checked)
        with self.assertRaises(ValueError):
            audit.download_results([valid, valid], pins)
        for change, status in [
            ({"result": "b" * 64}, "broken"),
            ({"status": "broken"}, "broken"),
            ({"status": "retry"}, "retry"),
        ]:
            receipts = audit.download_results([dict(valid, **change)], pins)
            self.assertEqual(receipts[url][0], status)

    def test_inventory_must_include_sources(self):
        with self.assertRaises(ValueError):
            audit.audit({PAGE: []})
        with self.assertRaises(TypeError):
            audit.audit([])
