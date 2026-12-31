"""Extract only numeric results and votes from pinned, already-public reports."""

import csv
import hashlib
import json
from pathlib import Path


FILES = {
    "reports/hle-judge-recheck-20261230/decisions.csv": "14028c33d33853caee76503c1ab74ffc23ad969af7359f2db9c1c5479e8692aa",  # pragma: allowlist secret - public report digest
    "reports/hle-reasoning-cap-20261230/pairs.csv": "f678187521761a3cc791d09a68228bc561070ccafd6b6e7640c19a266947d8d5",  # pragma: allowlist secret - public report digest
    "reports/hle-blind-review-20261231/reviews.csv": "410d33ae42a3440a6ada77974689f4bdae10953df3fefa2eacb76e7a91e84a35",  # pragma: allowlist secret - public report digest
    "reports/hle-remaining-20261231/reviews.csv": "28218f070348a2074476288508243abccc8c0467979d1badb20a4915175ef917",  # pragma: allowlist secret - public report digest
    "reports/hle-remaining-20261231/arms.json": "37de7fa8107c79b410280c464f49e727dc95f5f08ef1dc67379d295453c1123c",  # pragma: allowlist secret - public report digest
    "reports/hle-remaining-20261231/sr4.json": "340f5ea3b6bf5923d4959d6c32a8e817d3dce9e97e65115f3688e7c9a6228fe8",  # pragma: allowlist secret - public report digest
    "reports/r10-fixed-five-20261120/summary.json": "1be500e9bb7083ad5f19e5e9af385f2ae4f93b3ede4ec40cb5f95f0a9841d0bd",  # pragma: allowlist secret - public report digest
}


def prepare(bench: Path) -> dict:
    raw = {}
    for name, expected in FILES.items():
        content = (bench / name).read_bytes()
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError(f"Unexpected HLE report: {name}")
        raw[name] = content
    old, capped, added, later, arms, sr4, initial = raw.values()

    def table(blob):
        return list(csv.DictReader(blob.decode("utf-8").splitlines()))

    def votes(row):
        return [row["review_1"], row["review_2"]]

    # The sequence index is local to this package. Never export row identifiers.
    decisions = table(old)
    indices = {row["pair_sha256"]: i for i, row in enumerate(decisions, start=1)}
    if len(indices) != len(decisions):
        raise ValueError("Duplicate HLE response")
    additional = {r["pair_sha256"]: votes(r) for r in table(added)}
    trials = []
    for row in table(capped):
        key = row["pair_sha256"]
        trial = {
            "index": indices[key],
            "cohort": row["cohort"],
            "probe": int(row["probe"] or 0),
            "previous_chars": int(row["previous_chars"] or 0),
            "order": row["order"],
            **{k: row[k] for k in ("A1", "B1", "A2", "B2")},
            **{k: int(row[k]) for k in ("B1_chars", "B2_chars", "B1_loop", "B2_loop")},
        }
        if trial["probe"]:
            trial["votes"] = additional.pop(key) if key in additional else votes(row)
            trial["previous"] = [row["previous_8192"], row["previous_16384"]]
        trials.append(trial)
    if additional:
        raise ValueError("Unmatched HLE review")

    groups = {}
    reviews = []
    for row in table(later):
        group = groups.setdefault(row["prompt_sha256"], len(groups) + 1)
        reviews.append([row["run"], row["track"], group, *votes(row)])
    sr = json.loads(sr4)
    first = next(m for m in json.loads(initial)["measurements"] if m["id"] == "hle")
    return {
        "sources": FILES,
        "decisions": [
            {
                **{
                    k: row[k]
                    for k in (
                        "run",
                        "track",
                        "old",
                        "new",
                        "old_failure",
                        "new_failure",
                    )
                },
                **{k: int(row[k]) for k in ("old_tokens", "new_tokens")},
            }
            for row in decisions
        ],
        "cap_trials": trials,
        "tracks": {k: v["stats"] for k, v in json.loads(arms).items()},
        "reviews": reviews,
        "sr4": {k: sr[k] for k in ("stats", "track", "reviews")},
        "r10initial": {
            row["role"]: {k: row[k] for k in ("correct", "unresolved", "requests")}
            for row in first["arms"]
        },
    }
