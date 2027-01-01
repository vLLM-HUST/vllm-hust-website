"""Reconcile the supplemental Hermes and HotpotQA records without regrading."""

from collections import Counter
import math
import re


VERSIONS = ("0.18.0", "0.30.0")
LIMITS = {"a": 96, "b": 256, "c": 256, "d": 96, "e": 96, "f": 96}
KINDS = {
    "completed": ("ok",),
    "invalid_choice": ("bad_index",),
    "invalid_format": ("lookup", "extra_text", "other"),
    "length_limit": ("length",),
    "service_error": ("other",),
    "turn_limit": ("other",),
    "premature_finish": ("other",),
}


def check(ok, name):
    if not ok:
        raise ValueError("Supplemental serving checks: " + name)


def columns(row, names):
    """Export only reviewed scalar fields, in stable order."""
    return {key: row[key] for key in names.split()}


def counts(row, names):
    out = columns(row, names)
    check(all(type(n) is int and n >= 0 for n in out.values()), "nonnegative counts")
    return out


def verify_origin(entry, version, tau14):
    """Relate a request in one capture to its turn in a scored dialogue."""
    tasks = tau14["tasks"]
    v = version.split(".")[1]
    task = tasks[entry["episode"] - 1]
    start = sum(t["requests" + v] for t in tasks[: entry["episode"] - 1])
    check(
        task["episode"] == entry["episode"]
        and start + entry["turn"] == entry["request"]
        and task["first_turn"] < entry["turn"] < task["requests" + v]
        and entry["message"] < task["messages" + v]
        and (v != "30" or task["reward18"] == task["reward30"]),
        "episode, first divergence and next history",
    )
    # Only the 0.18 IDs in the older 54-call ledger belong to a scored
    # capture. Its 0.30 column was a different fixed-input experiment.
    if version == VERSIONS[0]:
        empty = [r for r in tau14["calls"] if r["request"] == entry["request"]]
        check(
            len(empty) == entry["tools"] - entry["fields"]
            and all(
                r["closed"] is True
                and r["index"] < entry["tools"]
                and r["tokens18"] == entry["non_eos_tokens"] + 1
                and all(entry[k] == r[k] for k in ("episode", "message", "role"))
                for r in empty
            ),
            "0.18 empty argument ledger",
        )


def verify_entries(run, tau14, segments, origins):
    version = run["version"]
    totals = Counter()
    last = 0
    for entry in run["entries"]:
        base = counts(
            entry,
            "request episode turn message tools fields content_chars prefix_chars "
            "non_eos_tokens splits intervals partitions",
        )
        n = base["request"]
        parts = entry["parts"]
        check(
            last < n <= run["counts"]["responses"]
            and 1 <= base["episode"] <= 6
            and 1 <= base["turn"] <= base["message"]
            and base["turn"] <= n
            and 1 <= len(parts) <= base["tools"]
            and base["fields"] <= base["tools"]
            and entry["role"] in ("assistant", "user")
            and entry["official_match"] is True
            and entry["next_history_match"] is True,
            "response identity or message evidence",
        )
        last = n
        if tau14 is not None:
            verify_origin(entry, version, tau14)
        # Split at every non-EOS boundary, then use 1, 2, 3, 5, 8, 16 and all.
        check(
            base["non_eos_tokens"] > 16
            and base["splits"] == base["non_eos_tokens"] - 1
            and base["intervals"] == 7
            and base["partitions"] == base["splits"] + base["intervals"],
            "token partitions",
        )
        origins.add((version, n))
        totals["responses_with_body"] += 1
        totals[entry["role"] + "_responses_with_body"] += 1
        totals["body_calls"] += base["tools"]
        totals["body_fields"] += base["fields"]
        for key in ("splits", "intervals", "partitions"):
            totals[key] += base[key]
        min_chars = base["prefix_chars"]
        previous = -1
        for position, part in enumerate(parts):
            item = counts(part, "after_index chars utf8_bytes")
            idx = item["after_index"]
            location = "suffix" if idx + 1 == base["tools"] else "between"
            check(
                previous < idx < base["tools"]
                and part["location"] == location
                and 0 < item["chars"] <= item["utf8_bytes"] <= 4 * item["chars"]
                and type(part["retained"]) is bool,
                "nonempty text after a closed call",
            )
            previous = idx
            kept = part["retained"]
            totals[location] += 1
            totals["segments"] += 1
            totals["segments_kept"] += kept
            min_chars += kept * item["chars"]
            for key, value in (
                ("segment_chars", item["chars"]),
                ("segment_bytes", item["utf8_bytes"]),
            ):
                totals[key] += value
                totals[key + "_kept"] += value * kept
            segments.append(
                dict(
                    version=version,
                    **base,
                    role=entry["role"],
                    official_match=True,
                    next_history_match=True,
                    first_segment=position == 0,
                    **item,
                    location=location,
                    retained=kept,
                )
            )
        # Trimmed lengths need not add up when the API keeps separating spaces.
        check(
            (
                base["content_chars"] >= min_chars
                if min_chars > base["prefix_chars"]
                else base["content_chars"] == base["prefix_chars"]
            ),
            "visible content length",
        )
    return totals


