"""Catch previously confirmed regressions that an HTTP 200 cannot detect."""

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Reviewed release boundaries. Update these with a new release, not with a trial.
ENGINE = "2026.11.26.11"
TOOLKIT = "https://github.com/DeepLinkNext/DLEngine/releases/tag/dlengine-tools-v20261227-r11-1"
BENCH = r"https://github\.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/[0-9a-f]{40}/reports/"
# Limit release rules to positive claims. Archived trials, plans and negative results
# may legitimately mention these releases in the same paragraph.
RETIRED = {
    "legacy Coder host or artifact URL": r"coder\.sage\.org\.ai:(?:9443|9450)\b|/swe-bench-pro-artifacts\b",
    "publication URL redirects to HTTP": r"shuhaozhangtony\.github\.io/publications\.html|http://me\.sage\.org\.ai/",
    "placeholder analytics ID": r"\bG-X{6,}\b",
    "R12 is awaiting multi-instance acceptance": (
        r"(?<![A-Za-z0-9])R12\s*(?:已(?:经)?(?:正式)?发布|已通过验收|正式版|稳定版|"
        r"(?:is\s+|has\s+been\s+)(?:now\s+)?(?:released|stable|available|approved)\b)"
    ),
    "current inference release differs from R11": (
        r"(?:推理稳定版为|当前默认是|current default is)\s*R(?!11(?![\d.]))\d"
        r"|(?<![A-Za-z0-9])R(?!11(?![\d.]))\d+(?:\.\d+)? is stable for inference\b"
    ),
    "R11.1 is an offline toolkit": (
        r"R11\.1\s*(?:推理(?:稳定版|引擎)|引擎版本|is (?:the )?(?:stable|default) (?:inference|engine))"
        r"|--engine-version(?:\s+|=)r?11\.1\b"
    ),
}

RETIRED.update(
    {
        "SuperLoad research branch is not the plugin": r"/(?:vLLM-HUST|KimmoZAG)/SuperLoad(?:\.git(?!@)|#安装与启动|/blob/main/docs/qwen35-tp2\.md)",
        "install instructions must use the R11 package": (
            r"(?:current default is|当前默认是)\s*R11\s*[（(](?!"
            + re.escape(ENGINE)
            + r"[）)])"
        ),
    }
)
GLOBS = (
    "*.html",
    "controlplane/**/*.html",
    "demos/*.html",
    "wheels/*.html",
    "assets/*.js",
)

# These URLs occur in copyable commands and may never be visible as anchor tags.
TERMINAL_REF = "980f89884a7036526adca2c5811fd69189c8187d"  # pragma: allowlist secret
TERMINAL_SHA = "5b468a8a20750148c59f0a112f4bded579bd28abcd0908bea5356c2da6a21871"  # pragma: allowlist secret
PLUGIN_REF = "7f4f6b8d32b2d4ea4d0a65b74748337b13478f6c"  # pragma: allowlist secret
SUPERLOAD = "https://github.com/KimmoZAG/SuperLoad"
GUIDE = SUPERLOAD + "/blob/${superLoadCommit}/"
REQUIRED = {
    "resources.html": {
        f"{cluster} login": re.escape(f"https://coder-{cluster}.sage.org.ai/login?")
        for cluster in (9443, 9450)
    },
    "assets/dataset-entrypoints.js": {
        "SWE artifact host": r"^BASE=https://vllm-hust\.sage\.org\.ai/downloads/swe-bench-pro\s*$",
        "SWE verified launch": (
            r"curl [^\n]*--fail[^\n]*\$BASE/\$REV/bootstrap_swe_bench_pro\.py[^\n]*&&\s*\n"
            r"echo [^\n]*bootstrap_swe_bench_pro\.py[^\n]*\|\s*sha256sum --check &&[^\n]*\n"
            r'python3 bootstrap_swe_bench_pro\.py --source-revision "\$REV"'
        ),
        "SWE runtime bundle": re.escape(
            '--source-bundle-url "$BASE/$REV/runtime.tar.gz"'
        ),
        "SWE bundle verification": re.escape('--source-bundle-sha256 "$BUNDLE_SHA"'),
        "ARM64 Crane URL": re.escape(
            '--crane-archive-url "$BASE/crane-v0.20.3-linux-arm64.tar.gz"'
        ),
        "Terminal SHA-256": rf"\bSHA={TERMINAL_SHA}\b",
        "Terminal revision": rf"^REF={TERMINAL_REF}\b",
        "Terminal raw file API": (
            r"^BASE=https://api\.github\.com/repos/vLLM-HUST/llm-workloads-and-benchmarks/contents/scripts\s*$"
        ),
        "Terminal verified download": (
            r"curl [^\n]*--fail[^\n]*application/vnd\.github\.raw\+json[^\n]*"
            r"\$BASE/bootstrap_terminal_arm64\.py\?ref=\$REF[^\n]*&&\s*\n"
            r'echo "\$SHA\s+bootstrap_terminal_arm64\.py"\s*\|\s*sha256sum --check'
        ),
        "Terminal verification before preparation": (
            r'echo "\$SHA\s+bootstrap_terminal_arm64\.py"\s*\|\s*sha256sum --check &&\s+'
            r"python3 bootstrap_terminal_arm64\.py prepare"
        ),
    },
    "assets/plugins-page.js": {
        # The default branch provides a different, same-named research package.
        # The same immutable plugin revision must feed both guides and pip.
        "SuperLoad 0.3.0 pin": rf"\(\s*['\"]{PLUGIN_REF}['\"]\s*\)",
        "SuperLoad install": re.escape("git+" + SUPERLOAD + ".git@${superLoadCommit}"),
        "SuperLoad guide": re.escape(GUIDE + "README.md#安装与启动"),
        "SuperLoad TP2": re.escape(GUIDE + "docs/qwen35-tp2.md"),
    },
    "engine.html": {
        "R11 installer pin": re.escape("--engine-version " + ENGINE),
        "R11 package": re.escape(
            "https://pypi.org/project/vllm-hust-engine/" + ENGINE + "/"
        ),
        "R11.1 release": re.escape(TOOLKIT),
        "R11.1 self-test": r"tools/r11_1\.py\s+self-test\b",
    },
    "control-plane.html": {
        "R11 Controller report": BENCH + r"controller-r11-\d+/README\.md",
    },
    "assets/achievements-page.js": {
        "public BidKV artifact": re.escape("https://github.com/CGCL-codes/BidKV"),
    },
}


def check(path: str, source: str) -> list[str]:
    errors = []
    for message, pattern in RETIRED.items():
        for match in re.finditer(pattern, source, re.IGNORECASE):
            line = source.count("\n", 0, match.start()) + 1
            errors.append(f"{path}:{line}: {message}")
    for name, pattern in REQUIRED.get(path, {}).items():
        if not re.search(pattern, source, re.MULTILINE):
            errors.append(f"{path}: missing or inconsistent {name}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    root = parser.parse_args().root
    files = {
        path.relative_to(root).as_posix()
        for glob in GLOBS
        for path in root.glob(glob)
        if path.is_file()
    }
    issues = [f"{path}: required source missing" for path in REQUIRED.keys() - files]
    for path in sorted(files):
        issues.extend(check(path, (root / path).read_text(encoding="utf-8")))
    for issue in issues:
        print(issue)
    print(f"Site freshness: {len(files)} sources, {len(issues)} violations")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
