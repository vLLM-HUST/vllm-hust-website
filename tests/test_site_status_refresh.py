from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "site_status", ROOT / "scripts/refresh_site_status.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
NOW = "2026-09-03T06:00:00Z"


def issue_reader(url):
    assert url.startswith(
        "https://api.github.com/repos/vLLM-HUST/llm-workloads-and-benchmarks/"
    )
    number = int(url.rsplit("/", 1)[1])
    if "/issues/" in url:
        return dict(
            number=number,
            state="closed",
            state_reason="completed",
            closed_at=NOW,
            updated_at=NOW,
        )
    return dict(
        number=number,
        state="closed",
        draft=False,
        merged_at=NOW,
        updated_at=NOW,
        html_url=f"https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/pull/{number}",
        title="Merged change",
        head={"ref": "feature"},
    )


def test_refresh_preserves_original_acceptance_and_does_not_mutate_input():
    old = json.loads((ROOT / "data/issues.json").read_text())
    before = copy.deepcopy(old)
    new = MODULE.refresh_issues(old, issue_reader, NOW)
    assert old == before
    for item, original in zip(new["issues"], old["issues"]):
        assert item["state"] == "closed"
        assert item["status"] == "completed"
        assert item["pr"]["merged_at"] == NOW
        assert item["progress_summary"] == original["progress_summary"]
        assert item["acceptance_criteria"] == original["acceptance_criteria"]
    assert new["last_updated"] == NOW
    assert new["curated_at"] == old["curated_at"]


def test_legacy_issue_source_is_read_only_and_normalized():
    old = json.loads((ROOT / "data/issues.json").read_text())
    old["source_repo"] = "vLLM-HUST/vllm-hust-benchmark"
    result = MODULE.refresh_issues(old, issue_reader, NOW)
    assert old["source_repo"] == "vLLM-HUST/vllm-hust-benchmark"
    assert result["source_repo"] == "vLLM-HUST/llm-workloads-and-benchmarks"


def test_unrelated_issue_source_rejected_before_lookup():
    old = {"source_repo": "other/llm-workloads-and-benchmarks", "issues": [{}]}
    with pytest.raises(ValueError, match="Unexpected issue source"):
        MODULE.refresh_issues(old, lambda url: pytest.fail(url), NOW)


def test_failure_does_not_replace_known_data():
    old = json.loads((ROOT / "data/issues.json").read_text())
    before = copy.deepcopy(old)

    def unavailable(url):
        raise OSError("API unavailable")

    with pytest.raises(OSError):
        MODULE.refresh_issues(old, unavailable, NOW)
    assert old == before


def repository_reader(url):
    if "pypi.org" in url:
        return {"info": {"version": "99.0"}, "urls": [{"upload_time_iso_8601": NOW}]}
    if url.endswith("/commits/main"):
        return {"sha": "a" * 40, "commit": {"committer": {"date": NOW}}}
    name = url.rsplit("/", 1)[1]
    return dict(
        full_name=f"vLLM-HUST/{name}",
        private=False,
        archived=False,
        default_branch="main",
        html_url=f"https://github.com/vLLM-HUST/{name}",
    )


def test_exact_source_identity_and_registry_approval_are_separate():
    result = MODULE.refresh_versions({}, repository_reader, NOW)
    assert len(result["packages"]) == 7
    assert sum(p["group"] == "infrastructure" for p in result["packages"]) == 4
    for pkg in result["packages"]:
        assert pkg["version"] == "main@aaaaaaaa"
        assert pkg["source_commit_url"].endswith("/commit/" + "a" * 40)
    assert result["registry"]["version"] == "99.0"
    assert result["registry"]["approved_for_current_stack"] is False


@pytest.mark.parametrize(
    "field,value",
    [
        ("private", True),
        ("archived", True),
        ("default_branch", "dev"),
        ("full_name", "other/repo"),
    ],
)
def test_noncanonical_repository_fails_closed(field, value):
    def read(url):
        result = repository_reader(url)
        if "/commits/" not in url:
            result[field] = value
        return result

    with pytest.raises(ValueError):
        MODULE.refresh_versions({}, read, NOW)


@pytest.mark.parametrize(
    "timestamp,stale",
    [
        (NOW, False),
        ("2026-08-01T00:00:00Z", True),
        ("2026-10-01T00:00:00Z", True),
        (None, True),
        ("bad", True),
    ],
)
def test_freshness(timestamp, stale):
    assert MODULE.is_stale(timestamp, NOW) is stale


def test_release_and_navigation_contract():
    from html.parser import HTMLParser

    class Elements(HTMLParser):
        def __init__(self):
            super().__init__()
            self.by_id = {}

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if "id" in attrs:
                self.by_id[attrs["id"]] = attrs

    page = Elements()
    page.feed((ROOT / "ecosystem-archive.html").read_text())
    for target in ("stack", "ecosystem", "scope-engine", "scope-ecosystem"):
        assert "hidden" not in page.by_id[target]
    assert page.by_id["runtime-disclosure"]["aria-controls"] == "runtime-list"
    assert "[0.3.7] - 2026-09-03" in (ROOT / "CHANGELOG.md").read_text()
    achievements = (ROOT / "assets/achievements-page.js").read_text()
    assert "fetch(" not in achievements
    assert "DATA_URLS" not in achievements
    versions = (ROOT / "versions.html").read_text()
    assert "pip install vllm-hust" not in versions
    assert "versions-runbook-link" in versions
    assert "issue-archive" in (ROOT / "archive.html").read_text()
