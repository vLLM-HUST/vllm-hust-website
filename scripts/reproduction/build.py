"""Make a self-contained, verified download after the public visibility step."""

from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import shutil
import subprocess
import sys
import zipfile

from export_inputs import clean, encode, materialize, sha
from prepare_hle import prepare
from sr_rates import prepare as sr_prepare
from reports import supplements
from verify import calculate, COMMAND, require

HERE = Path(__file__).resolve().parent
ZIP = "vllm-hust-public-measurements-v1.zip"
CONTEXT = "reports/r10-3072-context-20261124/summary.json"
CONTEXT_SHA = "e447eb84322749118b44735c174cdd0023a0e638a4b35f6f4fde01fc936afc2e"  # pragma: allowlist secret - report digest


SR_FILES = {
    "additional.json": "118d219d79a6248c8029c0b104780480eb4841fbe2629ab1f40a14ddb932736a",  # pragma: allowlist secret - measurement source digest
    "candidates.json": "6fb53a317df859d3878d95c5909f6fa96802105d384fdaf740938bbb2afbed7b",  # pragma: allowlist secret - measurement source digest
    "paired.json": "f032619395c3f1c23a10ba77e7eb34e295bb0874c17ff82dcb30bafd40b4423f",  # pragma: allowlist secret - measurement source digest
}


def hermes_summary(audit):
    """Keep guide totals tied to the same checked projection as the step table."""
    tau, cpu, tool = audit["tau"], audit["upstream"], audit["toolbench"]
    grade = tool["grades"]["historic"]
    escaped = tool["grades"]["only_escape"]
    bad = [r for r in tool["steps"] if not r["raw_valid"]]
    cases = sum(cpu["chunk_counts"])
    tasks = grade["tasks"]
    return "\n".join(
        [
            "| 指标 · Check | 复核 · Result |",
            "| --- | --- |",
            f"| τ² 零字节调用 · Zero-byte arguments | {tau['empty_calls']}/{tau['calls']} |",
            "| 模拟用户无参调用 + 代理误用 · Simulator calls + agent errors "
            f"| {tau['simulator_empty']} + {tau['agent_errors']} |",
            f"| τ² 保留成绩 · Original reward | {tau['reward']}/{tau['episodes']} |",
            f"| CPU 分片通过 · v{cpu['stable']} / main "
            f"| {cpu['stable_pass']}/{cases} · {cpu['main_pass']}/{cases} |",
            "| 608 请求数 · 输入和生成 token · Requests, input and output tokens "
            f"| {tool['requests']} · {tool['total_inputs']} · {tool['total_outputs']} |",
            "| 608 未转义换行数 · Literal LF by affected step "
            f"| {', '.join(str(r['literal_lf']) for r in bad)} |",
            "| 608 流式参数字符数 · Streaming characters (service → offline replay) "
            f"| {', '.join(str(r['stream_chars']) + ' → ' + str(r['replay_stream_chars']) for r in bad)} |",
            "| 608 仅转义后解析成功 · Escape-only parses "
            f"| {sum(r['escape_pass'] for r in bad)}/{4 * len(bad)} |",
            f"| G1 工具名匹配 · Name | {grade['name_hits']}/{grade['tool_steps']} |",
            f"| G1 名称及参数匹配 · Exact call | {grade['exact_hits']}/{grade['tool_steps']} |",
            "| G1 有效提交 · Submission (original → escape only) "
            f"| {grade['finish_with_answer']}/{tasks} → {escaped['finish_with_answer']}/{tasks} |",
            "| G1 全轨迹及提交 · Full path with submission "
            f"| {grade['trajectory_and_finish']}/{tasks} |",
        ]
    )


