"""Derive an offline measurement snapshot from the *published* visibility projection."""

import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile

SKIP = {
    "members.json",
    "member_roster.json",
    "core_contributors.json",
    "news.json",
    "issues.json",
    "last_updated.json",
    "repository-portfolio.json",
    "dataset_validation_v1.empty.json",
}
KIT = "data/public-reproduction-v1/"
# Local installation details, response strings and attribution metadata aren't
# inputs to any public measurement. Keep counts and rates, including failures.
PRIVATE = re.compile(
    r"^(?:physical_cards?|physical_devices?|logical_devices|advisors?|ownership|upstream_creators|github_login|"
    r"probe_device|node_label|device_index|cluster_name|changelog|private_address|local_seal|"
    r".*_physical_cards|device_ids?|card_ids?|serving_devices|"
    r".*visible_devices|(?:.*_)?pid|(?:.*_)?hostname|ip(?:_address)?|(?:.*_)?port|"
    r"execution_host|host_identity|test_node|node_id|node_name|machine_id|"
    r"(?:.*_)?(?:command|commands|cmd)(?:_template|_redacted)?|argv|env|server_environment|"
    r"root_dir|endpoint|ssh|password|secret|api_key|access_token|idempotency_key|"
    r"owner(?:_en|_zh)?|upstream_owner_(?:en|zh)|maintainers?|maintainer_profiles|member_profiles|"
    r"people|staff|authors?|author_name|submitter|github_user|person_id|email|contact|reviewer|"
    r"creators?|username|account|raw_output|prompt_text|question_text|response_text|"
    r"request_id|trace_id|(?:.*_)?(?:profile|avatar)_url|private_evidence|worker_id)$",
    re.I,
)
LOCAL = re.compile(
    r"(?:^|[\s=:'\x22(])/(?:home|mnt|root|tmp|opt|workspace|var|data\d*|srv|usr|Users|models|dev|etc|run|workspace\d+)/"
    r"|(?<![\w.])(?:GTR-PRO|94(?:43|50|55)|1020[2468])(?![\w.])"
    r"|[a-z]:\\|(?:\b(?:ssh|scp|rsync|docker run|export)\s+|--model\s+)"
    r"|\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.(?:\d{1,3}\.){1,2}\d{1,3}\b"
    r"|[\w.+-]+@[\w.-]+\.[a-z]+|(?:https?|ssh)://",
    re.I,
)
REDACTED = "[omitted]"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (
        json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    ).encode()


def clean(value, key=""):
    if isinstance(value, dict):
        output = {}
        for name, v in value.items():
            if PRIVATE.fullmatch(name) or LOCAL.search(name):
                continue
            if (
                isinstance(v, list)
                and name in ("cards", "devices", "nodes", "device_indices")
                and all(isinstance(x, (str, int)) for x in v)
            ):
                output[name + "_list_size"] = len(v)
                continue
            output[name] = clean(v, name)
        return output
    if isinstance(value, list):
        return [clean(v, key) for v in value]
    if isinstance(value, str):
        if key.lower() in (
            "prompt",
            "answer",
            "completion",
            "question",
            "response",
            "host",
            "node",
            "worker",
            "actual_worker",
            "server",
            "pod",
            "client",
            "devices",
            "cards",
            "device_id",
            "contact",
            "reviewer",
            "author",
            "username",
            "run_dir",
            "transport_address",
        ) or LOCAL.search(value):
            return REDACTED
    return value


def category(path):
    if path.startswith("assets/"):
        return "entrypoints"
    name = Path(path).name
    if path.startswith(("data/examples/", "data/schemas/")) or name in SKIP:
        return "non_measurement"
    if path.startswith(KIT):
        return "reproduction"
    if name.endswith(".json"):
        return "structured"
    if name.endswith(".csv"):
        return "trial_table"
    if name.endswith(".tar.gz"):
        return "evidence_archive"
    if name.endswith(".gz"):
        return "sealed_table"
    if name.endswith((".svg", ".png", ".html", ".md")):
        return "presentation"
    if name.endswith((".py", ".sha256")) or name == "SHA256SUMS":
        return "utility"
    raise ValueError(f"Unclassified publication source {path}")


