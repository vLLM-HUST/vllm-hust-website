"""Add reviewed measurement fields from the pinned public report checkout."""

import json
import re
import runpy

from export_inputs import clean, encode, sha
from verify import require

# Bind the extra export to a reviewed set; ignore unrelated repository content.
INPUTS = (
    "reports/b0-baseline-metrics-20261101/*.json",
    "reports/b0-compute-comparison-20261102/*.json",
    "reports/b0-reference-compute-20261101/*.json",
    "reports/b1-sr1-20261118/*.json",
    "reports/b1-sr1-20261118/request-metrics.csv",
    "reports/b1-sr4-20261120/*.json",
    "reports/five-datasets-r6-20261114/*.json",
    "reports/five-datasets-standard-20261113/*.json",
    "reports/official-b0-023-c8-20261121-v1/*.json",
    "reports/official-b0-023-full-report-20261122-v1/*.json",
    "reports/official-b0-028-source-full-report-20261123-v1/*.json",
    "reports/official-b0-030-full-report-20261122-v1/*.json",
    "reports/r10-3072-context-20261124/*.json",
    "reports/r10-35b-paired-full-20261125/*.json",
    "reports/r10-contiguous-restore-fixed-five-20261121/*.json",
    "reports/r10-fixed-five-20261120/*.json",
    "reports/r10-native-rms-20261121/*.json",
    "reports/r10-native-rms-fixed-five-20261121/*.json",
    "reports/r10-plugin-paired-mmlu10-20261125/*.json",
    "reports/r10-plugin-paired-mmlu10-20261125/measurements/*.json",
    "reports/r10-revised-mod-candidate-screen-20261124/*.json",
    "reports/r10-revised-mod-candidate-screen-20261124/measurements/*.json",
    "reports/r10-revised-mod-candidate-screen-20261125/*.json",
    "reports/r10-revised-mod-candidate-screen-20261125/measurements/*.json",
    "reports/r10-stable-patched-b0-ft-20261123-v1/*.json",
    "reports/r11-35b-steady-mixed-1536-full-20261126/*.json",
    "reports/r11-35b-synthetic-c8-20261230/*.json",
    "reports/r11-isolated-1226/*.json",
    "reports/r11-three-model-context-20261125/*.json",
    "reports/r8-context-tenant-20261119/*.json",
    "reports/r8-fixed-five-20261118/*.json",
    "reports/r9-qwen-partial-20261121/*.json",
    "reports/r9-qwen-run29-20261121/*.json",
)
SET_SHA = "9a6fbf69993d91e66a3a7ad9081561a6e5361211212488517381d3f6b6c2f746"  # pragma: allowlist secret - public source inventory
SAFE_STRING = re.compile(r"^[A-Za-z][A-Za-z0-9_. +/()%=-]{0,92}$")
SAFE_FIELD = re.compile(
    r"^(?:state|status|role|scope|phase|arm|model|type|dtype|precision|unit|kind|variant|mode|hardware|workload|dataset|accelerator|accelerator_model|engine|strategy|case|test|track|name|version|label|task|profile|stage|outcome|backend|gate|decision|result|metric|finish_reason|run_status)$"
)
DECIMAL = re.compile(r"^-?[0-9]+(?:[.][0-9]+)?(?:[eE][+-]?[0-9]+)?$")


def metrics(value, key=""):
    if isinstance(value, dict):
        return {
            k: metrics(v, k)
            for k, v in value.items()
            if not re.search(
                r"^/|[:@\\]|[0-9a-f]{32}|(?:physical|logical)_(?:card|device)|epoch|timestamp|local_(?:seal|path)|node_label|device_index",
                k,
                re.I,
            )
        }
    if isinstance(value, list):
        return [metrics(x, key) for x in value]
    if isinstance(value, str):
        if not (
            DECIMAL.fullmatch(value)
            or SAFE_FIELD.fullmatch(key)
            and SAFE_STRING.fullmatch(value)
        ):
            return None
    return value


def supplements(root, policy_path, dest, info):
    # Apply the same publisher's visibility policy before reducing to measurements.
    policy = runpy.run_path(str(policy_path))
    paths = sorted(
        {
            p.relative_to(root).as_posix()
            for pattern in INPUTS
            for p in root.glob(pattern)
        }
    )
    sums = {k: sha((root / k).read_bytes()) for k in paths}
    signature = sha("".join(v + "  " + k + "\n" for k, v in sums.items()).encode())
    require(signature == SET_SHA, "Mismatch in the reviewed report files")
    folder = dest / "data/extra/reports"
    folder.mkdir()
    sources = {}
    for i, (rel, digest) in enumerate(sums.items(), 1):
        if not rel.endswith(".json"):
            continue  # SR1 request metrics are aggregated separately.
        name = f"{i:03}.json"
        obj = json.loads((root / rel).read_bytes())
        projected = policy["project_json"](obj, set())
        export = encode(metrics(clean(projected)))
        require(not policy["PROJECT"].search(export.decode()), rel)
        (folder / name).write_bytes(export)
        sources[name] = dict(family=rel.split("/")[1], source_sha256=digest)
    (folder / "index.json").write_bytes(encode(sources))
    # Links are located by their digest in the reviewed benchmark checkout.
    for name, digest in sums.items():
        info["extra_reports"][re.sub(r"-[0-9]{5}(?=[.]json$)", "-redacted", name)] = (
            digest
        )
