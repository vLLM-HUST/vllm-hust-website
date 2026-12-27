"""Guard against treating a publisher challenge as proof of a valid citation."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_publication.py"
spec = importlib.util.spec_from_file_location("publication", SCRIPT)
pub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pub)


def metadata():
    return {
        "status": "ok",
        "message-type": "work",
        "message": {
            "DOI": "10.1109/tpds.2026.3662253",
            "URL": "https://doi.org/10.1109/tpds.2026.3662253",
            "type": "journal-article",
            "publisher": "Institute of Electrical and Electronics Engineers (IEEE)",
            "title": [
                "ComStar: Compression-Aware Stream Query for Heterogeneous Hybrid Architecture"
            ],
            "container-title": [
                "IEEE Transactions on Parallel and Distributed Systems"
            ],
            "volume": "37",
            "issue": "4",
            "page": "948-965",
            "published": {"date-parts": [[2026, 4]]},
            "resource": {
                "primary": {"URL": "https://ieeexplore.ieee.org/document/11373407/"}
            },
        },
    }


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.responses = {
            pub.DOI_URL: (302, pub.IEEE_URL, "text/html", b""),
            pub.CROSSREF_URL: (
                200,
                None,
                "application/json",
                json.dumps(metadata()).encode(),
            ),
            pub.IEEE_URL: (202, None, "text/html; charset=utf-8", b""),
        }

    def send(self, url, method):
        self.assertEqual(method, "GET")
        self.calls.append(url)
        return self.responses[url]

    def test_report_exactly_what_was_verified(self):
        status, reason = pub.verify_comstar(self.send)
        self.assertEqual(status, "ok")
        self.assertIn("HTTP 202", reason)
        self.assertIn("restricted", reason)
        self.assertIn("not verified", reason)
        self.assertEqual(self.calls, [pub.DOI_URL, pub.CROSSREF_URL, pub.IEEE_URL])
        self.responses[pub.IEEE_URL] = (200, None, "text/html", b"<html>")
        self.assertEqual(pub.verify_comstar(self.send)[0], "ok")

    def test_only_the_exact_doi_uses_bibliographic_verification(self):
        spec = importlib.util.spec_from_file_location(
            "external_publication_test", SCRIPT.with_name("check_external_links.py")
        )
        audit = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(SCRIPT.parent))
        try:
            spec.loader.exec_module(audit)
        finally:
            sys.path.pop(0)

        self.assertEqual(audit.probe(pub.DOI_URL, self.send)[0], "ok")
        for url in (pub.DOI_URL + "?new", pub.DOI_URL[:-1] + "4", pub.IEEE_URL):

            def pending(target, method, expected=url):
                self.assertEqual(target, expected)
                return 202, None, "text/html", b""

            self.assertEqual(audit.probe(url, pending)[0], "retry")

    def test_never_follow_a_changed_doi_target(self):
        for location in (
            None,
            "http://ieeexplore.ieee.org/document/11373407/",
            pub.IEEE_URL + "other",
            "https://example.org/",
        ):
            self.calls.clear()
            self.responses[pub.DOI_URL] = (302, location, "text/html", b"")
            self.assertEqual(pub.verify_comstar(self.send)[0], "broken")
            self.assertEqual(self.calls, [pub.DOI_URL])

    def test_metadata_mismatch_cannot_be_hidden_by_publisher_challenge(self):
        for field in metadata()["message"]:
            with self.subTest(field=field):
                data = metadata()
                data["message"][field] = {
                    "published": {"date-parts": [[2025, 4]]},
                    "resource": {"primary": {"URL": "https://example.org/"}},
                }.get(field, "different")
                self.responses[pub.CROSSREF_URL] = (
                    200,
                    None,
                    "application/json",
                    json.dumps(data).encode(),
                )
                self.assertEqual(pub.verify_comstar(self.send)[0], "broken")
        self.assertNotIn(pub.IEEE_URL, self.calls)

    def test_http_errors_are_not_successes(self):
        for url in self.responses:
            normal = self.responses[url]
            for code, expected in [
                (404, "broken"),
                (410, "broken"),
                (403, "blocked"),
                (429, "retry"),
                (503, "retry"),
            ]:
                with self.subTest(url=url, code=code):
                    self.responses[url] = (code, None, "text/html", b"")
                    self.assertEqual(pub.verify_comstar(self.send)[0], expected)
            self.responses[url] = normal

    def test_incomplete_records_and_unexpected_responses_stay_unverified(self):
        for url, code, mime, body in (
            (pub.CROSSREF_URL, 200, "application/json", b'{"status":"ok"'),
            (pub.CROSSREF_URL, 200, "application/json", b"{}"),
            (pub.CROSSREF_URL, 200, "text/html", b"<html>"),
            (pub.CROSSREF_URL, 202, "text/html", b""),
            (pub.DOI_URL, 202, "text/html", b""),
            (pub.IEEE_URL, 202, "application/json", b"{}"),
            (pub.IEEE_URL, 200, "text/html", b""),
        ):
            normal = self.responses[url]
            self.responses[url] = (code, None, mime, body)
            self.assertEqual(pub.verify_comstar(self.send)[0], "retry")
            self.responses[url] = normal