def bodies(data, tau14):
    segments, calls, origins = [], [], set()
    check(tuple(r["version"] for r in data["runs"]) == VERSIONS, "capture versions")
    for run in data["runs"]:
        v = run["version"]
        c = counts(
            run["counts"],
            "responses plain_text_responses call_responses calls empty_objects with_fields "
            "unclosed_responses responses_with_body assistant_responses_with_body "
            "user_responses_with_body between suffix segments segments_kept segment_chars "
            "segment_chars_kept segment_bytes segment_bytes_kept",
        )
        results = counts(
            run["tool_results"],
            "ok other_role neither unexpected_keyword billing_rule customer_not_found",
        )
        check(
            c["responses"] == c["plain_text_responses"] + c["call_responses"]
            and 0
            < c["responses_with_body"]
            <= c["call_responses"] - c["unclosed_responses"]
            and c["call_responses"] <= c["calls"]
            and c["calls"]
            == c["empty_objects"] + c["with_fields"]
            == sum(results.values()),
            "request and tool-result denominators",
        )
        if tau14 is not None:
            ref = tau14["run" + v.split(".")[1]]
            check(
                ref["version"] == v
                and ref["requests"] == c["responses"]
                and ref["calls"] == c["calls"]
                and ref["with_fields"] == c["with_fields"]
                and ref["zero_bytes"] + ref["empty_objects"] == c["empty_objects"]
                and c["unclosed_responses"]
                == (
                    sum(not row["closed"] for row in tau14["calls"])
                    if v == VERSIONS[0]
                    else 0
                ),
                "original scored run and missing-tag exclusion",
            )
        totals = verify_entries(run, tau14, segments, origins)
        check(
            all(
                c[k] == totals[k]
                for k in (
                    "responses_with_body",
                    "assistant_responses_with_body",
                    "user_responses_with_body",
                    "between",
                    "suffix",
                    "segments",
                    "segments_kept",
                    "segment_chars",
                    "segment_chars_kept",
                    "segment_bytes",
                    "segment_bytes_kept",
                )
            )
            and totals["body_calls"] + c["call_responses"] - c["responses_with_body"]
            <= c["calls"]
            and totals["body_fields"] <= c["with_fields"]
            and totals["body_calls"] - totals["body_fields"] <= c["empty_objects"],
            "segment, role and argument totals",
        )
        calls.append(
            dict(
                version=v,
                **c,
                **results,
                errors=c["calls"] - results["ok"],
                segments_dropped=c["segments"] - c["segments_kept"],
                **{
                    k: totals[k]
                    for k in (
                        "body_calls",
                        "body_fields",
                        "splits",
                        "intervals",
                        "partitions",
                    )
                },
            )
        )
    distinct = counts(
        data, "distinct_sequences distinct_affected_sequences distinct_segments"
    )
    check(
        len(origins)
        == distinct["distinct_affected_sequences"]
        <= distinct["distinct_sequences"]
        <= sum(r["responses"] for r in calls)
        and 0 < distinct["distinct_segments"] <= len(segments),
        "distinct input counts",
    )
    return calls, segments, origins