def tau14_summary(a):
    tasks, calls = a["tasks"], a["calls"]
    cfg, swap, history = a["config"], a["swap"], a["history"]
    runs = [a["run18"], a["run30"]]
    fixed = a["fixed30"]
    diff = next(t for t in tasks if t["reward30"] != t["original"])
    invalid = next(c for c in calls if not c["closed"])
    errors = ", ".join(str(c["id"]) for c in calls if c["error"])
    user_calls = sum(c["role"] == "user" for c in calls)
    equal = len({c["request"] for c in calls if c["same_output"]})
    restored = sum(c["nonstream30"] == "empty_object" for c in calls)
    grades = [sum(t["reward" + v] for t in tasks) for v in ("18", "30")]
    n = len(tasks)
    return "\n".join(
        [
            "| 计分复测 · Scored run | 0.18 + 兼容 · Adapter | 0.30 原版 · Stock |",
            "| --- | ---: | ---: |",
            f"| 奖励 · Reward | {grades[0]}/{n} ({grades[0] / n:.2%}) | {grades[1]}/{n} ({grades[1] / n:.2%}) |",
            *[
                f"| {label} | {runs[0][k]} | {runs[1][k]} |"
                for k, label in (
                    ("requests", "双方模型请求 · Requests, both roles"),
                    ("calls", "工具调用 · Tool calls"),
                    ("zero_bytes", "零字节参数 · Zero bytes"),
                    ("empty_objects", "收到的空对象 · Empty objects on wire"),
                    ("invalid", "非法参数 · Invalid JSON"),
                )
            ],
            "",
            "| 补充诊断 · Supplemental evidence | 结果 · Result |",
            "| --- | --- |",
            f"| 复测日期及芯片 · Date and chip | {a['date']} · {cfg['chip']} |",
            f"| 服务上限及 0.30 扩展容量 · Served limit and 0.30 declared capacity | {cfg['max_model_len']} / {cfg['declared_context30']} |",
            f"| 0.18 匹配历史聚合记录 · Matching historical receipts | {history['matched']}/{history['requests']} |",
            f"| 0.30 相对 0.18 · Difference in percentage points | {(grades[1] - grades[0]) * 100 / n:+.2f} |",
            f"| 未转人工导致失分的题次 · Changed episode, missed transfer | {diff['episode']} |",
            f"| 首次分叉的题内请求和 token · First divergence, request and token | {diff['first_turn']} / {diff['first_token']} |",
            f"| 给 0.30 答复加回兼容后改写 · Rewrites with adapter restored | {swap['changed30']}/{swap['requests30']} |",
            f"| 0.18 答复无兼容 · No adapter on 0.18 replies | {swap['no_adapter18']} |",
            f"| 模拟用户无参调用 · Simulator calls without parameters | {user_calls}/{len(calls)} |",
            f"| 代理误用工具的调用序号 · Agent tool error IDs | {errors} |",
            f"| 固定回放生成 ID 相同的请求 · Fixed requests with identical generation | {equal}/{fixed['requests']} |",
            f"| 0.30 固定回放传出空对象 · Fixed replay, empty objects received | {fixed['empty_objects']}/{len(calls)} |",
            f"| 未闭合标签的调用序号及工具 · Unclosed tag, call ID and tool | {invalid['id']} · {invalid['tool']} |",
            f"| JSON 后多余字符及参数字节 · Trailing characters and streamed bytes | {invalid['trailing']} / {invalid['bytes30']} |",
            f"| 两版非流式分别识别 · Non-streaming calls recovered per parser | {restored}/{len(calls)} |",
        ]
    )