def read_checked(site, path):
    if (
        not re.fullmatch(r"(?:assets/)?data/[A-Za-z0-9_./-]+", path)
        or ".." in path
        or "//" in path
    ):
        raise ValueError("Unsafe publication path")
    f = site / path
    if f.is_symlink() or not f.resolve().is_relative_to(site.resolve()):
        raise ValueError(path)
    return f.read_bytes()


def materialize(site, dest):
    manifest = "data/benchmark-source-manifest.json"
    raw = read_checked(site, manifest)
    pub = json.loads(raw)
    if pub["status"] != "published-source" or not pub.get("projection", {}).get(
        "revision"
    ):
        raise ValueError("Build only from the public visibility projection")
    entries = pub["files"]
    paths = {f["website_path"] for f in entries}
    if len(entries) != len(paths):
        raise ValueError("Duplicate source")
    found = {
        f.relative_to(site).as_posix()
        for f in (site / "data").rglob("*")
        if f.is_file()
    }
    if found != {manifest} | paths:
        raise ValueError(
            f"Unregistered or missing files {found ^ ({manifest} | paths)}"
        )
    for stem in ("dataset-entrypoints", "terminal-arm64-acceptance"):
        source = f"assets/data/{stem}-source.json"
        trace = read_checked(site, source)
        name = f"assets/data/{stem}-v1.json"
        data = read_checked(site, name)
        entries.extend(
            [
                dict(website_path=source, sha256=sha(trace), bytes=len(trace)),
                dict(
                    website_path=name,
                    sha256=json.loads(trace)["sha256"],
                    bytes=len(data),
                ),
            ]
        )
    if {p.name for p in (site / "assets/data").glob("*.json")} != {
        Path(e["website_path"]).name
        for e in entries
        if e["website_path"].startswith("assets/data/")
    }:
        raise ValueError("Review additional entrypoint evidence")
    inventory = []
    for item in sorted(entries, key=lambda r: r["website_path"]):
        path = item["website_path"]
        data = read_checked(site, path)
        if len(data) != item["bytes"] or sha(data) != item["sha256"]:
            raise ValueError(f"Source digest mismatch {path}")
        kind = category(path)
        record = dict(
            source=path,
            category=kind,
            source_bytes=len(data),
            source_sha256=sha(data),
            file="",
            bytes="",
            sha256="",
        )
        inventory.append(record)
        target = path
        if kind in ("non_measurement", "presentation", "utility"):
            continue
        if kind == "reproduction":
            if Path(path).name not in ("records.json", "recompute.py"):
                raise ValueError(path)
            target = Path(path).name
        elif kind in ("structured", "entrypoints"):
            data = encode(clean(json.loads(data)))
        elif kind == "evidence_archive":
            # Take only the measured projection. Do not extract paths or execute the enclosed program.
            with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
                if sorted(archive.getnames()) != [
                    "README.md",
                    "manifest.json",
                    "projection.json",
                    "recompute.py",
                ]:
                    raise ValueError(path)
                member = archive.getmember("projection.json")
                if not member.isfile() or member.size > 20_000_000:
                    raise ValueError(path)
                data = encode(clean(json.loads(archive.extractfile(member).read())))
            target = path.removesuffix(".tar.gz") + ".json"
        elif kind == "sealed_table":
            unpacked = gzip.decompress(data)
            if LOCAL.search(unpacked.decode()):
                raise ValueError(path)
        elif kind == "trial_table":
            if LOCAL.search(data.decode()):
                raise ValueError(path)
            if not list(csv.DictReader(io.StringIO(data.decode()))):
                raise ValueError(path)
        f = dest / target
        f.parent.mkdir(parents=True, exist_ok=True)
        with f.open("xb") as out:
            out.write(data)
        record.update(file=target, bytes=len(data), sha256=sha(data))
    (dest / "sources.csv").write_text(to_csv(inventory), encoding="utf8", newline="")
    return dict(
        publication=pub["commit"],
        policy=pub["projection"]["revision"],
        manifest_sha256=sha(raw),
        manifest_entries=len(paths),
        other_sources=len(entries) - len(paths),
        exported=sum(bool(r["file"]) for r in inventory),
    )


def to_csv(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()