def pairs(rows, origins):
    pending = {(v, src, n) for v in VERSIONS for src, n in origins}
    out = []
    for r in rows:
        ref = columns(r, "version origin request same_prompt same_output")
        key = (r["version"], r["origin"], r["request"])
        check(
            type(r["request"]) is int
            and key in pending
            and type(r["same_prompt"]) is bool
            and type(r["same_output"]) is bool,
            "duplicate or unknown paired request",
        )
        pending.remove(key)
        c = counts(
            r,
            "stream_tokens full_tokens stream_calls full_calls stream_segments stream_kept full_segments full_kept",
        )
        check(
            min(c["stream_tokens"], c["full_tokens"]) > 0
            and c["stream_kept"] <= c["stream_segments"]
            and c["full_kept"] <= c["full_segments"]
            and (
                not r["same_output"]
                or (
                    c["stream_tokens"] == c["full_tokens"]
                    and c["stream_segments"] == c["full_segments"]
                )
            ),
            "paired generation and segment counts",
        )
        out.append(dict(**ref, **c, same_ids=r["same_prompt"] and r["same_output"]))
    check(not pending, "missing paired requests")
    return out


def candidates(rows, calls, segments):
    observed = set()
    sha_by_ref = {}
    out = []
    for row in rows:
        ref, mode, rev = row["ref"], row["mode"], row["revision"]
        names = [name.strip() for name in ref.split("+")]
        patches = row["patches"].split(",") if row["patches"] != "" else []
        revisions = [rev, *patches]
        check(
            ref == ref.strip()
            and all(
                re.fullmatch(r"[A-Za-z0-9#][A-Za-z0-9#._/-]*", name) for name in names
            )
            and len(names) == len(set(names)) == len(revisions) == len(set(revisions))
            and all(re.fullmatch(r"[a-f0-9]{40}", s) for s in revisions)
            and mode in ("stream", "nonstream")
            and (ref, mode) not in observed,
            "parser revision or duplicate mode",
        )
        for name, sha in zip(names, revisions, strict=True):
            check(
                sha_by_ref.setdefault(name, sha) == sha, "inconsistent parser revision"
            )
        observed.add((ref, mode))
        c = counts(row, "segments kept calls matched expected_empty expected_nonempty")
        check(
            c["kept"] <= c["segments"] == len(segments)
            and c["matched"] <= c["calls"] == sum(r["calls"] for r in calls)
            and c["expected_empty"] == sum(r["empty_objects"] for r in calls)
            and c["expected_nonempty"] == sum(r["with_fields"] for r in calls),
            "same-ID replay denominators",
        )
        # Release and main runs also check fixed strides and every two-way
        # split on the same closed-tag cases. Blank means no such series.
        totals = dict.fromkeys(("tests", "calls_ok", "prefix_only", "any_kept"), "")
        if "boundary_checks" in row:
            records = row["boundary_checks"]
            check(len(records) == len(calls), "incomplete boundary replay")
            for evidence, src in zip(records, calls, strict=True):
                vals = counts(evidence, " ".join(totals))
                check(
                    evidence["version"] == src["version"]
                    and vals["tests"] == src["partitions"] >= vals["calls_ok"]
                    and vals["any_kept"] + vals["prefix_only"] <= vals["tests"],
                    "boundary replay coverage",
                )
            totals = {key: sum(r[key] for r in records) for key in totals}
        out.append(
            dict(
                ref=ref,
                revision=rev,
                patches=row["patches"],
                mode=mode,
                **c,
                dropped=c["segments"] - c["kept"],
                unmatched=c["calls"] - c["matched"],
                **{"boundary_" + k: v for k, v in totals.items()},
            )
        )
    check(out, "empty replay")
    return out