def followup_guide(guide, coverage):
    """Render the upstream table only for publications containing this follow-up."""
    before, start, rest = guide.partition("@FOLLOWUP_BEGIN@")
    section, end, after = rest.partition("@FOLLOWUP_END@")
    require(start and end, "Missing follow-up section boundaries")
    if "hermes_followup" not in coverage:
        return before.rstrip() + "\n\n" + after.lstrip()
    evidence = coverage["hermes_followup"]
    steps = evidence["intervals"]
    n = evidence["targets"]
    cases = evidence["token_splits"] + len(steps)
    intro = [
        f"{evidence['date']} · {evidence['requests']} 个请求 / requests · {n} 次目标调用 / target calls",
        "",
        f"去掉 EOS 后的 token 数 / Tokens excluding EOS · {evidence['response_tokens'] - 1}",
        "",
        f"二分切点 / Two-part splits · {evidence['token_splits']}　步长 / Strides · {', '.join(map(str, steps))}",
        "",
        f"| 解析器 / Parser | 提交 / Commit | 流式空对象 / Stream {{}} | 非流式空对象 / Full {{}} | 第 {evidence['call']} 次参数字节 / Bytes | 分片成功 / Recovered |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for r in evidence["runs"]:
        intro.append(
            f"| {r['ref']} | {r['revision'][:12]} | {r['stream_empty']}/{n} "
            f"| {r['nonstream_empty']}/{n} | {r['bytes53']} | {r['chunks_ok']}/{cases} |"
        )
    return (
        before.rstrip()
        + "\n\n"
        + section.strip().replace("@FOLLOWUP_TABLE@", "\n".join(intro))
        + "\n\n"
        + after.lstrip()
    )


def supplemental_summary(evidence, rows):
    """Derive the reader's summary from the same verified snapshot as the CSVs."""
    table = [
        f"历史时延工况 / Historical settings · {rows['historical_tails']}　"
        f"闭合后正文 / Text spans · {rows['hermes_segments']}　"
        f"流式与非流式配对 / Mode pairs · {rows['hermes_pairs']}",
        "",
        "| 版本 / Version | 计分响应 / Scored responses | 含正文 / With spans | 保留段数 / Retained spans |",
        "| --- | ---: | ---: | ---: |",
    ]
    for run in evidence["bodies"]["runs"]:
        c = run["counts"]
        table.append(
            f"| {run['version']} | {c['responses']} | {c['responses_with_body']} "
            f"| {c['segments_kept']}/{c['segments']} |"
        )
    table.extend(
        [
            "",
            "| HotpotQA | 阶段 / Phase | 上限 / Limit | 完成 / Completed | EM | F1 % |",
            "| --- | --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for run in evidence["hotpot"]["runs"]:
        table.append(
            f"| {run['version']} | {run['phase']} | {run['limit']} "
            f"| {run['completed']}/{len(run['items'])} | {run['em']} | {run['f1'] * 100:.2f} |"
        )
    return "\n".join(table)


def write_guide(dest, info):
    rows = json.loads((dest / "records.json").read_bytes())["records"]
    lines = [
        "# 公开复核资料 · Public evidence",
        "",
        "编号与官网目录一致。下列链接需要联网，包内复算可完全离线。",
        "",
    ]
    for row in rows:
        n = row["number"]
        lines.extend(
            [
                f"## [{n:02} · {row['title_zh']}](https://vllm-hust.sage.org.ai/reproduce.html?item={n})",
                "",
                row["summary_zh"],
                "",
                row["omitted_zh"],
                "",
                row["title_en"],
                "",
                row["summary_en"],
                "",
                row["omitted_en"],
                "",
            ]
        )
    (dest / "50项公开复核清单.md").write_bytes(("\n".join(lines) + "\n").encode())
    totals = "\n".join(
        "- " + k + ".csv · " + str(n) for k, n in info["checks"]["rows"].items()
    )
    coverage = json.loads((dest / "data/serving-coverage-v1.json").read_bytes())
    guide = (
        (HERE / "guide.md")
        .read_text("utf8")
        .replace("@COUNTS@", totals)
        .replace("@HERMES@", hermes_summary(coverage["hermes_audit"]))
        .replace("@TAU14@", tau14_summary(coverage["tau14_retest"]))
        .replace("@REVISION@", info["publication"])
    )
    guide = followup_guide(guide, coverage)
    before, start, rest = guide.partition("@EXTRA_BEGIN@")
    extra, end, after = rest.partition("@EXTRA_END@")
    require(start and end, "Missing supplemental guide block")
    if "extra_checks" in coverage:
        section = supplemental_summary(coverage["extra_checks"], info["checks"]["rows"])
        before += extra.strip().replace("@EXTRA_TABLE@", section) + "\n\n"
    guide = before + after.lstrip()
    require(COMMAND in guide, "Keep the documented command in sync")
    (dest / "README.md").write_bytes(guide.encode())


def prepare_inputs(site, bench, policy, dest):
    info = materialize(site, dest)
    # These reports are in the same merged benchmark checkout but outside
    # website-publication. Export fixed fields only, never the input reports.
    hle = prepare(bench)
    (dest / "hle-evidence.json").write_bytes(encode(hle))
    report = (bench / CONTEXT).read_bytes()
    require(sha(report) == CONTEXT_SHA, CONTEXT)
    (dest / "data/extra").mkdir()
    (dest / "data/extra/r10-context.json").write_bytes(
        encode(clean(json.loads(report)))
    )
    info["extra_reports"] = {**hle["sources"], CONTEXT: CONTEXT_SHA}
    supplements(bench, policy, dest, info)
    (dest / "data/extra/sr").mkdir()
    (dest / "data/extra/sr/evidence.json").write_bytes(
        encode(sr_prepare(bench / "reports"))
    )
    for name, digest in SR_FILES.items():
        source = "reports/sr-rate-inputs-v1/" + name
        archived = (bench / source).read_bytes()
        require(sha(archived) == digest, source)
        info["extra_reports"][source] = digest
        (dest / "data/extra/sr" / name).write_bytes(archived)
    for name in [
        "arms.py",
        "hle.py",
        "sr_rates.py",
        "pair_inputs.py",
        "serving.py",
        "tau14.py",
        "historical_tails.py",
        "live_gaps.py",
    ]:
        shutil.copyfile(HERE / name, dest / name)
    # Supplemental input preparation is optional and never runs during verification.
    replay = json.loads((dest / "data/serving-coverage-v1.json").read_bytes())["replay"]
    for name, digest in replay.items():
        parts = Path(name).parts
        require(
            len(parts) == 2
            and (
                (
                    parts[0] in {"inputs", "other", "b0"}
                    and parts[1]
                    in {
                        "README.md",
                        "README.zh-CN.md",
                        "sources.json",
                        "inputs.json",
                        "math_find.json",
                        "rebuild_inputs.py",
                        "rebuild_math_find.py",
                    }
                )
                or (
                    parts[0] == "specialist"
                    and parts[1]
                    in [
                        "README.md",
                        "distill60.py",
                        "hotpot.py",
                        "measure.py",
                        "probe.py",
                        "syfi.py",
                        "tau-deps.txt",
                        "tau_ids.json",
                        "tele_run.py",
                        "telecom.py",
                        "tool.py",
                        "traceprep.py",
                        "vision.py",
                        "visual_pair.py",
                    ]
                )
            ),
            "Unexpected replay file",
        )
        source = "reports/serving-coverage-v1/replay/" + name
        contents = (bench / source).read_bytes()
        require(sha(contents) == digest, source)
        info["extra_reports"][source] = digest
        dst = dest / "replay" / name
        dst.parent.mkdir(exist_ok=True, parents=True)
        dst.write_bytes(contents)
    results, stats = calculate(dest)
    if "hermes_partitions.csv" in results:
        # A single synthetic upstream test. It is never applied or executed here.
        name = "hermes-51937.patch"
        shutil.copyfile(HERE / name, dest / "replay" / name)
    info["checks"] = stats
    (dest / "expected").mkdir()
    for name, value in results.items():
        (dest / "expected" / name).write_bytes(value)
    write_guide(dest, info)
    (dest / "snapshot.json").write_bytes(encode(info))
    sums = "".join(
        f"{sha(p.read_bytes())}  {p.relative_to(dest).as_posix()}\n"
        for p in files(dest)
    ).encode()
    (dest / "SHA256SUMS").write_bytes(sums)
    program = (
        (HERE / "verify.py").read_bytes().replace(b"@SHA256SUMS@", sha(sums).encode())
    )
    (dest / "verify.py").write_bytes(program)
    return info


def files(dest):
    return sorted(
        (p for p in dest.rglob("*") if p.is_file()),
        key=lambda p: p.relative_to(dest).as_posix(),
    )


def build(site, bench, policy):
    out = site / "downloads/reproduction"
    with TemporaryDirectory() as tmp:
        dest = Path(tmp) / "kit"
        dest.mkdir()
        info = prepare_inputs(site, bench, policy, dest)
        target = Path(tmp) / ZIP
        with zipfile.ZipFile(target, "w") as archive:
            for f in files(dest):
                item = zipfile.ZipInfo(f.relative_to(dest).as_posix())
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                archive.writestr(
                    item,
                    f.read_bytes(),
                    compress_type=zipfile.ZIP_DEFLATED,
                    compresslevel=7,
                )
        test = Path(tmp) / "offline test"
        with zipfile.ZipFile(target) as archive:
            require(archive.testzip() is None, "Corrupt ZIP")
            archive.extractall(test)
        subprocess.run([sys.executable, *COMMAND.split()[1:]], cwd=test, check=True)
        # Exercise the same command twice and prove that missing and altered
        # input files fail before any user results can be overwritten.
        execute = [sys.executable, *COMMAND.split()[1:]]
        subprocess.run(execute, cwd=test, check=True, stdout=subprocess.PIPE)
        exported = test / "records.json"
        raw = exported.read_bytes()
        exported.rename(test / "unavailable")
        for case in ("missing", "modified"):
            if case == "modified":
                exported.write_bytes(raw + b" ")
            rc = subprocess.run(execute, cwd=test, capture_output=True)
            require(
                rc.returncode != 0 and b"Missing or changed: records.json" in rc.stderr,
                case,
            )
        meta = dict(
            file=ZIP,
            sha256=sha(target.read_bytes()),
            bytes=target.stat().st_size,
            command=COMMAND,
            **{k: v for k, v in info.items() if k != "extra_reports"},
            reports=len(info["extra_reports"]),
        )
        out.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(target, out / ZIP)
        tables = [
            "serving.csv",
            "specialist.csv",
            "hermes_diagnostics.csv",
            "tau14_calls.csv",
            "tau14_tasks.csv",
            "validation.csv",
            "validation_archive.csv",
        ]
        if "hermes_followup" in info["checks"]["rows"]:
            tables.append("hermes_followup.csv")
        for table in (
            "historical_tails",
            "hermes_segments",
            "hermes_calls",
            "hermes_pairs",
            "hermes_replay",
            "hermes_partitions",
            "hotpot_runs",
            "hotpot_items",
        ):
            if table in info["checks"]["rows"]:
                tables.append(table + ".csv")
        for name in tables:
            contents = (test / "results" / name).read_bytes()
            meta.setdefault("tables", {})[name] = {
                "bytes": len(contents),
                "sha256": sha(contents),
            }
            (out / name).write_bytes(contents)
        (out / "bundle.json").write_bytes(encode(meta))
        print("Verified", meta["file"], meta["sha256"], meta["bytes"])
        return meta


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("benchmark", type=Path)
    parser.add_argument("policy", type=Path)
    args = parser.parse_args()
    build(args.site, args.benchmark, args.policy)