def partitions(engine, calls, replay, tokenizer_sha256):
    """Verify two-way splits once per boundary, independent of EOS delivery."""
    check(
        engine["schema"] == 1
        and type(engine["schema"]) is int
        and engine["frontend"] == "Python ParserManager/DelegatingParser"
        and engine["cpu_only"] is True
        and engine["scores_changed"] is False
        and type(engine["generated_responses"]) is int
        and engine["generated_responses"] == 0
        and engine["intervals"] == [1, 2, 5, 512]
        and re.fullmatch("[0-9a-f]{64}", engine["tokenizer_sha256"])
        and (
            tokenizer_sha256 is None or tokenizer_sha256 == engine["tokenizer_sha256"]
        ),
        "CPU parser and tokenizer",
    )
    for name, key in (
        ("observed_responses", "responses"),
        ("with_extra_text", "responses_with_body"),
        ("inter_call", "between"),
        ("after_last", "suffix"),
    ):
        check(
            engine[name] == [r[key] for r in calls]
            and all(type(n) is int for n in engine[name]),
            "partition coverage",
        )
    trials = sum(r["splits"] for r in calls)
    affected = sum(r["responses_with_body"] for r in calls)
    tools = sum(r["body_calls"] for r in calls)
    candidates_by_id = {(r["ref"].replace(" ", ""), r["mode"]): r for r in replay}
    revisions = engine["revisions"]
    check(set(revisions) == {"51937", "72084", "75006"}, "expected parser sources")
    pending = {(51937,), (51937, 72084), (51937, 75006), (51937, 72084, 75006)}
    rows = []
    for run in engine["runs"]:
        prs = tuple(run["prs"])
        check(prs in pending, "duplicate or unexpected parser combination")
        pending.remove(prs)
        ref = "+".join(f"#{n}" for n in prs)
        shas = [revisions[str(n)] for n in prs]
        details = {}
        for src, mode in (("stream", "stream"), ("parse", "nonstream")):
            original = candidates_by_id[ref, mode]
            obs = counts(
                run[src], "equal extra_equal visible_found extra_strip extra_exact"
            )
            check(
                original["revision"] == shas[0]
                and original["patches"] == ",".join(shas[1:])
                and original["matched"] == obs["equal"] >= obs["extra_equal"] == tools
                and original["kept"] == obs["visible_found"]
                and obs["extra_exact"] <= obs["extra_strip"] <= affected
                and obs["extra_strip"] <= obs["visible_found"],
                "candidate paths, tool calls and visible text",
            )
            details.update({mode + "_" + k: n for k, n in obs.items()})
        cuts = counts(
            run["splits"], "tests calls_ok exact visible permuted affected_responses"
        )
        check(
            cuts["calls_ok"] == cuts["tests"] == trials
            and cuts["exact"] <= cuts["visible"] == trials - cuts["permuted"]
            and cuts["affected_responses"] <= min(affected, cuts["permuted"])
            and bool(cuts["affected_responses"]) == bool(cuts["permuted"]),
            "content order and split counts",
        )
        # The synthetic text contains a prefix A, interleaved 1 and 2 and suffix D.
        check(
            run["synthetic_stream"] == ("A12D" if 75006 in prs else "A21D")
            and run["synthetic_full"] == ("A12D" if 72084 in prs else "A")
            and (cuts["permuted"] == 0) == (75006 in prs),
            "synthetic text or split-order control",
        )
        rows.append(
            dict(
                ref=ref,
                revision=shas[0],
                patches=",".join(shas[1:]),
                cpu_only=True,
                tokenizer_sha256=engine["tokenizer_sha256"],
                intervals=",".join(map(str, engine["intervals"])),
                responses=affected,
                body_calls=tools,
                **details,
                **cuts,
                whitespace_only=cuts["visible"] - cuts["exact"],
                **columns(run, "synthetic_stream synthetic_full"),
            )
        )
    check(not pending, "missing parser combination")
    return rows


def fraction(x):
    return type(x) in (float, int) and 0 <= x <= 1


def hotpot(data):
    pending = {(v, p) for v in VERSIONS for p in LIMITS}
    runs, items = [], []
    for run in data["runs"]:
        v, phase = run["version"], run["phase"]
        meta = columns(run, "version phase limit")
        meta["prompt"] = "format_reminder" if phase in ("e", "f") else "original"
        key = (v, phase)
        check(
            key in pending
            and type(run["limit"]) is int
            and run["limit"] == LIMITS[phase]
            and len(run["items"]) == 100,
            "HotpotQA phase",
        )
        pending.remove(key)
        totals = Counter()
        scores = []
        for i, item in enumerate(run["items"], 1):
            c = counts(item, "id requests ok em retrievals last_tokens")
            status = item["status"]
            check(
                c["id"] == i
                and 1 <= c["requests"] <= 6
                and c["retrievals"] <= 5
                and (status != "turn_limit" or c["requests"] == 6)
                and c["requests"] == c["retrievals"] + (status != "turn_limit")
                # A capture ending by length is a received response, but the
                # original probe excludes it from its count of usable replies.
                and c["ok"]
                == c["requests"] - (status in ("length_limit", "service_error"))
                and status in KINDS
                and item["failure_kind"] in KINDS[status]
                and type(item["first_same"]) is bool
                and (key != (VERSIONS[0], "a") or item["first_same"])
                and (meta["prompt"] == "original" or not item["first_same"]),
                "HotpotQA item order, status or reads",
            )
            check(
                item["reason"] in ("stop", "length")
                and (item["reason"] == "length") == (status == "length_limit")
                and 0 < c["last_tokens"] <= run["limit"]
                and (status != "length_limit" or c["last_tokens"] == run["limit"])
                and (status != "premature_finish" or not c["retrievals"])
                and (status != "completed" or c["retrievals"] > 0),
                "HotpotQA completion or truncation",
            )
            f1 = item["f1"]
            check(
                c["em"] <= 1
                and fraction(f1)
                and (not c["em"] or f1 == 1)
                and (status == "completed" or (c["em"] == 0 and f1 == 0)),
                "HotpotQA item EM / F1",
            )
            for k in ("requests", "ok", "retrievals", "em"):
                totals[k] += c[k]
            totals[status] += 1
            totals["kind_" + item["failure_kind"]] += 1
            totals["first_same"] += item["first_same"]
            scores.append(f1)
            items.append(
                dict(
                    **meta,
                    **c,
                    **columns(item, "status reason f1 first_same failure_kind"),
                )
            )
        reported = counts(run, "requests ok completed em")
        mean = math.fsum(scores) / len(scores)
        check(
            all(totals[k] == n for k, n in reported.items())
            and fraction(run["f1"])
            and math.isclose(mean, run["f1"], rel_tol=0, abs_tol=1e-12),
            "HotpotQA run totals or mean F1",
        )
        runs.append(
            dict(
                **meta,
                questions=len(scores),
                **reported,
                f1=mean,
                retrievals=totals["retrievals"],
                first_same=totals["first_same"],
                **{k: totals[k] for k in KINDS if k != "completed"},
                **{
                    "kind_" + k: totals["kind_" + k]
                    for k in (
                        "ok",
                        "lookup",
                        "extra_text",
                        "bad_index",
                        "length",
                        "other",
                    )
                },
            )
        )
    check(not pending, "missing HotpotQA phase")
    return runs, items


def collect(doc, tau14=None, tokenizer_sha256=None):
    """Return seven supplementary CSV tables. No official score table is changed."""
    try:
        check(
            type(doc["schema"]) is int
            and doc["schema"] == 1
            and doc.get("scores_changed", False) is False,
            "schema or changed scores",
        )
        calls, segments, origins = bodies(doc["bodies"], tau14)
        replay = candidates(doc["candidates"], calls, segments)
        runs, items = hotpot(doc["hotpot"])
        return {
            "hermes_segments": segments,
            "hermes_calls": calls,
            "hermes_pairs": pairs(doc["pairs"], origins),
            "hermes_replay": replay,
            "hermes_partitions": partitions(
                doc["engine"], calls, replay, tokenizer_sha256
            ),
            "hotpot_runs": runs,
            "hotpot_items": items,
        }
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        raise ValueError("Invalid supplemental serving record") from exc
